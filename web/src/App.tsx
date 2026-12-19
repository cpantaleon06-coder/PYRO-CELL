import { lazy, Suspense, useEffect, useState } from "react";

/** Cada vista en su propio chunk: three.js solo baja cuando se abre el visor. */
const Landing = lazy(() => import("./components/Landing").then((m) => ({ default: m.Landing })));
const Simulator = lazy(() => import("./components/Simulator").then((m) => ({ default: m.Simulator })));

/** Ruteo por hash, sin dependencias. #/dashboard y #/plataforma (enlaces viejos) abren el simulador. */
function useHashRoute() {
  const [hash, setHash] = useState(() => window.location.hash);
  useEffect(() => {
    const onChange = () => setHash(window.location.hash);
    window.addEventListener("hashchange", onChange);
    return () => window.removeEventListener("hashchange", onChange);
  }, []);
  return hash;
}

export default function App() {
  const hash = useHashRoute();
  const isSim = /^#\/(simulador|dashboard|plataforma)/.test(hash);
  useEffect(() => {
    window.scrollTo(0, 0);
  }, [isSim]);
  return (
    <Suspense fallback={<div className="min-h-screen" aria-busy="true" />}>{isSim ? <Simulator /> : <Landing />}</Suspense>
  );
}
