import { useEffect, useRef } from "react";
import { flameFrame, GLYPHS, LAYERS } from "./algaFlame";

const FRAME_MS = 1000 / 24;
const IGNITE_S = 1.4; // al abrir la página la llama crece desde la base
const FONT = "ui-monospace, SFMono-Regular, Menlo, Consolas, monospace";

/** Alga de sargazo en ASCII que se mueve como una llama, en degradado azul a verde aqua. Decorativa: aria-hidden, sin datos. */
export default function AlgaFlame({ className = "" }: { className?: string }) {
  const ref = useRef<HTMLCanvasElement>(null);

  useEffect(() => {
    const canvas = ref.current!;
    const ctx = canvas.getContext("2d");
    if (!ctx) return;
    const css = getComputedStyle(canvas);
    const token = (n: string) => css.getPropertyValue(n).trim();
    // degradado por altura: azul primario en la base, azul claro, verde aqua y aqua pálido en la punta
    const stops: [number, string][] = [
      [0, token("--color-accent")],
      [0.3, token("--color-accent-bright")],
      [0.72, token("--color-aqua")],
      [1, token("--color-aqua-pale")],
    ];
    const alpha = [0.5, 0.85, 1]; // halo, cuerpo, nervadura y vesículas
    const glow = [0, 6, 10];
    const still = window.matchMedia("(prefers-reduced-motion: reduce)").matches;

    let cols = 0, rows = 0, cw = 0, ch = 0, ox = 0, dpr = 1;
    let codes = new Int16Array(0);
    let t = 0, born = performance.now(), raf = 0, last = 0, visible = true;

    const draw = () => {
      const grow = still ? 1 : Math.min(1, (performance.now() - born) / 1000 / IGNITE_S);
      flameFrame(cols, rows, t, 1 - (1 - grow) ** 3, codes);
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
      ctx.clearRect(0, 0, canvas.width, canvas.height);
      const grad = ctx.createLinearGradient(0, rows * ch, 0, rows * ch * (1 - 0.95));
      stops.forEach(([o, c]) => grad.addColorStop(o, c));
      ctx.fillStyle = grad;
      ctx.shadowColor = token("--color-aqua");
      const G = GLYPHS.length;
      for (let l = 0; l < LAYERS; l++) {
        ctx.globalAlpha = alpha[l];
        ctx.shadowBlur = glow[l];
        for (let r = 0; r < rows; r++) {
          let line = "";
          let any = false;
          for (let c = 0; c < cols; c++) {
            const v = codes[r * cols + c];
            if (v >= 0 && ((v / G) | 0) === l) { line += GLYPHS[v % G]; any = true; } else line += " ";
          }
          if (any) ctx.fillText(line, ox, (r + 0.5) * ch); // una llamada por fila y capa
        }
      }
    };

    const layout = () => {
      const w = canvas.clientWidth, h = canvas.clientHeight;
      if (!w || !h) return;
      dpr = Math.min(2, window.devicePixelRatio || 1);
      canvas.width = Math.round(w * dpr);
      canvas.height = Math.round(h * dpr);
      const fs = Math.max(8, Math.min(12, h / 50));
      ctx.font = `700 ${fs}px ${FONT}`;
      ctx.textBaseline = "middle";
      cw = ctx.measureText("M").width;
      ch = fs * 1.02;
      cols = Math.floor(w / cw);
      rows = Math.floor(h / ch);
      ox = (w - cols * cw) / 2;
      codes = new Int16Array(cols * rows);
      draw();
    };

    const tick = (now: number) => {
      raf = requestAnimationFrame(tick);
      const dt = now - last;
      if (dt < FRAME_MS) return;
      last = now - (dt % FRAME_MS);
      t += Math.min(dt, 100) / 1000; // una pausa larga no adelanta la animación
      draw();
    };
    const run = () => {
      cancelAnimationFrame(raf);
      if (still || !visible || document.hidden) return;
      last = performance.now();
      raf = requestAnimationFrame(tick);
    };

    const resize = new ResizeObserver(layout);
    resize.observe(canvas);
    const seen = new IntersectionObserver(([e]) => { visible = e.isIntersecting; run(); });
    seen.observe(canvas);
    document.addEventListener("visibilitychange", run);
    born = performance.now();
    layout();
    run();
    return () => {
      cancelAnimationFrame(raf);
      resize.disconnect();
      seen.disconnect();
      document.removeEventListener("visibilitychange", run);
    };
  }, []);

  return <canvas ref={ref} aria-hidden="true" className={`block h-full w-full ${className}`} />;
}
