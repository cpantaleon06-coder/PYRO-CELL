# Port C++ de `PyroCell_Completo_MATLAB.m`

Solo los cálculos (rutas, pirólisis, VAN, Monte Carlo, 6 modelos económicos, maquinaria, subproductos, balance de humedad). La interfaz, gráficas y exportación no se portan.

```bash
make            # compila y corre el autotest
./pyrocell 10 162.4   # t/d, As ppm
```

El Monte Carlo usa `std::mt19937`, no `rng(7)` de MATLAB: coincide en distribución, no muestra a muestra. Sus parámetros no están conciliados con el registro del modelo Python (ver `docs/plan-maestro/registro-parametros-conciliacion.md`).
