// Operaciones unitarias del flowsheet en estado estacionario. Puerto 1:1 de
// pyrocell/src/pyrocell/units/{press,extraction,pyrolysis,digestion,film}.py.
// Las ecuaciones y supuestos son los del modelo Python; los comentarios en S marcan supuestos.
import { add, check, dryMass, mass, ORG, organic, zero, type Key, type Stream } from "./balances";
import type { Values } from "./params";

const NA_FRAC = 22.99 / 58.44; // fracción de Na en NaCl
const CP_W = 4.186e-3; // MJ/kg/K
export const LV = 2.45; // MJ/kg

// ---------------- Nodo A: alimentación y prensa ----------------
export function fresh(t: number, v: Values): Stream {
  const kg = t * 1000;
  const dm = (kg * (1 - v.fresh_moisture_wb)) / (1 + v.sand_db); // humedad tal como llega (arena incluida); dm es MS algal
  const ult = Object.fromEntries("CHNSO".split("").map((k) => [k, v[`ult_${k}_daf`]]));
  const s = organic(dm * (1 - v.ash_db), ult);
  const salt = dm * Math.min(v.salt_nacl_db, v.ash_db);
  s.Na = salt * NA_FRAC;
  s.Cl = salt * (1 - NA_FRAC);
  s.As = dm * v.arsenic_total_db * 1e-6;
  s.ASH = dm * v.ash_db - salt - s.As + dm * v.sand_db; // As y sal son parte de la ceniza; arena encima (S)
  s.H2O = kg * v.fresh_moisture_wb;
  return s;
}

export function press(feed: Stream, v: Values) {
  const R = v.recycle_fraction;
  if (!(R >= 0 && R < 1)) throw new Error("recycle_fraction must be in [0, 1)");
  const washIn = zero();
  washIn.H2O = v.wash_water_m3_per_t * 1000 * (mass(feed) / 1000) * (1 - R); // make-up only
  const dm = dryMass(feed);
  const sand = v.sand_db ? (dm / (1 + v.sand_db)) * v.sand_db * v.wash_sand_removal : 0;
  const effluent = { ...washIn };
  effluent.ASH += sand;
  const s = { ...feed };
  // the wash dissolves salt and some As; at steady state the purge carries exactly that pickup
  for (const [k, share] of [["Na", v.wash_salt_pickup], ["Cl", v.wash_salt_pickup], ["As", v.as_to_wash_effluent]] as const) {
    effluent[k] += s[k] * share;
    s[k] -= s[k] * share;
  }
  s.ASH -= sand;
  const liq = zero();
  for (const k of ORG) {
    liq[k] = s[k] * v.press_dm_loss;
    s[k] -= liq[k];
  }
  liq.As = s.As * v.press_as_to_liquor;
  s.As -= liq.As;
  const cm = v.cake_moisture_wb;
  let r = 0;
  for (let i = 0; i < 50; i++) {
    const na = s.Na * (1 - r), cl = s.Cl * (1 - r);
    const solids = (Object.keys(s) as Key[]).filter((k) => !["H2O", "Na", "Cl"].includes(k)).reduce((a, k) => a + s[k], 0) + na + cl;
    const wCake = (cm * solids) / (1 - cm);
    const rNew = Math.max(0, 1 - wCake / s.H2O);
    if (Math.abs(rNew - r) < 1e-13) break;
    r = rNew;
  }
  liq.H2O = s.H2O * r;
  liq.Na = s.Na * r;
  liq.Cl = s.Cl * r;
  const cake = { ...s };
  cake.H2O -= liq.H2O;
  cake.Na -= liq.Na;
  cake.Cl -= liq.Cl;
  check([feed, washIn], [cake, liq, effluent], "prensa");
  return { cake, liquor: liq, effluent, washIn };
}

/** Seca hasta la humedad wb. Devuelve (corriente seca, vapor). */
export function toMoisture(s: Stream, wb: number): [Stream, Stream] {
  const w = (wb / (1 - wb)) * dryMass(s);
  const out = { ...s, H2O: Math.min(s.H2O, w) };
  const vap = zero();
  vap.H2O = s.H2O - out.H2O;
  return [out, vap];
}

