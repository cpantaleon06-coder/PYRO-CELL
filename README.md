# PYRO-CELL

**A digital simulation of a coastal circular-economy pipeline that turns Sargassum seaweed into biochar, energy, and clean water, while protecting the aquatic ecosystems the OneAquaHealth mission exists to defend.**

![PYRO-CELL dashboard](./web/public/dashboard-screenshot.png)

> **Pyro-Cell Engineering Platform (MVP)** — `#/plataforma` in the app: process diagram, mass, water, energy and arsenic balances, assumption register, scenario comparison and preliminary economics, computed in the browser from the Python model. See [docs/PLATAFORMA_MVP.md](docs/PLATAFORMA_MVP.md).

## Inspiration

Sargassum blooms are not just a beach nuisance. As the mats decompose on the shore, they drive hypoxia and eutrophication in coastal waters, release hydrogen sulfide, and can leach arsenic and heavy metals into the water column. 2026 is already a near-record bloom year across the Atlantic and Caribbean.

**Why this is a "Healthy Waters, Healthy Ecosystems, Healthy Communities" problem, not just a marine one.** The Yucatán Peninsula, where most of this bloom lands, sits on one of the largest karst aquifer systems on Earth, and it is not two separate water bodies. Coastal cities like Tulum depend almost exclusively on this groundwater for their urban water supply, and the same karst network connects that groundwater to the coast through submarine discharge in one direction and saltwater intrusion in the other, extending several kilometers inland. What decomposes at the shoreline is mechanically linked, through documented hydrogeology, not metaphor, to the freshwater system these communities drink from. Protecting that coastline is protecting the urban freshwater ecosystem OneAquaHealth exists to defend, not a tangentially related cause.

We started this project asking a narrower question, whether a pyrolysis pipeline for Sargassum could be energy self-sufficient. It became a broader one once we realized the real judge-facing story is not energy for its own sake: it is that removing the biomass before it decomposes is itself a water-protection intervention, and the energy design is what makes that intervention operationally sustainable rather than a one-off cleanup.

## What it does

PYRO-CELL is a client-side simulation dashboard, not a physical prototype, that models a full valorization pipeline from wet, freshly-harvested Sargassum to biochar, syngas, bio-oil, and a candidate water-treatment product, with every number traceable to a cited source or explicitly marked as our own estimate.

**Five modules, all live in the deployed app:**

- **Energy balance**: mass and thermal balance across mechanical dewatering (centrifuge), passive solar drying (greenhouse + evacuated-tube thermal collectors), and pyrolysis. Reactor temperature is a single shared slider (400-600°C) that now drives both the energy module and the economic module together, closing a disconnect we found and fixed mid-build.
- **Economic model**: NPV, breakeven price, and a sensitivity slider on Sargassum acquisition cost, interpolated from the three scenarios published in Cheatham et al. (2026), not a black box.
- **Seasonality**: a month and reserve-buffer simulator implementing our own hybrid supply strategy (partial buffer, reduced-rate operation in the scarcity core), since Sargassum arrival is seasonal and the original design assumed a constant year-round feed.
- **Resilience monitoring (Track 6)**: a two-layer hybrid, a real offline snapshot of Météo-France/CNRM satellite Sargassum detection data (Odatis, DOI 10.12770/1eb82d09) calibrated against a seasonal projection layer. No live network dependency, so the demo can never fail from an external outage, and the UI always labels which layer produced the number on screen.
- **AI-assisted validation (Track 3)**: a Vercel Edge Function that evaluates simulated citizen observations of Sargassum sightings using Groq (an open-weight model, since the team does not have Claude API access), with structured-output reasoning, deterministic pre-checks, and a human-in-the-loop review flag whenever confidence is low or an anomaly is detected. This is explainable AI in the literal sense the track asks for, not a black-box classifier.

## The platform: three streams

