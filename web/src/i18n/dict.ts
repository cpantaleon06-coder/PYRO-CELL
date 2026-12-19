// Textos del sitio. Reglas: frases cortas, sin cifras del modelo, precios, rendimientos ni
// nombres internos de equipos; que lo entienda un experto y un niño de primaria.
// El español es la fuente: el inglés se tipa contra él y el build falla si falta una clave.
import type { Area, PlantId } from "../components/PlantViewer";

type Item = { title: string; body: string };

const es = {
  meta: { title: "PYRO-CELL · Del sargazo a productos" },
  switcher: { label: "Idioma", names: { es: "Español", en: "English" } },
  nav: { plant: "La planta", business: "Modelo", progress: "Avance", sim: "Simulador" },
  hero: {
    kicker: "Startup de economía circular · Caribe mexicano",
    title: "Convertimos el sargazo en productos.",
    lead: "PYRO-CELL es una planta modular que recibe el sargazo que llega a la costa y lo transforma en alginato, biochar y la energía que la propia planta necesita. Cabe donde hay poco espacio, cerca de donde llega el alga.",
    cta: "Explora la planta",
    sim: "Abre el simulador",
  },
  problem: {
    kicker: "El problema",
    title: "El sargazo llega cada año y hoy se entierra.",
    body: "Cuando se pudre en la playa ensucia el agua y el aire de la costa. Recogerlo cuesta y casi todo termina en un relleno. Nosotros lo vemos al revés: es materia prima que llega sola.",
  },
  what: {
    title: "Qué hacemos",
    items: [
      { title: "Lo recibimos fresco", body: "Antes de que se pudra, para que no contamine." },
      { title: "Lo separamos en productos", body: "Cada parte del alga tiene un uso y un comprador." },
      { title: "Usamos lo que sobra", body: "Los residuos dan calor y gas a la propia planta. Nada se tira." },
    ] as Item[],
  },
  plant: {
    kicker: "La planta",
    title: "Tres tamaños y una planta de biogás.",
    body: "La línea usa el mismo proceso y las mismas máquinas, y donde no hay terreno crece hacia arriba. La planta de biogás convierte el sargazo solo en energía. Toca una zona para ver qué pasa ahí.",
    sizes: {
      200: ["Compacta", "Un módulo"],
      400: ["Doble", "Dos módulos"],
      800: ["Vertical", "Crece hacia arriba"],
      biogas: ["Biogás", "Planta independiente"],
    } as Record<PlantId, [string, string]>,
    inside: "Ver por dentro",
    outside: "Ver por fuera",
    all: "Toda la planta",
    hint: "Arrastra para girar · pellizca o usa la rueda para acercar",
    loading: "Cargando la planta…",
    error: "No se pudo cargar el modelo 3D.",
    areas: {
      recepcion: ["Recepción", "Llega el sargazo, se lava y se prepara para el proceso."],
      ensilado: ["Almacén", "El sargazo se guarda tapado para tener alimento todo el año."],
      secado: ["Secado", "Carros con charolas secan el alga con el calor que sobra en la planta."],
      extraccion: ["Extracción", "Aquí se separa el alginato, un espesante natural."],
      laboratorio: ["Laboratorio", "Cada lote se revisa antes de salir."],
      pirolisis: ["Pirólisis", "Un horno sin oxígeno convierte el residuo en biochar y gas."],
      digestores: ["Biodigestores", "Bacterias sin oxígeno convierten la materia orgánica en biogás."],
      energia: ["Energía y agua", "El gas se limpia y se vuelve calor y electricidad. El agua se recupera."],
      digestato: ["Lodos", "Lo que sale de los digestores se separa en sólido y agua."],
    } as Record<Area, [string, string]>,
  },
  products: {
    title: "Lo que sale del sargazo",
    items: [
      { title: "Alginato", body: "Espesante natural para alimentos, cosmética e industria." },
      { title: "Biochar", body: "Carbón vegetal estable para suelos y filtros." },
      { title: "Energía", body: "Biogás y gas del horno que hacen funcionar la planta." },
      { title: "Agua", body: "Agua que se recupera del proceso y se vuelve a usar." },
    ] as Item[],
  },
  business: {
    kicker: "Modelo de negocio",
    title: "Vendemos productos, no limpieza.",
    items: [
      { title: "Varios ingresos", body: "La misma tonelada de sargazo deja más de un producto para vender." },
      { title: "Modular", body: "Se elige el tamaño según el lugar y crece por módulos o por pisos." },
      { title: "Junto a la costa", body: "Se instala cerca de donde llega el alga: menos transporte, alga más fresca." },
      { title: "Energía propia", body: "Aprovecha sus residuos para producir su calor y su gas." },
    ] as Item[],
  },
  progress: {
    kicker: "Dónde estamos",
    title: "De hackathon a empresa.",
    body: "PYRO-CELL nació en el OneAquaHealth IEEE Global Hackathon 2026. Hoy es una startup con un diseño industrial completo y un plan para su primera planta.",
    done: "Hecho",
    next: "Sigue",
    doneItems: [
      "Modelo digital de toda la planta, probado de punta a punta",
      "Ingeniería en 3D de tres tamaños de planta",
      "Análisis de costos, energía y temporadas",
      "Fichas de producto y plan de pruebas",
    ],
    nextItems: ["Pruebas de laboratorio con sargazo real", "Cotizaciones con fabricantes", "Primera planta piloto en el Caribe mexicano"],
  },
  cta: { title: "Mira cómo trabaja durante el año.", body: "Elige una planta y mueve los meses.", button: "Abrir el simulador" },
  footer: "PYRO-CELL · Caribe mexicano",
  sim: {
    back: "Inicio",
    title: "Simulador",
    lead: "Elige una planta y mueve el mes. Así trabaja durante el año.",
    step1: "Elige una planta",
    step2: "Mueve el mes",
    step3: "Lo que sale cada día",
    play: "Ver el año",
    pause: "Pausa",
    arrivals: "Sargazo que llega",
    processed: "Lo que procesa la planta",
    reserve: "Pacas guardadas",
    season: {
      high: "Temporada alta: llega más sargazo del que la planta procesa. Lo que sobra se seca y se guarda en pacas.",
      mid: "La planta procesa lo que llega.",
      low: "Llega poco sargazo. La planta sigue trabajando con las pacas que guardó.",
    },
    outputsNote: "Las barras comparan las tres plantas. Gracias a las pacas, la planta produce parejo todo el año.",
  },
};