// ---------------- Nodo X: extracción (fucoidano ácido, alginato alcalino; TNO2026) ----------------
function take(pool: Stream, keys: readonly Key[], amount: number): Stream {
  const tot = keys.reduce((a, k) => a + pool[k], 0);
  const out = zero();
  if (tot <= 0 || amount <= 0) return out;
  const f = Math.min(1, amount / tot);
  for (const k of keys) {
    out[k] = pool[k] * f;
    pool[k] -= out[k];
  }
  return out;
}

export function extract(bale: Stream, v: Values, route: "lowT" | "highT" = "lowT", totalLiquid = false) {
  const dm = dryMass(bale);
  // Con los tiempos de referencia (ácido: extraction_acid_time_h; alcalino: 2 h, S) los factores
  // cinéticos f = (1 - e^-kt) / (1 - e^-kt_ref) del modelo Python valen 1. El MVP no cambia los tiempos.
  const fAcid = 1;
  const fAlk = 1;
  const yAlg = (route === "lowT" ? v.Y_alginate_lowT : v.Y_alginate_highT) * fAlk;
  const yFuc = (route === "lowT" ? v.Y_crude_fucoidan_lowT : v.Y_crude_fucoidan_highT) * fAcid;
  const yRes = v.Y_residue_lowT;

  let pool = { ...bale };
  const water = zero();
  water.H2O = (v.extraction_LS_acid + v.extraction_LS_alkali) * dm;
  if (totalLiquid) water.H2O = Math.max(0, water.H2O - bale.H2O); // paca húmeda: su agua cuenta para la relación líquido/sólido
  const na2co3 = zero();
  const n = ((v.na2co3_kg_per_kgDM * dm) / 105.99) * 1000;
  na2co3.Na = 2 * n * 22.99e-3;
  na2co3.C = n * 12.011e-3;
  na2co3.O = 3 * n * 15.999e-3;
  const hcl = zero();
  const m = (((v.chem_acid_kg_per_tDM * dm) / 1000) / 36.46) * 1000;
  hcl.H = m * 1.008e-3;
  hcl.Cl = m * 35.45e-3;
  const etohKg = v.ethanol_loss_kg_per_kg_alg * yAlg * dm;
  const etoh = zero();
  const e = (etohKg / 46.07) * 1000;
  etoh.C = 2 * e * 12.011e-3;
  etoh.H = 6 * e * 1.008e-3;
  etoh.O = e * 15.999e-3;
  pool = add(pool, water);

  const prods: Record<string, Stream> = {};
  const spec: [string, number, number, string][] = [
    ["alginate", yAlg, v.alginate_ash_frac, "as_to_alginate"],
    ["fucoidan", yFuc, v.fucoidan_ash_frac, "as_to_fucoidan"],
    ["residue", yRes, v.residue_ash_frac, "as_to_residue"],
  ];
  for (const [name, y, af, ask] of spec) {
    const p = add(take(pool, ORG, y * dm * (1 - af)), take(pool, ["ASH"], y * dm * af));
    p.As = bale.As * v[ask];
    pool.As -= p.As;
    prods[name] = p;
  }
  const wRes = v.residue_moisture_wb;
  prods.residue.H2O = Math.min(pool.H2O, (wRes / (1 - wRes)) * mass(prods.residue));
  pool.H2O -= prods.residue.H2O;
  prods.liquor = add(pool, na2co3, hcl);
  prods.ethanol_loss = etoh;
  check([bale, water, na2co3, hcl, etoh], Object.values(prods), "extracción");

  const q = (v.extraction_LS_acid * dm * CP_W * (v.extraction_acid_T_C - 25) +
    v.extraction_LS_alkali * dm * CP_W * Math.max(v.extraction_alkali_T_C - 25, 0)) * (1 - v.extraction_heat_recovery);
  const qDryProducts = (mass(prods.alginate) + mass(prods.fucoidan)) * 1.0 * LV; // S: 1 kg de agua por kg de producto
  return { prods, heatMJ: q + qDryProducts, dmIn: dm, waterIn: water.H2O };
}

