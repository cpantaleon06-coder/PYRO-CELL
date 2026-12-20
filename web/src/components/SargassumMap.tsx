// Mapa de la deriva del sargazo: tierra en puntos de medio tono y el sargazo como partículas aqua que siguen
// las corrientes hasta el Caribe mexicano. Cuántas hay depende del mes (forma de llegada del modelo).
import { useEffect, useRef } from "react";
import { LAND_ROWS, LAT0, LON0, MASK_COLS, MASK_ROWS } from "../data/atlanticMask";
import { ARRIVAL } from "../lib/season";
import { newParticle, step, type Particle } from "./sargassumFlow";

const FRAME_MS = 1000 / 30;
const SPEED = 0.8; // segundos de deriva por segundo de pantalla
const PEAK = 1200; // partículas en el mes más alto, en escritorio
const FLOOR = 0.1; // en temporada baja queda un hilo, nunca cero
const EASE_S = 0.25; // constante del cambio de mes: ~700 ms para llegar
const MARK: [number, number] = [-87.2, 20.4]; // costa de Quintana Roo

type Props = { month: number; label: string; markerLabel: string; className?: string };

export default function SargassumMap({ month, label, markerLabel, className = "" }: Props) {
  const canvasRef = useRef<HTMLCanvasElement>(null);
  const monthRef = useRef(month);
  const textRef = useRef(markerLabel);
  const redraw = useRef<() => void>(() => {});

  useEffect(() => {
    monthRef.current = month;
    textRef.current = markerLabel;
    redraw.current();
  }, [month, markerLabel]);

  useEffect(() => {
    const canvas = canvasRef.current!;
    const ctx = canvas.getContext("2d");
    if (!ctx) return;
    const css = getComputedStyle(canvas);
    const token = (n: string) => css.getPropertyValue(n).trim();
    const aqua = token("--color-aqua"), pale = token("--color-aqua-pale");
    const ring = token("--color-accent-bright"), paper = token("--color-paper");

    const land = document.createElement("canvas");
    const trail = document.createElement("canvas");
    const tctx = trail.getContext("2d")!;
    let w = 0, h = 0, dpr = 1, s = 1, ox = 0, oy = 0;
    let maxN = 0, n = 0, pulse = 0, clock = 0;
    let ps: Particle[] = [];

    const px = (lon: number) => ox + (lon - LON0) * s;
    const py = (lat: number) => oy + (LAT0 - lat) * s;
    const target = () => maxN * Math.max(FLOOR, ARRIVAL[monthRef.current] ?? FLOOR);

    // tierra: un punto por grado; más chico en la costa, como medio tono
    const drawLand = () => {
      const l = land.getContext("2d")!;
      l.setTransform(dpr, 0, 0, dpr, 0, 0);
      l.clearRect(0, 0, w, h);
      l.fillStyle = paper;
      l.globalAlpha = 0.16;
      const at = (r: number, c: number) => r >= 0 && r < MASK_ROWS && c >= 0 && c < MASK_COLS && LAND_ROWS[r][c] === "1";
      for (let r = 0; r < MASK_ROWS; r++)
        for (let c = 0; c < MASK_COLS; c++) {
          if (!at(r, c)) continue;
          let k = 0;
          for (let dr = -1; dr <= 1; dr++) for (let dc = -1; dc <= 1; dc++) k += +at(r + dr, c + dc);
          l.beginPath();
          l.arc(ox + (c + 0.5) * s, oy + (r + 0.5) * s, s * (0.14 + 0.16 * (k / 9)), 0, Math.PI * 2);
          l.fill();
        }
    };

    // sargazo: las cabezas se pintan en la capa de estela, que se borra un poco cada cuadro
    const paint = () => {
      tctx.globalCompositeOperation = "destination-out";
      tctx.fillStyle = "rgba(0,0,0,0.1)";
      tctx.fillRect(0, 0, w, h);
      tctx.globalCompositeOperation = "source-over";
      const m = Math.ceil(n);
      const d = Math.max(1.1, s * 0.14);
      tctx.fillStyle = aqua;
      for (let i = 0; i < m; i++) if (i % 7) tctx.fillRect(px(ps[i].lon) - d / 2, py(ps[i].lat) - d / 2, d, d);
      tctx.fillStyle = pale;
      for (let i = 0; i < m; i += 7) tctx.fillRect(px(ps[i].lon) - d / 2, py(ps[i].lat) - d / 2, d, d);
    };

    const compose = () => {
      ctx.setTransform(1, 0, 0, 1, 0, 0);
      ctx.clearRect(0, 0, canvas.width, canvas.height);
      ctx.drawImage(land, 0, 0);
      ctx.drawImage(trail, 0, 0);
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
      const [x, y] = [px(MARK[0]), py(MARK[1])];
      ctx.strokeStyle = ctx.fillStyle = ring;
      ctx.lineWidth = 1.25;
      // dos ondas que se abren; brillan más cuanto más sargazo recala
      for (const off of [0, 0.5]) {
        const f = (clock / 2.4 + off) % 1;
        ctx.globalAlpha = (1 - f) * (0.12 + 0.75 * pulse);
        ctx.beginPath();
        ctx.arc(x, y, 5 + 18 * f, 0, Math.PI * 2);
        ctx.stroke();
      }
      ctx.globalAlpha = 0.5;
      ctx.beginPath();
      ctx.arc(x, y, 5, 0, Math.PI * 2);
      ctx.stroke();
      ctx.globalAlpha = 0.95;
      ctx.beginPath();
      ctx.arc(x, y, 2.2, 0, Math.PI * 2);
      ctx.fill();

      ctx.font = `600 11px ${css.fontFamily}`;
      ctx.letterSpacing = "0.1em";
      ctx.textBaseline = "middle";
      const text = textRef.current.toUpperCase();
      // arriba a la izquierda, sobre el golfo de México, que casi no lleva sargazo
      const tw = ctx.measureText(text).width;
      ctx.textAlign = "left";
      ctx.fillStyle = paper;
      ctx.globalAlpha = 0.8;
      ctx.fillText(text, Math.max(4, Math.min(w - tw - 4, x - 6 - tw)), y - 24);
      ctx.globalAlpha = 1;
    };

    const advance = (dt: number) => {
      n += (target() - n) * (1 - Math.exp(-dt / EASE_S));
      const arrivals = step(ps.slice(0, Math.ceil(n)), dt * SPEED);
      pulse = Math.min(1, pulse * Math.exp(-dt / 1.2) + arrivals * 0.3);
      clock += dt;
    };

    const layout = () => {
      w = canvas.clientWidth;
      h = canvas.clientHeight;
      if (!w || !h) return;
      dpr = Math.min(2, window.devicePixelRatio || 1);
      for (const c of [canvas, land, trail]) {
        c.width = Math.round(w * dpr);
        c.height = Math.round(h * dpr);
      }
      tctx.setTransform(dpr, 0, 0, dpr, 0, 0);
      s = Math.min(w / MASK_COLS, h / MASK_ROWS);
      ox = (w - MASK_COLS * s) / 2;
      oy = (h - MASK_ROWS * s) / 2;
      maxN = Math.round(PEAK * Math.min(1, Math.max(0.35, w / 1100)));
      if (!ps.length) {
        // arranca ya repartido por las corrientes, no todo en el origen
        ps = Array.from({ length: PEAK }, () => newParticle(Math.random));
        for (const p of ps) p.age = Math.random() * p.life;
        for (let i = 0; i < 600; i++) step(ps, 0.3);
        n = target();
      }
      drawLand();
      for (let i = 0; i < 10; i++) {
        advance(1 / 30);
        paint();
      }
      compose();
    };

    const still = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    if (still)
      redraw.current = () => {
        n = target();
        tctx.clearRect(0, 0, w, h);
        for (let i = 0; i < 10; i++) {
          advance(1 / 30);
          paint();
        }
        compose();
      };
    let raf = 0, last = 0, visible = true;
    const tick = (now: number) => {
      raf = requestAnimationFrame(tick);
      const dt = now - last;
      if (dt < FRAME_MS) return;
      last = now - (dt % FRAME_MS);
      advance(Math.min(dt, 100) / 1000); // una pausa larga no adelanta la deriva
      paint();
      compose();
    };
    const run = () => {
      cancelAnimationFrame(raf);
      raf = 0;
      if (still || !visible || document.hidden) return;
      last = performance.now();
      raf = requestAnimationFrame(tick);
    };

    const resize = new ResizeObserver(layout);
    resize.observe(canvas);
    const seen = new IntersectionObserver(([e]) => {
      visible = e.isIntersecting;
      run();
    });
    seen.observe(canvas);
    document.addEventListener("visibilitychange", run);
    document.fonts?.ready.then(() => still && redraw.current(), () => {});
    layout();
    run();
    return () => {
      cancelAnimationFrame(raf);
      resize.disconnect();
      seen.disconnect();
      document.removeEventListener("visibilitychange", run);
      redraw.current = () => {};
    };
  }, []);

  return <canvas ref={canvasRef} role="img" aria-label={label} className={`block h-full w-full ${className}`} />;
}
