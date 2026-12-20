// Visor 3D de las plantas exportadas de FreeCAD (cad/exportar_web.py -> public/plantas/*.glb).
// Cada nodo del GLB trae extras {area, shell, level}: el visor resalta un área, oculta la cáscara
// ("ver por dentro") y encuadra la cámara. No muestra medidas, nombres de equipos ni cifras.
import { useCallback, useEffect, useRef, useState } from "react";
import {
  ACESFilmicToneMapping,
  Box3,
  BufferGeometry,
  CircleGeometry,
  Color,
  DirectionalLight,
  Group,
  HemisphereLight,
  Material,
  MathUtils,
  Mesh,
  MeshStandardMaterial,
  Object3D,
  PCFSoftShadowMap,
  PerspectiveCamera,
  Raycaster,
  SRGBColorSpace,
  Scene,
  ShadowMaterial,
  Sphere,
  Vector2,
  Vector3,
  WebGLRenderer,
} from "three";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";
import { OrbitControls } from "three/addons/controls/OrbitControls.js";
import { useI18n } from "../i18n/context";

export type PlantSize = 200 | 400 | 800;
/** Las tres plantas de la línea y la planta de biogás independiente. */
export type PlantId = PlantSize | "biogas";
export const PLANTS: PlantId[] = [200, 400, 800, "biogas"];
export const AREAS = ["recepcion", "lavado", "ensilado", "secado", "extraccion", "laboratorio", "pirolisis", "digestores", "energia", "digestato", "solar", "jardin"] as const;
export type Area = (typeof AREAS)[number];

export interface PlantViewerProps {
  /** Planta mostrada. Si se omite, el visor maneja su propio selector. */
  size?: PlantId;
  onSizeChange?: (size: PlantId) => void;
  /** Oculta las píldoras de tamaño (cuando la página ya tiene su selector). */
  hideSizePicker?: boolean;
  /** Fondo donde va el visor: cambia el contraste de píldoras y chips. */
  tone?: "light" | "dark";
  className?: string;
}

type Part = Mesh<BufferGeometry, MeshStandardMaterial>;
interface Extras { area: string; shell: boolean; level: number }
interface Base { color: Color; opacity: number; transparent: boolean }
const isArea = (a: string): a is Area => (AREAS as readonly string[]).includes(a);
const extras = (m: Object3D) => m.userData as Partial<Extras>;

// Un GLB por tamaño, descargado una sola vez por sesión.
const cache = new Map<PlantId, Promise<Group>>();
function loadPlant(size: PlantId) {
  if (!cache.has(size)) {
    const p = new GLTFLoader().loadAsync(`/plantas/pyrocell_${size}.glb`).then((g) => g.scene);
    p.catch(() => cache.delete(size));
    cache.set(size, p);
  }
  return cache.get(size)!;
}

const reducedMotion = () => window.matchMedia("(prefers-reduced-motion: reduce)").matches;
const ease = (x: number) => 1 - (1 - x) ** 3;

interface Stage {
  renderer: WebGLRenderer;
  scene: Scene;
  camera: PerspectiveCamera;
  controls: OrbitControls;
  sun: DirectionalLight;
  ground: Mesh;
  plant: Group | null;
  parts: Part[];
  tween: { t0: number; fromPos: Vector3; toPos: Vector3; fromTgt: Vector3; toTgt: Vector3 } | null;
  visible: boolean;
}