// ---------------- Nodo P: pirólisis lenta (cinética de 3 pasos, FAROBIE2022) ----------------
const R = 8.314;
const CHAR_ULT: Record<number, Record<string, number>> = {
  400: { C: 51.28, H: 3.05, N: 1.38, S: 2.48, O: 41.82 },
  500: { C: 52.58, H: 2.99, N: 1.32, S: 2.45, O: 40.65 },
  600: { C: 54.01, H: 2.89, N: 1.24, S: 2.38, O: 39.48 },
};
const GAS_MASS: Record<string, number> = { CO2: 0.55, CO: 0.25, CH4: 0.12, H2: 0.02, H2S: 0.06 }; // S, NO VERIFICADO
const GAS_HHV: Record<string, number> = { CO2: 0, CO: 10.1, CH4: 55.5, H2: 141.8, H2S: 16.5 }; // MJ/kg
const COMP: Record<string, Record<string, number>> = {
  CO2: { C: 12.011, O: 31.998 }, CO: { C: 12.011, O: 15.999 }, CH4: { C: 12.011, H: 4.032 },
  H2: { H: 2.016 }, H2S: { H: 2.016, S: 32.06 },
};

function interp(x: number, xs: number[], ys: number[]): number {
  if (x <= xs[0]) return ys[0];
  if (x >= xs[xs.length - 1]) return ys[ys.length - 1];
  for (let i = 1; i < xs.length; i++) if (x <= xs[i]) return ys[i - 1] + ((ys[i] - ys[i - 1]) * (x - xs[i - 1])) / (xs[i] - xs[i - 1]);
  return ys[ys.length - 1];
}

function rates(T_C: number, v: Values, active = T_C >= (v.pyro_T_onset_C ?? 0)): [number, number, number] {
  if (!active) return [0, 0, 0];
  const T = T_C + 273.15;
  const dE = v.pyro_Ea_shift ?? 0;
  return [1, 2, 3].map((i) => v[`pyro_A${i}`] * Math.exp((-(v[`pyro_Ea${i}`] + dE) * 1e3) / (R * T))) as [number, number, number];
}

/** Rampa lineal hasta T_set y meseta. RK4 por tramos (el arranque y el fin de rampa caen en un borde de tramo). */
export function batch(T_set: number, holdMin: number, v: Values, ramp: number, T0 = 25): [number, number, number] {
  const tRamp = ((T_set - T0) / ramp) * 60;
  const tEnd = tRamp + holdMin * 60;
  const Temp = (t: number) => Math.min(T0 + (ramp * t) / 60, T_set);
  // `active` se fija por tramo: así el redondeo en el borde del arranque no apaga una etapa de RK4
  let active = false;
  const f = (t: number, y: number[]) => {
    const [k1, k2, k3] = rates(Temp(t), v, active);
    const [s, l] = y;
    return [-(k1 + k2) * s, k1 * s - k3 * l, k2 * s + k3 * l];
  };
  const onset = v.pyro_T_onset_C ?? 0;
  const tOn = onset > T0 ? Math.min(((onset - T0) / ramp) * 60, tRamp) : 0;
  const cuts = [...new Set([0, tOn, tRamp, tEnd].filter((t) => t >= 0 && t <= tEnd))].sort((a, b) => a - b);
  let y = [1, 0, 0];
  for (let c = 0; c < cuts.length - 1; c++) {
    const a = cuts[c], b = cuts[c + 1];
    active = Temp((a + b) / 2) >= onset;
    const n = Math.max(1, Math.ceil((b - a) / 0.5));
    const h = (b - a) / n;
    for (let i = 0; i < n; i++) {
      const t = a + i * h;
      const k1 = f(t, y);
      const k2 = f(t + h / 2, y.map((yi, j) => yi + (h / 2) * k1[j]));
      const k3 = f(t + h / 2, y.map((yi, j) => yi + (h / 2) * k2[j]));
      const k4 = f(t + h, y.map((yi, j) => yi + h * k3[j]));
      y = y.map((yi, j) => yi + (h / 6) * (k1[j] + 2 * k2[j] + 2 * k3[j] + k4[j]));
    }
  }
  return y as [number, number, number];
}

