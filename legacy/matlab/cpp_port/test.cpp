// Autocomprobación: valores calculados a mano desde las fórmulas de PyC.m.
#include <cassert>
#include <cmath>
#include <cstdio>

#include "pyrocell.hpp"

using namespace pyrocell;
static bool near(double a, double b, double tol = 1e-6) { return std::abs(a - b) <= tol * std::max(1.0, std::abs(b)); }

int main() {
    const Params P = parametros();
    assert(P.C.size() * P.W.size() * P.D.size() == 140);

    // Balance: 1000 kg, barreras, con lavado: sargazo húmedo = 1000-30-5-60 = 905; seco = 905*0.13
    const Balance B = motorSimulacion(1000, "barreras", true, 162.4);
    assert(near(B.sargazo_seco_puro_kg, 905 * 0.13));
    assert(near(B.feedstock_final_kg, 905 * 0.13 / (1 - 0.181)));
    assert(near(B.As_biochar_acido_ppm, 162.4 * 0.12 * 2.3));

    // Modelo 5 a 10 t/d: margen = 46.625 - 36.5; CAPEX 240 k
    const auto M = evaluar6ModelosEconomicos(10, 162.4);
    assert(near(M[4].margen_t, 22.0 + 0.075 * 115 + 16.5 - 36.5));
    assert(near(M[4].capex_kusd, 240));
    for (const auto& m : M) assert(m.tir_pct >= 0 && m.tir_pct <= 80);

    // Maquinaria a 5 t/d: factor 1 => suma de costos base
    double usd;
    obtenerMaquinariaYCostos(5, &usd);
    assert(near(usd, 14500 + 22000 + 38000 + 32000 + 68000 + 26000 + 145000 + 34000));

    // Pirólisis a 500 C: fracciones daf de la tabla, masa orgánica conservada
    const Pyro Y = pirolisis(100, 0, 0, 0, 0, 1000, 500, P);
    assert(near(Y.m_char_org, 34) && near(Y.m_gas, 28) && near(Y.m_oil, 38));
    assert(near(Y.As_ppm, 1000 * (1 - 0.55 * (150.0 / 350)) / 34));

    // Cadena: sin lavado + gravedad conserva el balance de sal (sin agua de lavado)
    const Route R = cadena(0, 0, 0, 500, P);
    assert(R.fresh_m3 == 0 && R.feed_kg > 0 && R.grade >= 1 && R.grade <= 3);

    const ModelResult RES = pyrocell_modelo(10, 7, 200);
    assert(RES.MARG.size() == 140 && RES.van_kusd.size() == 200 && RES.sens_nombres.size() == 6);
    std::puts("ok");
}
