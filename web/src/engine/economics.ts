// Evaluación económica preliminar (Plan Maestro §9, nivel MVP). Misma base que
// pyrocell/src/pyrocell/steady/tea.py (CAPEX escalado de FLORES2025, OPEX por t de MS, CRF,
// gasto fijo), más electricidad y VAN/TIR/recuperación. Todas las cifras de entrada son S:
// sirve para comparar escenarios, no para decidir una inversión.
import type { Values } from "./params";
import type { FlowsheetResult } from "./flowsheet";
import { dryMass, mass } from "./balances";

export interface EconInputs {
  operatingDays: number;
  alginateUsdKg: number;
  fucoidanUsdKg: number;
  biocharUsdT: number;
  elecUsdKWh: number;
  fuelUsdGJ: number;
  capexFactor: number; // multiplicador de sensibilidad sobre el CAPEX escalado
  discountRate: number;
  years: number;
}

export interface EconResult {
  dmTyr: number;
  revenue: { alginate: number; fucoidan: number; biochar: number; total: number };
  costs: { opex: number; fuel: number; elec: number; overhead: number; total: number };
  capex: number;
  cashFlow: number; // USD/año antes de impuestos
  annualisedProfit: number; // cashFlow − CRF × CAPEX (como tea.annual_profit, más electricidad)
  npv: number;
  irr: number | null;
  paybackYears: number | null;
  costPerTFresh: number;
  notes: string[];
}

const D_REF = 20000; // t MS/año de la planta de referencia (FLORES2025)

export function npv(rate: number, capex: number, cf: number, years: number): number {
  let s = -capex;
  for (let t = 1; t <= years; t++) s += cf / (1 + rate) ** t;
  return s;
}

/** TIR por bisección; null si el flujo nunca recupera la inversión en el horizonte. */
export function irr(capex: number, cf: number, years: number): number | null {
  if (cf * years <= capex) return null;
  let lo = 0, hi = 10;
  for (let i = 0; i < 200; i++) {
    const mid = (lo + hi) / 2;
    if (npv(mid, capex, cf, years) > 0) lo = mid;
    else hi = mid;
  }
  return (lo + hi) / 2;
}

export function economics(r: FlowsheetResult, v: Values, e: EconInputs): EconResult {
  const d = e.operatingDays;
  const p = r.products;
  const revenue = {
    alginate: d * p.alginate * e.alginateUsdKg,
    fucoidan: d * p.fucoidan * e.fucoidanUsdKg,
    biochar: (d * p.biochar * e.biocharUsdT) / 1000,
    total: 0,
  };
  revenue.total = revenue.alginate + revenue.fucoidan + revenue.biochar;
  const dmTyr = r.dmTd * d;
  const opexPerTdm = (v.opex_ref * 1e6) / D_REF;
  const costs = {
    opex: dmTyr * opexPerTdm,
    fuel: (d * r.energy.externalFuelMJ * 1e-3) * e.fuelUsdGJ,
    elec: d * r.energy.elecKWh * e.elecUsdKWh,
    overhead: v.fixed_overhead,
    total: 0,
  };
  costs.total = costs.opex + costs.fuel + costs.elec + costs.overhead;
  // CAPEX_REF es solo la planta de alginato: digestores (por TRH) y pirólisis (escalada de un diseño de referencia) van aparte
  const digM3 = (mass(r.raw.dig_feed) / 1000) * v.digestion_hrt_d;
  const pyroT = (dryMass(r.raw.pyro_feed) / 1000) * d;
  const pyroCapex = v.pyro_capex_ref_musd * 1e6 * (pyroT / v.pyro_capex_ref_t_dm_y) ** v.capex_scale_exponent;
  const capex = e.capexFactor * (v.capex_ref * 1e6 * (dmTyr / D_REF) ** v.capex_scale_exponent + digM3 * v.digester_capex_usd_m3 + pyroCapex);
  const cashFlow = revenue.total - costs.total;
  const notes = [
    "El biogás, el gas y el aceite de pirólisis se usan como calor dentro de la planta: no se venden (Plan §9.3, sin doble conteo).",
    "La película, el digestato y el calor sobrante no tienen precio: no suman ingreso.",
    "El fucoidano sale crudo (TNO2026: 4.3 % crudo, 1.8 % real) pero se valora al precio de fucoidano de TNO: es probablemente optimista.",
    "CAPEX y OPEX vienen de una planta de 20 000 t MS/año (FLORES2025, no verificado) escalada; a escala piloto el error puede ser grande.",
  ];
  return {
    dmTyr, revenue, costs, capex, cashFlow,
    annualisedProfit: cashFlow - v.crf * capex,
    npv: npv(e.discountRate, capex, cashFlow, e.years),
    irr: irr(capex, cashFlow, e.years),
    paybackYears: cashFlow > 0 ? capex / cashFlow : null,
    costPerTFresh: (costs.total + v.crf * capex) / (r.F * d),
    notes,
  };
}