const auger = (Twall: number, tauMin: number, v: Values, heatUpMin = 10) =>
  batch(Twall, Math.max(tauMin - heatUpMin, 0), v, (Twall - 25) / heatUpMin);

function charUlt(T: number): Record<string, number> {
  const Ts = [400, 500, 600];
  return Object.fromEntries("CHNSO".split("").map((k) => [k, interp(T, Ts, Ts.map((t) => CHAR_ULT[t][k]))]));
}

export type YieldMode = "registry" | "kinetic";
export function pyrolyse(feed: Stream, v: Values, T: number, tauMin: number, yieldMode: YieldMode, feedKind: "residue" | "bale") {
  let [s, l, g] = auger(T, tauMin, v);
  const org = ORG.reduce((a, k) => a + feed[k], 0);
  const fvol = v.as_volatilized_fraction_600C * Math.min(Math.max((T - 350) / 250, 0), 1); // P: lineal desde 350 °C (forma S)
  const flags: string[] = [];
  if (yieldMode === "registry") {
    const y = v[feedKind === "bale" ? "biochar_yield_bale" : "biochar_yield_residue"];
    const kept = feed.ASH + feed.Na + feed.Cl + feed.As * (1 - fvol);
    const target = y * dryMass(feed);
    const ult = charUlt(T);
    const ultTot = Object.values(ult).reduce((a, b) => a + b, 0);
    const sMax = org > 0 ? Math.min(...ORG.map((k) => feed[k] / ((org * ult[k]) / ultTot))) : 0;
    let sNew = org > 0 ? (target - kept) / org : 0;
    if (sNew < 0) flags.push(`rendimiento ${y.toFixed(3)} menor que cenizas + sales; carbón orgánico recortado a 0`);
    else if (sNew > sMax) flags.push(`rendimiento ${y.toFixed(3)} pide más de un elemento del que trae el alimento; recortado`);
    sNew = Math.min(Math.max(sNew, 0), sMax);
    const lg = l + g;
    [l, g] = lg > 0 ? [((1 - sNew) * l) / lg, ((1 - sNew) * g) / lg] : [1 - sNew, 0];
    s = sNew;
  }
  const char = organic(org * s, charUlt(T));
  const gas = zero();
  const mGas = org * g;
  for (const [sp, frac] of Object.entries(GAS_MASS)) {
    const tot = Object.values(COMP[sp]).reduce((a, b) => a + b, 0);
    for (const [el, m] of Object.entries(COMP[sp])) gas[el as Key] += (mGas * frac * m) / tot;
  }
  const oil = zero();
  for (const k of ORG) oil[k] = feed[k] - char[k] - gas[k];
  if (Math.min(...ORG.map((k) => oil[k])) < -1e-9 * org) {
    for (const k of ORG) if (oil[k] < 0) { gas[k] += oil[k]; oil[k] = 0; }
    flags.push("composición del gas ajustada para que el aceite no tenga elementos negativos");
  }
  for (const k of ["ASH", "Na", "Cl"] as Key[]) char[k] = feed[k];
  gas.As = feed.As * fvol;
  char.As = feed.As * (1 - fvol);
  const vapour = zero();
  vapour.H2O = feed.H2O;
  check([feed], [char, oil, gas, vapour], "pirólisis");

  const dm = dryMass(feed);
  const qSens = (dm * v.cp_dry_solid * (T - 25)) / 1000;
  const qWater = feed.H2O * (4.186e-3 * 75 + 2.257 + 2.0e-3 * (T - 100));
  const qRxn = org * v.dH_pyrolysis;
  const qLoss = 0.15 * (qSens + qWater + qRxn); // S: 15 % de pérdida por la carcasa
  const duty = qSens + qWater + Math.max(qRxn, 0) + qLoss;
  const gasHHV = mGas * Object.entries(GAS_MASS).reduce((a, [k, f]) => a + GAS_HHV[k] * f, 0);
  const oilHHV = mass(oil) * 25.0; // S: PCS típico de bio-aceite, NO VERIFICADO
  return {
    char, oil, gas, vapour,
    info: { dutyMJ: duty, gasMJ: gasHHV, oilMJ: oilHHV, burnerEff: 0.8, yieldsDaf: [s, l, g] as [number, number, number],
      charYieldDry: dm > 0 ? mass(char) / dm : 0, flags, fvol },
  };
}