export default function PlantViewer({ size: sizeProp, onSizeChange, hideSizePicker, tone = "light", className = "" }: PlantViewerProps) {
  const { t } = useI18n();
  const [ownSize, setOwnSize] = useState<PlantId>(400);
  const size = sizeProp ?? ownSize;
  const setSize = (s: PlantId) => (onSizeChange ? onSizeChange(s) : setOwnSize(s));

  const [area, setArea] = useState<Area | null>(null);
  const [present, setPresent] = useState<Area[]>([]); // áreas de la planta cargada
  const [inside, setInside] = useState(false);
  const [status, setStatus] = useState<"loading" | "ready" | "error">("loading");
  const hostRef = useRef<HTMLDivElement>(null);
  const stageRef = useRef<Stage | null>(null);
  const hoverRef = useRef<Area | null>(null);

  // Escena, cámara, luces y bucle de render: una vez por montaje.
  useEffect(() => {
    const host = hostRef.current!;
    const renderer = new WebGLRenderer({ antialias: true, alpha: true });
    renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
    renderer.outputColorSpace = SRGBColorSpace;
    renderer.toneMapping = ACESFilmicToneMapping;
    renderer.shadowMap.enabled = true;
    renderer.shadowMap.type = PCFSoftShadowMap;
    renderer.domElement.className = "block h-full w-full touch-none";
    host.appendChild(renderer.domElement);

    const scene = new Scene();
    scene.add(new HemisphereLight(0xf4f1e9, 0x3a3f4a, 1.6));
    const sun = new DirectionalLight(0xffffff, 2.2);
    sun.castShadow = true;
    sun.shadow.mapSize.set(2048, 2048);
    sun.shadow.bias = -0.0005;
    scene.add(sun, sun.target);
    const ground = new Mesh(new CircleGeometry(1, 64), new ShadowMaterial({ opacity: 0.22 }));
    ground.rotation.x = -Math.PI / 2;
    ground.receiveShadow = true;
    scene.add(ground);

    const camera = new PerspectiveCamera(32, 1, 0.1, 500);
    camera.position.set(30, 22, 34);
    const controls = new OrbitControls(camera, renderer.domElement);
    controls.enableDamping = true;
    controls.maxPolarAngle = Math.PI / 2.05; // nunca bajo el suelo
    controls.autoRotate = !reducedMotion();
    controls.autoRotateSpeed = 0.6;
    controls.addEventListener("start", () => (controls.autoRotate = false));

    const stage: Stage = { renderer, scene, camera, controls, sun, ground, plant: null, parts: [], tween: null, visible: true };
    stageRef.current = stage;

    const resize = () => {
      const { clientWidth: w, clientHeight: h } = host;
      if (!w || !h) return;
      renderer.setSize(w, h, false);
      camera.aspect = w / h;
      camera.updateProjectionMatrix();
    };
    const ro = new ResizeObserver(resize);
    ro.observe(host);
    resize();
    // Fuera de pantalla no se dibuja: ahorra batería en móviles.
    const io = new IntersectionObserver(([e]) => (stage.visible = e.isIntersecting));
    io.observe(host);

    let raf = 0;
    const loop = (now: number) => {
      raf = requestAnimationFrame(loop);
      if (!stage.visible || document.hidden) return;
      const tw = stage.tween;
      if (tw) {
        const k = Math.min(1, (now - tw.t0) / 700);
        camera.position.lerpVectors(tw.fromPos, tw.toPos, ease(k));
        controls.target.lerpVectors(tw.fromTgt, tw.toTgt, ease(k));
        if (k === 1) stage.tween = null;
      }
      controls.update();
      renderer.render(scene, camera);
    };
    raf = requestAnimationFrame(loop);

    return () => {
      cancelAnimationFrame(raf);
      ro.disconnect();
      io.disconnect();
      controls.dispose();
      renderer.dispose();
      ground.geometry.dispose();
      (ground.material as Material).dispose();
      host.removeChild(renderer.domElement);
      stageRef.current = null;
    };
  }, []);

  /** Mueve la cámara para encuadrar una caja. Sin animación si el usuario pidió menos movimiento. */
  const frame = useCallback((box: Box3, closeness = 1) => {
    const s = stageRef.current;
    if (!s || box.isEmpty()) return;
    const sphere = box.getBoundingSphere(new Sphere());
    const fit = Math.min(s.camera.fov, s.camera.fov * s.camera.aspect) / 2; // el eje más estrecho manda
    const dist = (sphere.radius / Math.sin(MathUtils.degToRad(fit))) * closeness;
    const dir = s.camera.position.clone().sub(s.controls.target).normalize();
    dir.y = Math.max(dir.y, 0.4);
    dir.normalize();
    const toPos = sphere.center.clone().addScaledVector(dir, dist);
    s.controls.minDistance = sphere.radius * 0.5;
    s.controls.maxDistance = dist * 2.5;
    if (reducedMotion()) {
      s.camera.position.copy(toPos);
      s.controls.target.copy(sphere.center);
      return;
    }
    s.tween = { t0: performance.now(), fromPos: s.camera.position.clone(), toPos, fromTgt: s.controls.target.clone(), toTgt: sphere.center.clone() };
  }, []);

  // Carga la planta del tamaño pedido y la cambia por la anterior.
  useEffect(() => {
    let alive = true;
    setStatus("loading");
    setArea(null);
    loadPlant(size)
      .then((src) => {
        const s = stageRef.current;
        if (!alive || !s) return;
        if (s.plant) s.scene.remove(s.plant);
        const plant = src.clone(true);
        const parts: Part[] = [];
        plant.traverse((o) => {
          if (!(o as Mesh).isMesh) return;
          const m = o as Part;
          // Si el mesh es hijo del nodo que trae los extras, los hereda.
          if (!extras(m).area && o.parent) Object.assign(m.userData, o.parent.userData);
          m.material = m.material.clone();
          m.userData.base = { color: m.material.color.clone(), opacity: m.material.opacity, transparent: m.material.transparent } satisfies Base;
          m.receiveShadow = true;
          parts.push(m);
        });
        s.plant = plant;
        s.parts = parts;
        const here = new Set(parts.map((m) => extras(m).area));
        setPresent(AREAS.filter((a) => here.has(a)));
        s.scene.add(plant);
        const box = new Box3().setFromObject(plant);
        const sph = box.getBoundingSphere(new Sphere());
        s.ground.scale.setScalar(sph.radius * 3);
        s.ground.position.set(sph.center.x, box.min.y + 0.01, sph.center.z);
        s.sun.position.set(sph.center.x + sph.radius, sph.center.y + sph.radius * 2, sph.center.z + sph.radius * 0.8);
        s.sun.target.position.copy(sph.center);
        const cam = s.sun.shadow.camera;
        cam.left = cam.bottom = -sph.radius * 1.5;
        cam.right = cam.top = sph.radius * 1.5;
        cam.far = sph.radius * 6;
        cam.updateProjectionMatrix();
        setStatus("ready");
      })
      .catch(() => alive && setStatus("error"));
    return () => {
      alive = false;
    };
  }, [size]);

  // Aplica cáscara visible u oculta y el resaltado del área elegida (o en hover).
  const paint = useCallback(() => {
    const s = stageRef.current;
    if (!s) return;
    const focus = area ?? hoverRef.current;
    const css = getComputedStyle(document.documentElement).getPropertyValue("--color-accent-bright").trim();
    const accent = new Color(css || "#3f6dff");
    for (const m of s.parts) {
      const e = extras(m);
      const base = m.userData.base as Base;
      m.visible = !(e.shell && (inside || area) && e.area !== area);
      const mine = !!focus && e.area === focus;
      const dim = !!area && !mine && e.area !== "exterior";
      m.material.color.copy(base.color);
      if (mine) m.material.color.lerp(accent, area ? 0.35 : 0.2);
      m.material.transparent = base.transparent || dim;
      m.material.opacity = dim ? 0.12 : base.opacity;
      m.material.depthWrite = !dim;
      m.castShadow = !e.shell && !dim;
    }
  }, [area, inside]);
  useEffect(paint, [paint, status]);

  // Encuadra el área elegida, o la planta completa al soltarla o al cambiar de tamaño.
  useEffect(() => {
    const s = stageRef.current;
    if (!s || status !== "ready") return;
    const box = new Box3();
    for (const m of s.parts) if (!area || extras(m).area === area) box.expandByObject(m);
    frame(box, area ? 1.6 : 0.72);
  }, [area, status, frame]);

  // Clic o toque (sin arrastre) sobre una pieza: elige su área. Hover en escritorio.
  useEffect(() => {
    const s = stageRef.current;
    if (!s) return;
    const el = s.renderer.domElement;
    const ray = new Raycaster();
    const pick = (ev: PointerEvent): Area | null => {
      const r = el.getBoundingClientRect();
      ray.setFromCamera(new Vector2(((ev.clientX - r.left) / r.width) * 2 - 1, -((ev.clientY - r.top) / r.height) * 2 + 1), s.camera);
      const targets = s.parts.filter((m) => m.visible && isArea(extras(m).area ?? "") && m.material.opacity > 0.5);
      const hit = ray.intersectObjects(targets, false)[0];
      return hit ? (extras(hit.object).area as Area) : null;
    };
    let down: { x: number; y: number } | null = null;
    const onDown = (ev: PointerEvent) => (down = { x: ev.clientX, y: ev.clientY });
    const onUp = (ev: PointerEvent) => {
      if (!down || Math.hypot(ev.clientX - down.x, ev.clientY - down.y) > 6) return;
      down = null;
      setArea(pick(ev));
    };
    const onMove = (ev: PointerEvent) => {
      if (ev.pointerType !== "mouse" || ev.buttons) return;
      const a = pick(ev);
      el.style.cursor = a ? "pointer" : "grab";
      if (a !== hoverRef.current) {
        hoverRef.current = a;
        paint();
      }
    };
    el.addEventListener("pointerdown", onDown);
    el.addEventListener("pointerup", onUp);
    el.addEventListener("pointermove", onMove);
    return () => {
      el.removeEventListener("pointerdown", onDown);
      el.removeEventListener("pointerup", onUp);
      el.removeEventListener("pointermove", onMove);
    };
  }, [paint]);

  const info = area ? t.plant.areas[area] : null;
  const idle =
    tone === "dark"
      ? "bg-white/10 text-paper-ink/85 hover:bg-white/20 hover:text-white"
      : "bg-black/5 text-text-secondary hover:bg-black/10 hover:text-text-primary";

  return (
    <div className={`flex flex-col gap-6 ${className}`}>
      {!hideSizePicker && (
        <div role="group" aria-label={t.plant.kicker} className="flex flex-wrap justify-center gap-3">
          {PLANTS.map((s) => (
            <button
              key={s}
              type="button"
              aria-pressed={s === size}
              onClick={() => setSize(s)}
              className={`rounded-full px-5 py-2.5 text-left transition-colors duration-200 ${
                s === size ? "bg-accent text-on-accent" : idle
              }`}
            >
              <span className="block font-display text-sm font-semibold">{t.plant.sizes[s][0]}</span>
              <span className={`block text-xs ${s === size ? "text-on-accent/80" : "opacity-75"}`}>{t.plant.sizes[s][1]}</span>
            </button>
          ))}
        </div>
      )}

      <div className="relative aspect-[4/3] w-full overflow-hidden rounded-3xl bg-gradient-to-b from-carbon-soft to-carbon sm:aspect-[16/10]">
        <div ref={hostRef} className="absolute inset-0" role="img" aria-label={`${t.plant.kicker}: ${t.plant.sizes[size][0]}`} />

        <div
          className={`pointer-events-none absolute inset-0 flex items-center justify-center text-sm text-paper-ink/80 transition-opacity duration-500 ${
            status === "ready" ? "opacity-0" : "opacity-100"
          }`}
          aria-live="polite"
        >
          {status === "error" ? t.plant.error : status === "loading" ? t.plant.loading : ""}
        </div>

        <button
          type="button"
          onClick={() => setInside((v) => !v)}
          aria-pressed={inside}
          className={`absolute right-3 top-3 rounded-full px-4 py-2 text-sm font-display font-semibold transition-colors duration-200 ${
            inside ? "bg-accent text-on-accent" : "bg-white/10 text-paper-ink/85 hover:bg-white/20 hover:text-white"
          }`}
        >
          {inside ? t.plant.outside : t.plant.inside}
        </button>

        <div
          className={`absolute inset-x-3 bottom-3 max-w-sm rounded-2xl bg-carbon/85 p-4 text-paper-ink backdrop-blur transition-all duration-300 sm:right-auto ${
            info ? "translate-y-0 opacity-100" : "pointer-events-none translate-y-3 opacity-0"
          }`}
          aria-live="polite"
        >
          {info && (
            <>
              <p className="font-display text-base font-semibold text-white">{info[0]}</p>
              <p className="mt-1 text-sm text-paper-ink/80">{info[1]}</p>
              <button type="button" onClick={() => setArea(null)} className="mt-3 rounded-full bg-white/10 px-3 py-1 text-xs font-semibold hover:bg-white/20">
                {t.plant.all}
              </button>
            </>
          )}
        </div>
        {!info && status === "ready" && (
          <p className="pointer-events-none absolute bottom-3 left-4 hidden text-xs text-paper-ink/60 sm:block">{t.plant.hint}</p>
        )}
      </div>

      <div role="group" aria-label={t.plant.all} className="flex flex-wrap justify-center gap-x-3 gap-y-3 pt-2">
        {present.map((a) => (
          <button
            key={a}
            type="button"
            aria-pressed={a === area}
            onClick={() => setArea(a === area ? null : a)}
            className={`rounded-full px-4 py-2 text-sm font-medium transition-colors duration-200 ${
              a === area ? "bg-accent text-on-accent" : idle
            }`}
          >
            {t.plant.areas[a][0]}
          </button>
        ))}
      </div>
    </div>
  );
}
