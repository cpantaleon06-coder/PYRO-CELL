import { mass } from "../engine/balances";
import { NODES, type FlowsheetResult, type NodeId, type StreamInfo } from "../engine/flowsheet";
import { num } from "./format";

// Diagrama de flujo de proceso (PFD) generado desde el resultado del flowsheet: cada caja es un
// nodo del modelo y cada etiqueta es una corriente en kg/día. Si cambia el escenario, cambian las
// cifras y, con la ruta T, la topología (la paca va directo a pirólisis).
const W = 140, H = 54;
const POS: Record<NodeId, [number, number]> = {
  A: [20, 200],
  S: [270, 200],
  X: [520, 200],
  R: [520, 390],
  P: [800, 390],
  D: [800, 40],
  F: [800, 200],
};
const KIND_COLOR: Record<StreamInfo["kind"], string> = {
  feed: "#17202b",
  internal: "#55606b",
  product: "#4e8c3f",
  emission: "#8a8f98",
  water: "#1e8a80",
  energy: "#b0740e",
};

const kg = (s: StreamInfo) => `${num(mass(s.s))} kg/d`;

export function ProcessDiagram({ r }: { r: FlowsheetResult }) {
  const present = new Set<NodeId>(["A", "S", "P", "D"]);
  if (r.plantRoute === "B") ["X", "R"].forEach((n) => present.add(n as NodeId));
  if (r.streams.some((s) => s.to === "F")) present.add("F");
  const by = (id: string) => r.streams.find((s) => s.id === id);

  // corrientes internas dibujadas como líneas
  const edges: { s: StreamInfo; d: string; lx: number; ly: number; anchor?: "start" | "middle" | "end" }[] = [];
  const mid = (n: NodeId) => [POS[n][0] + W / 2, POS[n][1] + H / 2];
  const push = (id: string, d: string, lx: number, ly: number, anchor?: "start" | "middle" | "end") => {
    const s = by(id);
    if (s) edges.push({ s, d, lx, ly, anchor });
  };
  // etiquetas de tramos horizontales en dos renglones (nombre arriba, caudal abajo) en el hueco entre cajas
  const hgap = (a: NodeId, b: NodeId) => (POS[a][0] + W + POS[b][0]) / 2;
  push("cake", `M${POS.A[0] + W},${mid("A")[1]} H${POS.S[0]}`, hgap("A", "S"), mid("A")[1] - 6);
  if (r.plantRoute === "B") {
    push("bale", `M${POS.S[0] + W},${mid("S")[1]} H${POS.X[0]}`, hgap("S", "X"), mid("S")[1] - 6);
    // bajada al secador de residuo por el borde izquierdo de X; la lista de corrientes externas va a su derecha
    push("residue", `M${POS.X[0] + 12},${POS.X[1] + H} V${POS.R[1]}`, POS.X[0] + 4, POS.R[1] - 34, "end");
    push("residue_dry", `M${POS.R[0] + W},${mid("R")[1]} H${POS.P[0]}`, hgap("R", "P"), mid("R")[1] - 6);
    push("liquor", `M${mid("X")[0]},${POS.X[1]} V${mid("D")[1] + 12} H${POS.D[0]}`, mid("X")[0] + 6, POS.X[1] - 46, "start");
    if (present.has("F")) push("alginate", `M${POS.X[0] + W},${mid("X")[1]} H${POS.F[0]}`, hgap("X", "F"), mid("X")[1] - 6);
  } else {
    push("bale", `M${POS.S[0] + 12},${POS.S[1] + H} V${mid("P")[1]} H${POS.P[0]}`, (POS.S[0] + POS.P[0]) / 2 + 80, mid("P")[1] - 6);
  }
  push("press_liquor", `M${mid("A")[0]},${POS.A[1]} V${mid("D")[1] - 8} H${POS.D[0]}`, mid("A")[0] + 6, mid("D")[1] - 14, "start");

  const external = (n: NodeId) => r.streams.filter((s) => (s.from === n && s.to === "OUT") || (s.to === n && s.from === "IN"));

  return (
    <div className="overflow-x-auto">
      <svg viewBox="0 0 1040 520" className="w-full min-w-[760px]" role="img" aria-label="Diagrama de flujo de proceso">
        <defs>
          <marker id="arr" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
            <path d="M0,0 L10,5 L0,10 z" fill="#55606b" />
          </marker>
        </defs>
        {edges.map((e) => (
          <g key={e.s.id}>
            <path d={e.d} fill="none" stroke={KIND_COLOR[e.s.kind]} strokeWidth={1.6} markerEnd="url(#arr)" />
            {e.anchor && e.anchor !== "middle" ? (
              <text x={e.lx} y={e.ly} fontSize={10.5} textAnchor={e.anchor} fill="#17202b">
                {e.s.label}: <tspan fontFamily="IBM Plex Mono" fontWeight={600}>{kg(e.s)}</tspan>
              </text>
            ) : (
              <text x={e.lx} y={e.ly - 12} fontSize={10} textAnchor="middle" fill="#17202b">
                {e.s.label}
                <tspan x={e.lx} dy={12} fontFamily="IBM Plex Mono" fontWeight={600}>
                  {kg(e.s)}
                </tspan>
              </text>
            )}
          </g>
        ))}
        {(Object.keys(POS) as NodeId[])
          .filter((n) => present.has(n))
          .map((n) => {
            const [x, y] = POS[n];
            const ext = external(n);
            return (
              <g key={n}>
                <rect x={x} y={y} width={W} height={H} rx={6} fill="#ffffff" stroke="#1a46c9" strokeWidth={1.5} />
                <text x={x + 8} y={y + 18} fontSize={11} fontWeight={700} fill="#1a46c9">
                  {n}
                </text>
                <text x={x + 24} y={y + 18} fontSize={10.5} fill="#17202b">
                  {NODES[n].split(" (")[0]}
                </text>
                {NODES[n].includes("(") && (
                  <text x={x + 24} y={y + 32} fontSize={9.5} fill="#55606b">
                    ({NODES[n].split(" (")[1]}
                  </text>
                )}
                {ext.map((s, i) => (
                  <text key={s.id} x={x + 22} y={y + H + 13 + i * 12} fontSize={9.5} fill={KIND_COLOR[s.kind]}>
                    {s.from === "IN" ? "→ " : "← "}
                    {s.label}: {kg(s)}
                  </text>
                ))}
              </g>
            );
          })}
      </svg>
      <p className="text-[11px] text-text-muted mt-1">
        → entra al nodo, ← sale del sistema. Colores: verde producto, ámbar combustible interno, azul verde agua, gris emisión o residuo. Todas las cifras son
        calculadas por el modelo (Calculado) con las entradas del registro.
      </p>
    </div>
  );
}
