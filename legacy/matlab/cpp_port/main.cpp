// CLI: pyrocell [cap_td=10] [As_ppm=162.4]  — imprime el resumen del modelo integral.
#include <algorithm>
#include <cstdio>
#include <cstdlib>

#include "pyrocell.hpp"

using namespace pyrocell;

int main(int argc, char** argv) {
    const double cap_td = argc > 1 ? std::atof(argv[1]) : 10.0;
    const double As_ppm = argc > 2 ? std::atof(argv[2]) : 162.4;
    if (!(cap_td > 0) || !(As_ppm >= 0)) { std::fprintf(stderr, "uso: pyrocell [cap_td>0] [As_ppm>=0]\n"); return 2; }

    const Params P = parametros();
    const ModelResult RES = pyrocell_modelo(cap_td);
    const auto& R = RES.R;
    std::printf("== Mejor ruta de 140 (cap %.2f t/d) ==\n", cap_td);
    std::printf("Recoleccion %s | Lavado %s | Deshidratado %s | score %.4f\n", P.C[R.ic].name.c_str(), P.W[R.iw].name.c_str(),
                P.D[R.id].name.c_str(), RES.SC[RES.best_idx]);
    std::printf("Margen %.2f $/t | As char %.2f ppm (grado %d) | char %.1f kg/t | agua %.3f m3/t | %.2f kWh/t\n", R.margin, R.As_char,
                R.grade, R.char_kg, R.fresh_m3, R.kWh_tot);
    std::printf("Planta: Q %.1f t/a | CAPEX $%.0f | area %.0f m2 | VAN $%.1f k\n", RES.E.Q, RES.E.capex, RES.E.area_tot, RES.E.NPV / 1000);

    auto v = RES.van_kusd;
    std::sort(v.begin(), v.end());
    const double pos = std::count_if(v.begin(), v.end(), [](double x) { return x > 0; }) * 100.0 / v.size();
    std::printf("\n== Monte Carlo (%zu) ==\nP(VAN>0) %.1f%% | P10 %.0f | P50 %.0f | P90 %.0f kUSD\n", v.size(), pos, v[v.size() / 10],
                v[v.size() / 2], v[v.size() * 9 / 10]);
    for (size_t i = 0; i < RES.sens_nombres.size(); ++i) std::printf("  %-28s r=%+.3f\n", RES.sens_nombres[i].c_str(), RES.sens_corrs[i]);

    std::printf("\n== 6 modelos economicos (As %.1f ppm) ==\n", As_ppm);
    for (const auto& m : evaluar6ModelosEconomicos(cap_td, As_ppm))
        std::printf("%-34s margen %7.2f $/t | CAPEX %6.1f k | VAN %+8.1f k | TIR %5.1f%% | payback %5.1f a\n", m.nombre.c_str(), m.margen_t,
                    m.capex_kusd, m.van_kusd, m.tir_pct, m.payback_yr);

    double usd, kw;
    obtenerMaquinariaYCostos(cap_td, &usd, &kw);
    std::printf("\nMaquinaria: $%.0f | %.1f kW\n", usd, kw);
    const auto S = calcularSubproductosPorEtapa(cap_td, "barreras");
    std::printf("Subproductos (barreras): biochar %.0f kg/d | bio-oil %.0f kg/d | alginato %.0f kg/d | agua solar %.0f L/d\n", S.biochar_kgd,
                S.biooil_kgd, S.alginato_kgd, S.agua_cond_solar_Ld);
}
