# Legacy MATLAB (reference only, not maintained)

These files are kept for reference only. They are not maintained, not ported, and not a source of design values.
The current model is the Python package in [`pyrocell/`](../../pyrocell/README.md); its parameters are in `pyrocell/params/registry.yaml`.

| File | What it was |
|---|---|
| `PyroCell_Completo_MATLAB.m` | 8-tab desktop GUI (balance, arsenic, routes, Monte Carlo, economics, 3D views). Its parameters do not match the registry (see `docs/plan-maestro/registro-parametros-conciliacion.md`). |
| `plano.m`, `draw_box.m` | 3D drawing of the old plant layout. Replaced by the FreeCAD models in `cad/`. |
| `rio-limpieza.m` | River plastic stream (stream 2). |
| `sargazo.m`, `constantes.m` | Reconstructed from the old 1,500 kg/day web model. |
| `cpp_port/` | C++17 port of the calculations in `PyroCell_Completo_MATLAB.m` (December 2026). Frozen with the MATLAB it ports; not maintained. |
