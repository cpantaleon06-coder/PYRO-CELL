import { lazy, Suspense, useEffect, useState } from "react";

/** Cada vista se carga en su propio chunk: la landing no descarga Recharts ni
 *  los paneles del dashboard, y el bundle inicial queda bajo el límite de 500 kB. */
const Dashboard = lazy(() =>
  import("./components/Dashboard").then((m) => ({ default: m.Dashboard })),
);
const Platform = lazy(() =>
  import("./platform/Platform").then((m) => ({ default: m.Platform })),
);
const Landing = lazy(() =>
  import("./components/Landing").then((m) => ({ default: m.Landing })),
);

/** Ruteo mínimo por hash, sin dependencias: la landing da contexto en `/` y el
 *  dashboard vive en `#/dashboard`, de modo que ambos son enlazables y el botón
 *  "atrás" del navegador funciona. */
function useHashRoute() {
  const [hash, setHash] = useState(() => window.location.hash);
  useEffect(() => {
    const onChange = () => setHash(window.location.hash);
    window.addEventListener("hashchange", onChange);
    return () => window.removeEventListener("hashchange", onChange);
  }, []);
  return hash;
}

function App() {
  const hash = useHashRoute();
  const isDashboard = hash.startsWith("#/dashboard");
  const isPlatform = hash.startsWith("#/plataforma");

  // Cada cambio de vista arranca arriba; si no, se hereda el scroll de la landing.
  useEffect(() => {
    window.scrollTo(0, 0);
  }, [isDashboard, isPlatform]);

  return (
    <Suspense fallback={<div className="min-h-screen" aria-busy="true" />}>
      {isPlatform ? (
        <Platform onBack={() => (window.location.hash = "")} />
      ) : isDashboard ? (
        <Dashboard onBack={() => (window.location.hash = "")} />
      ) : (
        <Landing onEnter={() => (window.location.hash = "#/dashboard")} />
      )}
    </Suspense>
  );
}

export default App;