// ---------------- Nodo D: digestión anaerobia (CSTR, hidrólisis de primer orden, Buswell) ----------------
const M: Record<string, number> = { C: 12.011, H: 1.008, O: 15.999, N: 14.007, S: 32.06 };
function buswell(s: Stream) {
  const [c, h, o, n, sx] = ["C", "H", "O", "N", "S"].map((k) => s[k as Key] / M[k]);
  return {
    H2O: c - h / 4 - o / 2 + (3 * n) / 4 + sx / 2,
    CH4: c / 2 + h / 8 - o / 4 - (3 * n) / 8 - sx / 4,
    CO2: c / 2 - h / 8 + o / 4 + (3 * n) / 8 + sx / 4,
    NH3: n,
    H2S: sx,
  };
}
export function digest(feed: Stream, v: Values) {
  const bmp = v.bmp_lowT_liquors, kd = v.k_hydrolysis_salgado, hrt = v.digestion_hrt_d;
  const vs = ORG.reduce((a, k) => a + feed[k], 0);
  const X = (kd * hrt) / (1 + kd * hrt);
  const ch4Target = (bmp * vs * X) / 22.414e3;
  const full = buswell(feed);
  const D = full.CH4 > 0 ? Math.min(1, ch4Target / full.CH4) : 0;
  const st = Object.fromEntries(Object.entries(full).map(([k, x]) => [k, x * D])) as typeof full;
  const biogas = zero();
  biogas.C = (st.CH4 + st.CO2) * M.C;
  biogas.H = st.CH4 * 4 * M.H + st.H2S * 2 * M.H;
  biogas.O = st.CO2 * 2 * M.O;
  biogas.S = st.H2S * M.S;
  const dig = { ...feed };
  for (const k of ORG) dig[k] -= feed[k] * D;
  const waterUsed = st.H2O * (2 * M.H + M.O);
  dig.H2O -= waterUsed;
  dig.N += st.NH3 * M.N;
  dig.H += st.NH3 * 3 * M.H;
  check([feed], [biogas, dig], "digestión");
  const ch4Kg = st.CH4 * (M.C + 4 * M.H);
  return { biogas, digestate: dig, info: { CH4_Nm3: st.CH4 * 22.414, CH4_MJ: ch4Kg * 55.5, CH4_kg: ch4Kg, conversion: X, waterUsedKg: waterUsed } };
}

// ---------------- Nodo F: película de alginato (marcador de baja confianza) ----------------
export function film(alginate: Stream) {
  const g = mass(alginate);
  const gly = zero();
  const m = ((0.3 * g) / 92.09) * 1000;
  gly.C = 3 * m * 12.011e-3; gly.H = 8 * m * 1.008e-3; gly.O = 3 * m * 15.999e-3;
  const ca = zero(); ca.ASH = 0.02 * g; // CaCl2 agrupado como ASH (S)
  const water = zero(); water.H2O = 50.0 * g;
  const tot = add(alginate, gly, ca, water);
  const solid = { ...tot, H2O: 0 };
  const product = Object.fromEntries(Object.entries(solid).map(([k, x]) => [k, x * 0.9])) as Stream;
  const waste = Object.fromEntries(Object.entries(solid).map(([k, x]) => [k, x * 0.1])) as Stream;
  const vapour = zero(); vapour.H2O = tot.H2O;
  check([alginate, gly, ca, water], [product, waste, vapour], "película");
  return { film: product, waste, vapour, inputs: add(gly, ca, water), heatMJ: (tot.H2O * 2.45) / 0.6 };
}
