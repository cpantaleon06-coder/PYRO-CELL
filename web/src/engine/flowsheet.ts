// Flowsheet en estado estacionario para un día de operación a F t frescas/día.
// Puerto de pyrocell/src/pyrocell/steady/flowsheet.py; además arma los balances de materia,
// agua, energía y arsénico que muestra la plataforma (MVP, Plan Maestro §10.3).
import { add, closureError, dryMass, mass, scale, zero, type Stream } from "./balances";
import { digest, extract, film, fresh, LV, press, pyrolyse, toMoisture, type YieldMode } from "./units";
import type { Values } from "./params";

export type PlantRoute = "B" | "T";
export type Dryer = "heated" | "passive" | "heat_pump" | "hybrid";

export interface RunOptions {
  plantRoute?: PlantRoute;
  route?: "lowT" | "highT";
  dryer?: Dryer;
  yieldMode?: YieldMode;
  filmShare?: number;
  heatRecovery?: boolean;
  wetExtraction?: boolean;
}

/** Nodos del diagrama de proceso y corrientes que los unen (de → a). */
export const NODES = {
  A: "Recepción y prensa (con lavado)",
  S: "Secado de torta",
  X: "Extracción (fucoidano, alginato)",
  R: "Secado de residuo",
  P: "Pirólisis",
  D: "Digestión anaerobia",
  F: "Película de alginato",
} as const;
export type NodeId = keyof typeof NODES;

export interface StreamInfo {
  id: string;
  label: string;
  from: NodeId | "IN";
  to: NodeId | "OUT";
  s: Stream;
  kind: "feed" | "internal" | "product" | "emission" | "water" | "energy";
}