PYRO-CELL applies one principle in three places: **remove the biomass before it decomposes, and pay for the removal with what it yields.** Only the first stream is fully modelled; the other two are stated at the level of confidence they actually have.

### Stream 01 — Coastal Sargassum *(simulated and verified)*

Pelagic Sargassum is intercepted on the Quintana Roo shoreline and converted into biochar, syngas, bio-oil and a candidate water-treatment product. This is the stream the dashboard simulates end to end.

| Figure | Value | Basis |
| --- | --- | --- |
| Plant line (updated 2026-12-15; the dashboard reads the Python model results) | **PyroCell modular**: one process and one machine set (2.0 t/day), two building options. **400 m²** (default): 2,000 kg/day fresh [S, design decision]. **200 m²**: 693 kg/day fresh [E], the drying capacity of its carts | `pyrocell/params/line_pyrocell.yaml`, computed by `pyrocell.line` from the CAD drying area and the registry drying rate (3 kg/m²/day base, 5 sensitivity) |
| Fresh Sargassum processed (400 m²) | 2,000 kg/day at 80 % moisture (77–83 %) | Parameter Register (`fresh_moisture_wb`) |
| Water removed, screw press (400 m²) | 635 kg/day | Python model (`results.generated.json`), E |
| Dry bales (400 m²) | 459.6 kg/day at 15 % moisture | Python model, E |
| Biochar (400 m²) | route B 47.7–87.4 kg/day; route T 154.7–267.2 kg/day (mode 203.1) | Python model, E. Range = ends of the pyrolysis char yield (B residue 0.30–0.55; T bale 0.396–0.684) |
| Energy self-sufficiency (400 m²) | route B 21–28 %; route T 35–66 % (the rest is external fuel) | Python model, E |
| Seasonal buffer | 22.5 t / 112.6 m³ / 49 days (400 m²); 7.8 t (200 m², route B) | **Own design decision** (49 days of the model's bale output) |

Plant layout: [`plano.m`](./legacy/matlab/plano.m), rendered interactively at `/planta-3d.html`.

### Stream 02 — River-Limpieza *(new design)*

A river interceptor stops plastic before it reaches the ocean, feeding a shore facility that either mechanically recycles it or pyrolyses it into oil. A separate reactor from the Sargassum line, because the chemistry is different.

![River interceptor](./web/public/interceptor-rio.png)
![Shore processing facility](./web/public/planta-rio.png)

| Figure | Value | Basis |
| --- | --- | --- |
| Interceptor capacity | 50,000 kg/day | **Real spec**, The Ocean Cleanup Interceptor Original |
| Hull dimensions | 8 × 24 × 5 m, 100 % solar + Li-ion battery | **Real spec** |
| Barge | 6 containers, 50 m³ | **Real spec** |
| Plastic fraction of floating debris | 70 % → 35,000 kg/day | **Supported**: Benioff Ocean Science Lab (66 %) and Krueng Aceh river study (77.8 %), rounded down conservatively |
| Mechanical / pyrolysis split | 50 / 50 → 17,500 kg/day each | **Illustrative assumption**, no characterisation of the collected plastic |
| Pyrolysis oil yield | 65 % → 11,375 kg/day | **Assumption**, typical literature figure, not measured here |
| Non-plastic fraction | 30 % → 15,000 kg/day | To external waste management |

**Open item:** plastic pyrolysis needs off-gas treatment, and its regulatory classification in Mexico is still unverified. Model: [`rio-limpieza.m`](./legacy/matlab/rio-limpieza.m).

### Stream 03 — Organic waste *(concept)*

Anaerobic digestion and composting for the organic fraction that currently ends up in landfill, where its leachate threatens the same karst aquifer the coast drinks from.

**Not dimensioned.** There is no volume characterisation, no mass balance and no model for this stream yet. It is listed because it completes the platform logic, not because it has been engineered. Any figure here would be invented, so none is given.

## How we built it

Frontend is React + Vite + TypeScript + Tailwind v4 + Recharts, deployed to Vercel. All physical and economic constants live in one typed module (`web/src/lib/constants.ts`), each with a source comment, so the UI can never silently drift from the research behind it.

Independent of the web app, we modeled the original single-tower plant (1,500 kg/day at 82% moisture) in MATLAB. [`sargazo.m`](./legacy/matlab/sargazo.m) is the mass and energy balance, with its constants in [`constantes.m`](./legacy/matlab/constantes.m). The original `sargazo.m` and `constantes.mlx` were never published in this repository; the versions here are reconstructions (December 2026) of the first web model. [`plano.m`](./legacy/matlab/plano.m) is a 3D plant layout covering intake and centrifuging, the solar drying stage, the pyrolysis reactor with a CSP/syngas hybrid heating architecture, and a biochar filter bank for water treatment, including a thermal regeneration loop back into the reactor for spent filter media. [`rio-limpieza.m`](./legacy/matlab/rio-limpieza.m) models stream 2: a river interceptor feeding an on-shore processing plant. The shared helper [`draw_box.m`](./legacy/matlab/draw_box.m) lets both layouts run in MATLAB and Octave.

The current plant is the PyroCell modular line: its process model is the Python package in [`pyrocell/`](./pyrocell/README.md), its FreeCAD layout is in [`cad/`](./cad/), and its design documents are in [`docs/`](./docs/README.md). The MATLAB files describe the earlier design and do not follow it.

`PyroCell_Completo_MATLAB.m` is a standalone MATLAB app (uses `uifigure` and `exportgraphics`, so MATLAB R2020a or later) with 8 tabs: mass balance and moisture stages, arsenic cleanup by stage, Atlantic drift routes, satellite arrival radar, machinery and CAPEX, six economic models, by-products per stage, and a downloads center for figures and code. All MATLAB files, and the C++ port of this app, are in [`legacy/matlab/`](./legacy/matlab/README.md): reference only, not maintained. Its parameters do not match the Python model registry (see `docs/plan-maestro/registro-parametros-conciliacion.md`), so it is not a source of design values.

## Challenges we ran into

- **A unit mismatch that inflated our own syngas energy by roughly 6x.** An early MATLAB script multiplied a per-kg-of-syngas HHV directly by total dry mass without applying the syngas mass yield first. We caught it by recomputing independently and comparing against our own already-verified figures.
- **A silent architectural gap between the energy and economic modules.** The economic model let a user slide reactor temperature from 400 to 800°C, but the energy module was hard-coded to Milledge et al.'s 400°C figures regardless. We only found this because a MATLAB plant sketch forced a single concrete biochar-yield number, which made the mismatch impossible to ignore. Fixed by making pyrolysis heat a function of temperature and reconciling both modules to a shared 400-600°C design range.
- **A moisture-basis error that had been silently propagating for days.** We had been modeling the process at 80% initial moisture; the actual figure in Cheatham et al. (2026), and in our own team's original MATLAB constants file (not published here; see `constantes.m` for the reconstruction), is 82%. That two-point difference cascades through every downstream number (water removed, energy required, collector area, buffer size). We traced and corrected it everywhere once it surfaced.
- **A plant sketch that would not even parse.** An early version of `plano.m` had an unclosed `for` loop that made the script fail before drawing anything, plus a cylinder with its height and radius axes accidentally swapped, rendering the pyrolysis furnace as a flattened disc instead of a vertical reactor. We installed Octave in our build environment specifically to execute and visually verify the fix rather than trust a code read.
- **Realizing our own arsenic warning cuts both ways.** We had flagged that sargassum bioaccumulates arsenic, a risk for biochar used in soil or construction. Researching biochar as a water filter surfaced literature showing sargassum-derived biochar (particularly iron-oxide-modified) can adsorb arsenic from water, but no study we found tests whether *our* biochar's own bioaccumulated arsenic leaches back out under filtration conditions. We are treating that as an open safety question requiring a real leaching test, not an assumption either way.

## Accomplishments we're proud of

- A real satellite-data pipeline (not a placeholder): our extraction script pulled genuine daily Sargassum detection data from the Ifremer/CERSAT archive for the Mexican Caribbean box, and in doing so found that the real observed bloom peak is July-August, not June-July as the secondary sources we started with assumed.
- A working, structured-output AI validation endpoint with a real fallback chain (structured JSON, then free-text parsing, then a safe human-review default), not a demo that only works on the happy path.
- A fully reconciled physical and economic model, three separate design decisions (moisture basis, greenhouse efficiency, reactor temperature) made explicitly and propagated consistently through every document and every constant in the codebase, with the disagreements between our own sources documented rather than hidden.

## What we learned

Pre-treatment dominates the energy budget far more than the reactor itself: mechanical dewatering and passive solar drying determine whether the whole pipeline is energy-positive, long before pyrolysis chemistry matters. And research rigor has a compounding return: nearly every "small" correction in this build (a unit error, a moisture basis, a temperature mismatch) was only caught because an earlier verification habit made the next inconsistency visible.

## The bigger vision

Everything above is what exists today: a verified, working simulation. What follows is deliberately framed as vision, not as something built, because presenting it any other way would misrepresent the project.

**The idea we're building toward:** a network of coastal plants across the Mexican Caribbean, and eventually the wider Caribbean basin and West Africa, wherever pelagic Sargassum makes landfall, that convert contaminated seaweed into two products at once: clean energy (biochar, syngas, bio-oil) and a second output stream of treated water, using a multi-barrier system (biochar adsorption, followed by iron-oxide/hydroxide polishing, with reverse osmosis as an optional higher-assurance barrier) engineered specifically to address the arsenic-leaching question we flagged rather than around it.

**Why this isn't just aspiration.** The market this plugs into is real and growing fast, not a hypothetical future:

- The global biochar market is valued at roughly $700-800M in 2025-2026 and multiple independent market research firms project it reaching $1.6-2.6B by 2033-2035, at a compound annual growth rate around 11-14.5%.
- Corporate demand for durable carbon removal is projected to grow roughly 25x by 2030, reaching 40-200 million tonnes of CO2-equivalent per year. Microsoft alone contracted 1.24 million tonnes of biochar carbon removal in 2025; Google contracted 100,000 tonnes through a partnership with an Indian biochar producer the same year.
- Water treatment and filtration is already tracked as a distinct, named application segment in industry biochar market reports, alongside agriculture and construction, not a speculative use case we're inventing.
- An estimated $15.2B in industry-wide investment is projected to be needed to meet forecast biochar demand growth through the 2030s, which is as much a statement about where capital is already moving as about future need.

**What would have to be true first.** The leaching test on our own biochar, real reactor engineering sizing, and CSP field sizing, all already listed above, are not footnotes to this vision, they are its prerequisites. We are choosing to say that plainly rather than let the scale of the opportunity paper over what is still unverified.

## What's next for PYRO-CELL

- A real leaching test on our own biochar before treating the water-filter application as validated, not just adsorption-capable. If leaching is significant, the multi-barrier design (iron-oxide/hydroxide polishing after the biochar stage, reverse osmosis as an optional deeper barrier) is our proposed mitigation, engineered specifically for that failure mode, not a generic add-on.
- Actual reactor engineering sizing (volume, residence time) for the throughput we model; our current 3D plant sketch uses illustrative dimensions, not a calculated vessel.
- Sizing the CSP field and off-gas treatment for thermal regeneration of spent filter biochar, since some adsorbed metals can volatilize at regeneration temperatures.
- Revenue-model update: current economics use a $100/t biochar baseline for comparability with Cheatham et al.; the 2026 market (certified biochar plus carbon credits) trades at $400-1,200/t physical and $150-400/tCO2e, pending the characterization work certification requires.
