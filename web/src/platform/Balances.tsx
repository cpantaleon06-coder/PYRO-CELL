import { dryMass, mass } from "../engine/balances";
import { NODES, type FlowsheetResult } from "../engine/flowsheet";
import type { Evaluation } from "../engine/scenario";
import { ARSENIC_CASES } from "../engine/scenario";
import { Card, Closure, Kpi, Table, TagBadge } from "./ui";
import { num, pct } from "./format";

const node = (n: string) => (n === "IN" ? "Entrada" : n === "OUT" ? "Salida" : `${n} · ${NODES[n as keyof typeof NODES].split(" (")[0]}`);

// Límite de As del European Biochar Certificate v10.5E (Tab. 1): 13 mg/kg MS para EBC-Agro, Urban
// y Materials. Fuente: docs/plan-maestro/fichas-producto-v0.md (revisado 18-dic-2026).
const EBC_AGRO_AS = 13;

export function MassBalance({ ev }: { ev: Evaluation }) {
  const r = ev.r;
  return (
    <>
      <Card title="Balance de materia por corriente (kg/día)" right={<Closure err={r.mass.closure} label="Cierre global (masa y elementos)" />}>
        <Table
          head={["Corriente", "De → a", "Total", "Agua", "Materia seca", "As (g/d)"]}
          text={[1]}
          rows={r.streams.map((s) => [
            s.label,
            `${node(s.from)} → ${node(s.to)}`,
            num(mass(s.s)),
            num(s.s.H2O),
            num(dryMass(s.s)),
            num(s.s.As * 1000, 3),
          ])}
        />
        <p className="text-[11px] text-text-muted mt-2">
          Entradas: {num(r.mass.inKg)} kg/d · Salidas: {num(r.mass.outKg)} kg/d. El cierre se comprueba por masa total y por elemento (C, H, O, N, S, Na, Cl, cenizas, As),
          con el H y el O del agua incluidos. Las corrientes "a quemador" y "a caldera" son combustible interno.
        </p>
      </Card>
      <ArsenicBalance ev={ev} />
    </>
  );
}

export function ArsenicBalance({ ev }: { ev: Evaluation }) {
  const r = ev.r;
  const a = r.arsenic;
  const rows: [string, number][] = [
    ["Biochar", a.outG.biochar],
    ["Gas de pirólisis (volatilizado)", a.outG.pyrogas],
    ["Alginato", a.outG.alginate],
    ["Fucoidano", a.outG.fucoidan],
    ["Digestato (licores de prensa y extracción)", a.outG.digestate],
    ["Efluente de lavado", a.outG.washEffluent],
  ];
  const c = ARSENIC_CASES[ev.sc.arsenicCase];
  return (
    <Card title="Balance de arsénico (g/día)" right={<Closure err={a.closure} label="As entrada vs. suma de salidas" />}>
      <p className="text-xs text-text-secondary mb-3">
        Caso: <b>{c.label}</b> <TagBadge tag={c.tag} /> → {num(ev.v.arsenic_total_db, 1)} mg/kg MS. {c.detail}
      </p>
      <Table
        head={["Destino", "g/día", "% de la entrada", "mg/kg MS del producto"]}
        rows={rows.map(([k, g]) => [
          k,
          num(g, 3),
          pct(a.inG > 0 ? g / a.inG : 0),
          k === "Biochar" ? num(a.mgkg.biochar, 1) : k === "Alginato" ? num(a.mgkg.alginate, 1) : k === "Fucoidano" ? num(a.mgkg.fucoidan, 1) : k.startsWith("Digestato") ? num(a.mgkg.digestate, 1) : "—",
        ])}
        foot={["Entrada con el sargazo", num(a.inG, 3), "100 %", ""]}
      />
      <div className={`mt-3 text-xs rounded border px-3 py-2 ${a.mgkg.biochar > EBC_AGRO_AS ? "border-deficit/40 bg-deficit/5" : "border-surplus/40 bg-surplus/5"}`}>
        As en biochar: <b className="font-data">{num(a.mgkg.biochar, 1)} mg/kg MS</b> contra {EBC_AGRO_AS} mg/kg de EBC-Agro / Urban / Materials (EBC v10.5E, Tab. 1){" "}
        <TagBadge tag="V" />. {a.mgkg.biochar > EBC_AGRO_AS ? "Supera el límite: no se puede asumir uso agrícola (Plan §3.3, §13.8)." : "Bajo el límite con estos supuestos; falta medirlo."}
      </div>
      <p className="text-[11px] text-text-muted mt-2">
        El reparto entre corrientes usa supuestos pendientes de laboratorio (P): As a la licor de prensa, a cada producto de extracción y fracción que se volatiliza en la pirólisis
        ({pct(r.pyro.fvol)} a {num(ev.sc.pyroT, 0)} °C). La suma cierra por construcción; el reparto real se mide en PC-03. La pirólisis no destruye el arsénico (Plan §13.6).
      </p>
    </Card>
  );
}