export function run(F: number, v: Values, o: RunOptions = {}) {
  const plantRoute = o.plantRoute ?? "B";
  const route = o.route ?? "lowT";
  const dryer = o.dryer ?? "heated";
  const yieldMode = o.yieldMode ?? "registry";
  const filmShare = plantRoute === "T" ? 0 : (o.filmShare ?? 0);

  const S: Record<string, Stream> = {};
  S.fresh = fresh(F, v);
  const p = press(S.fresh, v);
  S.cake = p.cake; S.press_liquor = p.liquor; S.wash_effluent = p.effluent; S.wash_in = p.washIn;
  [S.bale, S.vap_S] = toMoisture(S.cake, v.bale_moisture_wb);
  if (o.wetExtraction && plantRoute === "B") { // en temporada la torta va húmeda a extracción; solo cake_dried_share se seca
    const keep = S.vap_S.H2O * (1 - v.cake_dried_share);
    S.bale = { ...S.bale, H2O: S.bale.H2O + keep };
    S.vap_S = { ...S.vap_S, H2O: S.vap_S.H2O - keep };
  }

  let xHeat = 0;
  let pFeed: Stream, kind: "residue" | "bale";
  let chemIn: Stream = zero();
  if (plantRoute === "B") {
    const x = extract(S.bale, v, route, !!o.wetExtraction);
    Object.assign(S, x.prods);
    xHeat = x.heatMJ;
    [S.residue_dry, S.vap_R] = toMoisture(S.residue, v.bale_moisture_wb);
    pFeed = S.residue_dry; kind = "residue";
    // reactivos y agua de proceso = diferencia de cierre de la extracción (como _chem_inputs en Python)
    const outs = add(S.alginate, S.fucoidan, S.residue, S.liquor, S.ethanol_loss);
    chemIn = Object.fromEntries(Object.keys(outs).map((k) => [k, outs[k as keyof Stream] - S.bale[k as keyof Stream]])) as Stream;
  } else {
    for (const k of ["alginate", "fucoidan", "liquor", "ethanol_loss", "vap_R", "residue", "residue_dry"]) S[k] = zero();
    pFeed = S.bale; kind = "bale";
  }
  const py = pyrolyse(pFeed, v, v.pyro_T_C, v.pyro_tau_min, yieldMode, kind);
  S.pyro_feed = pFeed;
  S.biochar = py.char; S.biooil = py.oil; S.pyrogas = py.gas; S.vap_P = py.vapour;
  S.dig_feed = add(S.liquor, S.press_liquor);
  const dg = digest(S.dig_feed, v);
  S.biogas = dg.biogas; S.digestate = dg.digestate;

  let filmHeat = 0;
  let filmIn = zero();
  S.film = zero(); S.film_waste = zero(); S.vap_F = zero();
  S.alginate_total = { ...S.alginate };
  if (filmShare > 0) {
    const a = scale(S.alginate, filmShare);
    S.alginate = scale(S.alginate, 1 - filmShare);
    const f = film(a);
    S.film = f.film; S.film_waste = f.waste; S.vap_F = f.vapour;
    filmHeat = f.heatMJ; filmIn = f.inputs;
  }

  // ---------------- energía (MJ/día) ----------------
  const evap = S.vap_S.H2O + S.vap_R.H2O;
  let qDry = dryer === "heated" ? (evap * LV) / v.dryer_heat_eff : 0;
  let hpKWh = dryer === "heat_pump" ? evap / v.hp_smer : 0;
  const supplyPyro = (py.info.gasMJ + py.info.oilMJ) * py.info.burnerEff;
  const supplyBiogas = dg.info.CH4_MJ * 0.85; // S: caldera 0.85
  const supply = supplyPyro + supplyBiogas;
  // heat_recovery: economizador de gases, condensador de vapor de pirólisis y enfriador de biochar (agua caliente a extracción y secado)
  let waste = 0;
  if (o.heatRecovery) {
    waste = (py.info.gasMJ + py.info.oilMJ) * (1 - py.info.burnerEff) * v.flue_heat_recovery
      + S.vap_P.H2O * 2.26 + mass(S.biochar) * 1.0e-3 * (v.pyro_T_C - 50);
  }
  waste = Math.min(waste, qDry + xHeat);
  const qDryNet = Math.max(0, qDry - waste);
  const xNet = xHeat - (waste - (qDry - qDryNet));
  qDry = qDryNet;
  if (dryer === "hybrid") { // el calor propio sobrante seca primero; la bomba de calor evapora el resto
    const spare = Math.max(0, supply - (py.info.dutyMJ + xNet + filmHeat));
    const qFull = (evap * LV) / v.dryer_heat_eff;
    qDry = Math.min(qFull, spare);
    hpKWh = (qFull ? evap * (1 - qDry / qFull) : 0) / v.hp_smer;
  }
  const demand = py.info.dutyMJ + xNet + qDry + filmHeat;
  const energy = {
    supplyMJ: supply, supplyPyroMJ: supplyPyro, supplyBiogasMJ: supplyBiogas, demandMJ: demand,
    pyroDutyMJ: py.info.dutyMJ, extractionMJ: xHeat, wasteHeatMJ: waste, recoveryKW: waste / 86.4,
    dryerElecKWh: hpKWh, hpKW: hpKWh / 24, dryingMJ: qDry, filmMJ: filmHeat,
    biogasMJ: dg.info.CH4_MJ, pyrogasMJ: py.info.gasMJ, oilMJ: py.info.oilMJ,
    externalFuelMJ: Math.max(0, demand - supply),
    surplusMJ: Math.max(0, supply - demand),
    selfSufficiency: demand ? Math.min(1, supply / demand) : 1,
    elecKWh: v.elec_kwh_per_t_fresh * F + hpKWh,
  };

  // ---------------- balance de materia (todo el proceso) ----------------
  const ins = [S.fresh, S.wash_in, chemIn, filmIn];
  const outNames = ["wash_effluent", "vap_S", "vap_R", "vap_P", "alginate", "fucoidan", "biochar", "biooil", "pyrogas",
    "biogas", "digestate", "ethanol_loss", "film", "film_waste", "vap_F"];
  const outs = outNames.map((k) => S[k]);
  const massIn = ins.reduce((a, s) => a + mass(s), 0);
  const massOut = outs.reduce((a, s) => a + mass(s), 0);
  const closure = closureError(ins, outs);
  if (closure.worst > 1e-6) throw new Error(`balance global no cierra: ${closure.worst}`);

  // ---------------- balance de agua (kg/día; H2O como molécula) ----------------
  const waterIn = { fresh: S.fresh.H2O, wash: S.wash_in.H2O, extraction: chemIn.H2O, film: filmIn.H2O };
  const waterOut = {
    washEffluent: S.wash_effluent.H2O, evapS: S.vap_S.H2O, evapR: S.vap_R.H2O, pyroVapour: S.vap_P.H2O,
    digestate: S.digestate.H2O, filmVapour: S.vap_F.H2O, consumedDigestion: dg.info.waterUsedKg,
  };
  const wIn = Object.values(waterIn).reduce((a, b) => a + b, 0);
  const wOut = Object.values(waterOut).reduce((a, b) => a + b, 0);

  // ---------------- balance de arsénico (g/día) ----------------
  const asIn = S.fresh.As * 1000;
  const asOut = {
    biochar: S.biochar.As * 1000, pyrogas: S.pyrogas.As * 1000, alginate: S.alginate_total.As * 1000,
    fucoidan: S.fucoidan.As * 1000, digestate: S.digestate.As * 1000, washEffluent: S.wash_effluent.As * 1000,
  };
  const asSum = Object.values(asOut).reduce((a, b) => a + b, 0);
  const mgkg = (s: Stream) => (1e6 * s.As) / Math.max(dryMass(s), 1e-12);

  const products = {
    alginate: dryMass(S.alginate), fucoidan: dryMass(S.fucoidan), biochar: mass(S.biochar), biooil: mass(S.biooil),
    CH4: dg.info.CH4_kg, film: mass(S.film), digestateDm: dryMass(S.digestate),
  };

  const streams: StreamInfo[] = [
    { id: "fresh", label: "Sargazo fresco", from: "IN", to: "A", s: S.fresh, kind: "feed" },
    { id: "wash_in", label: "Agua de lavado", from: "IN", to: "A", s: S.wash_in, kind: "water" },
    { id: "wash_effluent", label: "Efluente de lavado (arena)", from: "A", to: "OUT", s: S.wash_effluent, kind: "emission" },
    { id: "press_liquor", label: "Licor de prensa", from: "A", to: "D", s: S.press_liquor, kind: "internal" },
    { id: "cake", label: "Torta prensada", from: "A", to: "S", s: S.cake, kind: "internal" },
    { id: "vap_S", label: "Vapor de secado (torta)", from: "S", to: "OUT", s: S.vap_S, kind: "emission" },
    { id: "bale", label: "Sargazo seco (paca)", from: "S", to: plantRoute === "B" ? "X" : "P", s: S.bale, kind: "internal" },
  ];
  if (plantRoute === "B") {
    streams.push(
      { id: "chem_in", label: "Agua de proceso y reactivos", from: "IN", to: "X", s: chemIn, kind: "water" },
      { id: "alginate", label: "Alginato", from: "X", to: filmShare > 0 ? "F" : "OUT", s: S.alginate_total, kind: "product" },
      { id: "fucoidan", label: "Fucoidano crudo", from: "X", to: "OUT", s: S.fucoidan, kind: "product" },
      { id: "liquor", label: "Licores de extracción", from: "X", to: "D", s: S.liquor, kind: "internal" },
      { id: "ethanol_loss", label: "Pérdida de etanol", from: "X", to: "OUT", s: S.ethanol_loss, kind: "emission" },
      { id: "residue", label: "Residuo húmedo", from: "X", to: "R", s: S.residue, kind: "internal" },
      { id: "vap_R", label: "Vapor de secado (residuo)", from: "R", to: "OUT", s: S.vap_R, kind: "emission" },
      { id: "residue_dry", label: "Residuo seco", from: "R", to: "P", s: S.residue_dry, kind: "internal" },
    );
  }
  streams.push(
    { id: "biochar", label: "Biochar", from: "P", to: "OUT", s: S.biochar, kind: "product" },
    { id: "biooil", label: "Bio-aceite (a quemador)", from: "P", to: "OUT", s: S.biooil, kind: "energy" },
    { id: "pyrogas", label: "Gas de pirólisis (a quemador)", from: "P", to: "OUT", s: S.pyrogas, kind: "energy" },
    { id: "vap_P", label: "Vapor de pirólisis", from: "P", to: "OUT", s: S.vap_P, kind: "emission" },
    { id: "biogas", label: "Biogás (a caldera)", from: "D", to: "OUT", s: S.biogas, kind: "energy" },
    { id: "digestate", label: "Digestato", from: "D", to: "OUT", s: S.digestate, kind: "emission" },
  );
  if (filmShare > 0) {
    streams.push(
      { id: "film", label: "Película", from: "F", to: "OUT", s: S.film, kind: "product" },
      { id: "film_waste", label: "Merma de película", from: "F", to: "OUT", s: S.film_waste, kind: "emission" },
      { id: "vap_F", label: "Vapor de colado", from: "F", to: "OUT", s: S.vap_F, kind: "emission" },
    );
  }

  return {
    F, plantRoute, raw: S, streams, energy, products,
    pyro: py.info, digestion: dg.info, evapKg: evap,
    mass: { inKg: massIn, outKg: massOut, closure: closure.worst, byKey: closure.byKey },
    water: { in: waterIn, out: waterOut, inKg: wIn, outKg: wOut, closure: (wOut - wIn) / Math.max(wIn, 1e-12) },
    arsenic: { inG: asIn, outG: asOut, closure: (asSum - asIn) / Math.max(asIn, 1e-12),
      mgkg: { biochar: mgkg(S.biochar), alginate: mgkg(S.alginate_total), fucoidan: mgkg(S.fucoidan), digestate: mgkg(S.digestate) } },
    dmTd: dryMass(S.fresh) / 1000,
  };
}
export type FlowsheetResult = ReturnType<typeof run>;
