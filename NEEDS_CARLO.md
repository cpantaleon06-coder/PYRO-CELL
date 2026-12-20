# Lo que solo tú puedes hacer (Carlo)

Claude Code escribe aquí cada paso que necesita una persona. Todo lo demás lo hace solo.
Regla: cada fila tiene un borrador listo. Tú lo envías o lo haces. Máximo 60 líneas.

| ID | Qué hacer | Por qué | Borrador | Desbloquea |
|---|---|---|---|---|
| N1 | Decir en qué máquina corre Ollama (Emilio lab) y su URL, por ejemplo http://192.168.x.x:11434 | La IA local resume y extrae datos | (ninguno) | Tareas de IA local. Sin esto sigue con haiku |
| N2 | Pedir cotización a un laboratorio acreditado (arsénico total e inorgánico, sales, humedad, cenizas, 3 sitios) | Es el dato que más mueve la decisión | outbox/ (lo crea M4.1) | Etapa 1, G3 |
| N3 | Pedir carta de un proveedor de sargazo | Compuerta de abasto G1 | outbox/ (lo crea M4.1) | G1 |
| N4 | Pedir 2 cartas de compradores (alginato, extracto, bioestimulante o biochar) | Compuerta de demanda G2 | outbox/ (lo crea M4.1) | G2 |
| N5 | Enviar la consulta a Conapesca sobre permisos | Etapa 11 | outbox/ (lo crea M4.1) | G3 |
| N6 | Confirmar capacidad nominal de planta (EDB-21) | Define el tamaño de todos los cálculos | memory/DECISIONS.md | M3 |
| N7 | Aprobar definiciones de sargazo limpio, sucio y sin lavar (L/U/N) | El plan de caracterización las necesita | docs/plan-maestro/ | Etapa 1 |
| N8 | Decir qué significan los lavados W0, W1, W2 y W3. Propuesta: W0 sin lavar, W1 agua dulce, W2 agua caliente 90 °C, W3 agua caliente con ácido cítrico | El Plan Maestro no los define (lista 7 alternativas sin nombre). La propuesta sale de la prueba PC-03 | docs/engine/GAP.md (conflicto C1) | M1.2(e) |
| N9 | Decir si agrego al repo 3 archivos de tu carpeta Descargas: pyrocell_sargassum_sim.m, pyrocell_sargassum_sim_v2.m y constantes.mlx | Los documentos del plan dicen que el primero no se encontró. Sí existe | docs/engine/MATLAB_PORT.md | Cierra el hueco SRC-11. No detiene nada |
| N10 | Confirmar la plantilla del escenario de impacto del sitio: ~25 empleos directos a 20 t/d (3 turnos × 6 personas + 7 de día) | El modelo no trae número de empleos; el sitio lo muestra como supuesto | web/src/data/impact.ts | Solo el sitio. No detiene nada |

Cuando termines algo: pon el resultado en `data/lab/inbox/` (datos de laboratorio, con su PDF en `data/lab/reports/`) o en `data/gates.yaml` (cartas). Luego escribe `/run`.