export type Dict = typeof es;

const en: Dict = {
  meta: { title: "PYRO-CELL · From sargassum to products" },
  switcher: { label: "Language", names: { es: "Español", en: "English" } },
  nav: { plant: "The plant", business: "Model", progress: "Progress", sim: "Simulator" },
  hero: {
    kicker: "Circular economy startup · Mexican Caribbean",
    title: "We turn sargassum into products.",
    lead: "PYRO-CELL is a modular plant that takes the sargassum landing on the coast and turns it into alginate, biochar and the energy the plant itself runs on. It fits where space is tight, close to where the seaweed arrives.",
    cta: "Explore the plant",
    sim: "Open the simulator",
  },
  problem: {
    kicker: "The problem",
    title: "Sargassum arrives every year, and today it gets buried.",
    body: "As it rots on the beach it fouls the coast's water and air. Collecting it costs money and most of it ends up in a landfill. We see it the other way around: raw material that delivers itself.",
  },
  what: {
    title: "What we do",
    items: [
      { title: "We take it fresh", body: "Before it rots, so it does not pollute." },
      { title: "We split it into products", body: "Every part of the seaweed has a use and a buyer." },
      { title: "We use what is left", body: "Residues give heat and gas to the plant itself. Nothing is thrown away." },
    ],
  },
  plant: {
    kicker: "The plant",
    title: "Three sizes and a biogas plant.",
    body: "The line uses the same process and the same machines, and where there is no land it grows upward. The biogas plant turns sargassum into energy only. Tap an area to see what happens there.",
    sizes: { 200: ["Compact", "One module"], 400: ["Double", "Two modules"], 800: ["Vertical", "Grows upward"], biogas: ["Biogas", "Stand-alone plant"] },
    inside: "See inside",
    outside: "See outside",
    all: "Whole plant",
    hint: "Drag to rotate · pinch or scroll to zoom",
    loading: "Loading the plant…",
    error: "The 3D model could not be loaded.",
    areas: {
      recepcion: ["Intake", "Sargassum arrives, gets washed and is made ready for the process."],
      ensilado: ["Storage", "Sargassum is kept covered so there is feed all year."],
      secado: ["Drying", "Carts with trays dry the seaweed with the plant's spare heat."],
      extraccion: ["Extraction", "Alginate, a natural thickener, is separated here."],
      laboratorio: ["Laboratory", "Every batch is checked before it leaves."],
      pirolisis: ["Pyrolysis", "An oven without oxygen turns the residue into biochar and gas."],
      digestores: ["Digesters", "Bacteria without oxygen turn organic matter into biogas."],
      energia: ["Energy and water", "The gas is cleaned and becomes heat and power. Water is recovered."],
      digestato: ["Sludge", "What leaves the digesters is split into solids and water."],
    },
  },
  products: {
    title: "What comes out of sargassum",
    items: [
      { title: "Alginate", body: "A natural thickener for food, cosmetics and industry." },
      { title: "Biochar", body: "Stable plant charcoal for soils and filters." },
      { title: "Energy", body: "Biogas and oven gas that run the plant." },
      { title: "Water", body: "Water recovered from the process and used again." },
    ],
  },
  business: {
    kicker: "Business model",
    title: "We sell products, not cleanup.",
    items: [
      { title: "Several revenues", body: "The same tonne of sargassum yields more than one product to sell." },
      { title: "Modular", body: "Pick the size for the site; it grows by modules or by floors." },
      { title: "On the coast", body: "Installed near where the seaweed lands: less hauling, fresher seaweed." },
      { title: "Own energy", body: "It uses its residues to make its own heat and gas." },
    ],
  },
  progress: {
    kicker: "Where we are",
    title: "From hackathon to company.",
    body: "PYRO-CELL was born at the OneAquaHealth IEEE Global Hackathon 2026. Today it is a startup with a complete industrial design and a plan for its first plant.",
    done: "Done",
    next: "Next",
    doneItems: [
      "Digital model of the whole plant, tested end to end",
      "3D engineering of three plant sizes",
      "Cost, energy and seasonal analysis",
      "Product sheets and test plan",
    ],
    nextItems: ["Lab tests with real sargassum", "Quotes from equipment makers", "First pilot plant in the Mexican Caribbean"],
  },
  cta: { title: "See how it works through the year.", body: "Pick a plant and move the months.", button: "Open the simulator" },
  footer: "PYRO-CELL · Mexican Caribbean",
  sim: {
    back: "Home",
    title: "Simulator",
    lead: "Pick a plant and move the month. This is how it works through the year.",
    step1: "Pick a plant",
    step2: "Move the month",
    step3: "What comes out each day",
    play: "Play the year",
    pause: "Pause",
    arrivals: "Sargassum arriving",
    processed: "What the plant processes",
    reserve: "Stored bales",
    season: {
      high: "High season: more sargassum arrives than the plant processes. The surplus is dried and stored as bales.",
      mid: "The plant processes what arrives.",
      low: "Little sargassum arrives. The plant keeps working with the bales it stored.",
    },
    outputsNote: "The bars compare the three plants. Thanks to the bales, the plant produces evenly all year.",
  },
};

export const DICTS = { es, en };