export function WaterBalance({ r }: { r: FlowsheetResult }) {
  const w = r.water;
  const m3 = (kg: number) => num(kg / 1000, 2);
  const inRows: [string, number, string][] = [
    ["Agua en el sargazo fresco", w.in.fresh, "fresh_moisture_wb"],
    ["Agua de lavado", w.in.wash, "wash_water_m3_per_t (P)"],
    ["Agua de proceso de extracción", w.in.extraction, "extraction_LS_acid + _alkali (V)"],
    ["Agua de colado de película", w.in.film, "S"],
  ];
  const outRows: [string, number][] = [
    ["Efluente de lavado", w.out.washEffluent],
    ["Evaporada en secado de torta", w.out.evapS],
    ["Evaporada en secado de residuo", w.out.evapR],
    ["Vapor de pirólisis", w.out.pyroVapour],
    ["Agua en el digestato", w.out.digestate],
    ["Vapor de colado de película", w.out.filmVapour],
    ["Consumida por la digestión (Buswell)", w.out.consumedDigestion],
  ];
  const freshWater = w.in.wash + w.in.extraction + w.in.film;
  return (
    <Card title="Balance de agua (m³/día)" right={<Closure err={w.closure} />}>
      <div className="grid grid-cols-2 md:grid-cols-4 gap-3 mb-4">
        <Kpi label="Agua nueva (lavado + proceso)" value={`${m3(freshWater)} m³/d`} sub={`${num(freshWater / 1000 / r.F, 2)} m³/t fresca`} />
        <Kpi label="Agua evaporada (secado)" value={`${m3(r.evapKg)} m³/d`} />
        <Kpi label="Efluentes líquidos" value={`${m3(w.out.washEffluent + w.out.digestate)} m³/d`} sub="lavado + digestato" />
        <Kpi label="Recirculación" value="0 %" sub="el MVP aún no modela recirculación (V1)" tag="S" />
      </div>
      <div className="grid md:grid-cols-2 gap-4">
        <Table head={["Entrada", "m³/d"]} rows={inRows.filter(([, x]) => x > 0).map(([k, x]) => [k, m3(x)])} foot={["Total", m3(w.inKg)]} />
        <Table head={["Salida", "m³/d"]} rows={outRows.filter(([, x]) => Math.abs(x) > 0).map(([k, x]) => [k, m3(x)])} foot={["Total", m3(w.outKg)]} />
      </div>
      <p className="text-[11px] text-text-muted mt-2">
        Agua como molécula H₂O. El agua de lavado por tonelada es un supuesto pendiente (P, 0.5–5 m³/t). Recirculación, desalinización y tratamiento de efluentes entran en la
        versión 1 (Plan §10.3).
      </p>
    </Card>
  );
}

export function EnergyBalance({ r }: { r: FlowsheetResult }) {
  const e = r.energy;
  const gj = (mj: number) => num(mj / 1000, 2);
  const demand: [string, number][] = [
    ["Pirólisis (calor del reactor)", e.pyroDutyMJ],
    ["Extracción (calentar agua y secar productos)", e.extractionMJ],
    ["Secado con aire caliente", e.dryingMJ],
    ["Película (evaporar agua de colado)", e.filmMJ],
  ];
  const supply: [string, number][] = [
    ["Gas + aceite de pirólisis (quemador 80 %, S)", e.supplyPyroMJ],
    ["Biogás (caldera 85 %, S)", e.supplyBiogasMJ],
  ];
  return (
    <Card title="Balance de energía térmica (GJ/día)">
      <div className="grid grid-cols-2 md:grid-cols-4 gap-3 mb-4">
        <Kpi label="Demanda térmica" value={`${gj(e.demandMJ)} GJ/d`} sub={`${num(e.demandMJ / r.F, 0)} MJ/t fresca`} />
        <Kpi label="Oferta interna" value={`${gj(e.supplyMJ)} GJ/d`} />
        <Kpi label="Autosuficiencia térmica" value={pct(e.selfSufficiency)} />
        <Kpi label="Combustible externo" value={`${gj(e.externalFuelMJ)} GJ/d`} sub={e.surplusMJ > 0 ? `excedente ${gj(e.surplusMJ)} GJ/d` : undefined} />
        <Kpi label="Electricidad" value={`${num(e.elecKWh, 0)} kWh/d`} sub="30–150 kWh/t (P), toda la planta" tag="P" />
      </div>
      <div className="grid md:grid-cols-2 gap-4">
        <Table head={["Demanda", "GJ/d"]} rows={demand.filter(([, x]) => x > 0).map(([k, x]) => [k, gj(x)])} foot={["Total", gj(e.demandMJ)]} />
        <Table head={["Oferta interna", "GJ/d"]} rows={supply.map(([k, x]) => [k, gj(x)])} foot={["Total", gj(e.supplyMJ)]} />
      </div>
      <p className="text-[11px] text-text-muted mt-2">
        No incluye CHP, turbinas ni solar (versión 1). El calor de los combustibles internos no se cuenta también como venta (Plan §9.3). El PCS del bio-aceite (25 MJ/kg) y la
        composición del gas de pirólisis son supuestos sin fuente (S). Hueco abierto: con el valor del registro (2.9 MJ/kg MS de alimento, Parameter Register v1) los volátiles
        darían {gj(2.9 * dryMassFeed(r))} GJ/d antes del quemador; por PCS este modelo da {gj(e.pyrogasMJ + e.oilMJ)} GJ/d.
      </p>
    </Card>
  );
}

function dryMassFeed(r: FlowsheetResult) {
  const s = r.raw[r.plantRoute === "B" ? "residue_dry" : "bale"];
  return dryMass(s);
}
