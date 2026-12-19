#include "pyrocell.hpp"

#include <algorithm>
#include <cmath>
#include <limits>
#include <numeric>
#include <random>
#include <stdexcept>

namespace pyrocell {
namespace {

double clip01(double x) { return std::min(std::max(x, 0.0), 1.0); }

// interp1(..., 'linear', 'extrap')
double interp(const std::array<double, 6>& xs, const std::array<double, 6>& ys, double x) {
    size_t i = 0;
    while (i < xs.size() - 2 && x > xs[i + 1]) ++i;
    return ys[i] + (ys[i + 1] - ys[i]) * (x - xs[i]) / (xs[i + 1] - xs[i]);
}

std::vector<double> nrm(const std::vector<double>& x) {
    auto [mn, mx] = std::minmax_element(x.begin(), x.end());
    std::vector<double> y(x.size(), 0.0);
    if (*mx - *mn < 1e-12) return y;
    for (size_t i = 0; i < x.size(); ++i) y[i] = (x[i] - *mn) / (*mx - *mn);
    return y;
}

double corr(const std::vector<double>& a, const std::vector<double>& b) {
    const double n = a.size();
    const double ma = std::accumulate(a.begin(), a.end(), 0.0) / n, mb = std::accumulate(b.begin(), b.end(), 0.0) / n;
    double sab = 0, saa = 0, sbb = 0;
    for (size_t i = 0; i < a.size(); ++i) sab += (a[i] - ma) * (b[i] - mb), saa += (a[i] - ma) * (a[i] - ma), sbb += (b[i] - mb) * (b[i] - mb);
    return sab / std::sqrt(saa * sbb);
}

void grado(double As, const Params& P, int& g, double& price, double& cred) {
    if (As <= P.lim.As_ag) g = 1, price = P.pr.char1, cred = 1;
    else if (As <= P.lim.As_ind) g = 2, price = P.pr.char2, cred = 0;
    else g = 3, price = 0, cred = 0;
}

struct Metodo { double arena, otros, hum1; };
Metodo metodo_recoleccion(const std::string& m) {
    if (m == "mar") return {0.01, 0.04, 0.891};
    if (m == "barreras") return {0.03, 0.06, 0.870};
    if (m == "manual") return {0.14, 0.12, 0.850};
    if (m == "mecanico") return {0.25, 0.15, 0.800};
    throw std::invalid_argument("metodo desconocido: " + m);  // MATLAB fallaría con variable indefinida
}

}  // namespace

Params parametros() {
    Params P;
    P.C = {{"Mar abierto", "Mar", 0.01, 0.05, 0.002, 28, 6, 250000},
           {"Barreras", "Barreras", 0.02, 0.07, 0.003, 20, 5, 400000},
           {"Manual", "Manual", 0.15, 0.105, 0.005, 14, 0.5, 20000},
           {"Mecanica", "Mecanica", 0.28, 0.10, 0.005, 10, 2.5, 150000}};
    P.W = {{"Sin lavado", "SinLav", 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0},
           {"Dulce 1E", "Dulce1", 5, 0, 0, 0.7, 0.85, 0.15, 0.2, 0.3, 0.03, 2, 3, 1.2, 1},
           {"Contra 3E", "Contra3", 3, 0, 0.5, 0.85, 0.92, 0.25, 0.3, 0.4, 0.04, 4, 5, 1.2, 1.6},
           {"Mar+Dulce", "Mar+Dulce", 1.5, 6, 0, 0.8, 0.8, 0.1, 0.12, 0.3, 0.02, 3, 4, 1, 1.2},
           {"Acido 1E", "Acido1", 6, 0, 0.3, 0.8, 0.93, 0.68, 0.72, 0.3, 0.12, 16, 4, 3.5, 1.8},
           {"Termico", "Termico", 4, 0, 0.3, 0.8, 0.95, 0.35, 0.35, 0.3, 0.08, 5, 45, 1.2, 1.7},
           {"Acido 2E", "Acido2", 8, 0, 0.5, 0.85, 0.96, 0.88, 0.88, 0.35, 0.18, 24, 8, 3.5, 2.4}};
    P.D = {{"Gravedad", "Gravedad", 0.8, 0.995, 0.3, 1, 15000},
           {"Tornillo", "Tornillo", 0.7, 0.985, 6, 3, 70000},
           {"Decanter", "Decanter", 0.62, 0.97, 18, 6, 180000},
           {"Canasta", "Canasta", 0.65, 0.98, 12, 5, 90000},
           {"Prensa+Cent", "Prensa+Cent", 0.58, 0.96, 24, 8, 240000}};
    return P;
}

Pyro pirolisis(double org, double ash_ins, double salt, double sand, double water, double As, double T, const Params& P) {
    const auto& py = P.pyro;
    Pyro Y{};
    const double cd = std::min(std::max(interp(py.T, py.char_daf, T), 0.05), 0.80);
    const double gd = std::min(std::max(interp(py.T, py.gas_daf, T), 0.02), 0.80);
    const double od = std::max(0.0, 1 - cd - gd);
    Y.m_char_org = org * cd; Y.m_gas = org * gd; Y.m_oil = org * od;
    const double ret_salt = 1 - 0.30 * clip01((T - 450) / 350), ret_As = 1 - 0.55 * clip01((T - 350) / 350);
    Y.m_ash_char = ash_ins + sand + salt * ret_salt; Y.m_char = Y.m_char_org + Y.m_ash_char;
    Y.As_ppm = As * ret_As / std::max(Y.m_char, std::numeric_limits<double>::epsilon());
    Y.As_gas_mg = As * (1 - ret_As);
    Y.C_char = Y.m_char_org * interp(py.T, py.C_char, T);
    Y.C_stable = Y.C_char * clip01(interp(py.T, py.PF, T));
    const double Q_org = org * (py.cp * (T - 25) + py.dH) / 1000;
    const double Q_h2o = water * (2257 + 4.18 * 75 + 2.0 * std::max(T - 100, 0.0)) / 1000;
    const double Q_ash = (ash_ins + sand + salt) * 0.9 * (T - 25) / 1000;
    Y.Q_need = (Q_org + Q_h2o + Q_ash) / py.eta_heat;
    Y.E_avail = (Y.m_gas * py.LHV_gas + Y.m_oil * py.LHV_oil) * py.eta_boiler;
    Y.deficit = std::max(0.0, Y.Q_need - Y.E_avail);
    Y.kWh_gen = std::max(0.0, Y.E_avail - Y.Q_need) * py.eta_el / 3.6;
    Y.kWh_use = py.kWh_dry * (org + ash_ins + salt + sand + water) / 1000;
    return Y;
}

Route cadena(int ic, int iw, int id, double T, const Params& P) {
    const double M = 1000;
    const auto& C = P.C.at(ic);
    const auto& F = P.F;
    const auto& W = P.W.at(iw);
    const auto& D = P.D.at(id);
    const auto& pr = P.pr;
    const auto& py = P.pyro;
    const double sand0 = M * C.f_sand, plas0 = M * C.f_plastic, bio0 = M - sand0 - plas0;
    const double dry0 = bio0 * (1 - F.moist), ash0 = dry0 * F.ash_dry, salt0 = ash0 * F.salt_share, ash_ins = ash0 - salt0, org0 = dry0 - ash0;
    const double As0 = dry0 * F.As_ppm;
    const double sand1 = sand0 * (1 - P.pre.e_sand), plas1 = plas0 * (1 - P.pre.e_plastic), rej_pre = (sand0 - sand1) + (plas0 - plas1);
    const double sand2 = sand1 * (1 - W.e_sand), plas2 = plas1 * (1 - W.e_plas), rej_wash = (sand1 - sand2) + (plas1 - plas2);
    const double salt1 = salt0 * (1 - W.e_salt), org1 = org0 * (1 - W.org_loss), As1 = As0 * (1 - W.e_As);
    const double dry1 = org1 + ash_ins + salt1;
    const double mo1 = (W.L == 0 && W.sea_L == 0) ? F.moist : P.moist_wash;
    const double water1 = dry1 * mo1 / (1 - mo1), fresh_m3 = W.L * (1 - W.reuse) * bio0 / 1000, eff_m3 = fresh_m3 + W.sea_L * bio0 / 1000;
    const double mo2 = std::min(D.moist, mo1), org2 = org1 * D.capture;
    const double w2e = (org2 + ash_ins + salt1) * mo2 / (1 - mo2);
    const double salt2 = salt1 * (1 - F.salt_dissolved * (1 - std::min(1.0, w2e / water1)));
    const double dry2 = org2 + ash_ins + salt2, water2 = dry2 * mo2 / (1 - mo2), fr = std::max(0.0, 1 - water2 / water1);
    const double As2 = As1 * (1 - F.As_soluble * fr);
    const double cent_m3 = std::max(0.0, water1 - water2) / 1000;
    const double mt = P.moist_target, water3 = std::min(water2, dry2 * mt / (1 - mt)), evap = water2 - water3;
    const double org_py = org2 + plas2;
    const Pyro Y = pirolisis(org_py, ash_ins, salt2, sand2, water3, As2, T, P);
    const double feed = org_py + ash_ins + salt2 + sand2 + water3;
    int grade; double price, cred;
    grado(Y.As_ppm, P, grade, price, cred);
    const double char_t = Y.m_char / 1000, co2e_kg = Y.C_stable * 44 / 12;
    const double rev_char = char_t * price, rev_cred = cred * P.credit_on * (co2e_kg / 1000) * pr.credit;
    const double net_kWh = Y.kWh_gen - Y.kWh_use;
    const double rev_el = std::max(net_kWh, 0.0) * pr.kWh_sell - std::max(-net_kWh, 0.0) * pr.kWh;
    const double opex = C.cost + P.pre.cost + P.pre.kWh * pr.kWh + P.pre.leachate_treat + W.cost + fresh_m3 * pr.water + eff_m3 * W.eff_cost +
                        W.kWh * pr.kWh + D.cost + D.kWh * pr.kWh + cent_m3 * pr.centrate_treat + P.dry.cost + py.cost_dry * feed / 1000 +
                        Y.deficit * pr.fuel + pr.scrub_gas * (Y.As_gas_mg > 0) + (rej_pre + rej_wash) / 1000 * pr.disp +
                        (grade == 3) * char_t * pr.disp_haz;
    const double rev = rev_char + rev_cred + rev_el;
    return {ic, iw, id, T, opex, rev, rev - opex, rev_char, rev_cred, rev_el, grade, Y.As_ppm, Y.m_char, fresh_m3,
            P.pre.kWh + W.kWh + D.kWh + Y.kWh_use, evap, feed};
}

Plant planta(const Route& R, double cap_td, const Params& P, double tip) {
    const auto& C = P.C.at(R.ic);
    const auto& W = P.W.at(R.iw);
    const auto& D = P.D.at(R.id);
    Plant E{};
    double sum_idx_d = 0;
    for (int m = 0; m < 12; ++m) sum_idx_d += P.idx[m] * P.days[m];
    const double cap_eff = cap_td * P.avail;
    double Q = 0;
    for (int m = 0; m < 12; ++m) Q += std::min(P.supply_annual * P.idx[m] / sum_idx_d, cap_eff) * P.days[m];
    E.Q = Q;
    const double feed_yr = Q * R.feed_kg / 1000, cap_kgh = std::max(10.0, feed_yr * 1000 / P.pyro.hours);
    const double area_dry = (cap_td * R.evap_kg / (P.dry.rate * P.dry.derate)) / P.dry.niveles;
    const double area_tot = 1.25 * area_dry + 380 + 22 * cap_td;
    E.area_tot = area_tot;
    const double sc = std::pow(cap_td / 10, 0.6);
    const double capex = (C.capex10 * sc + (P.capex.pre10 + P.capex.wash10 * W.capex_mult) * sc + D.capex10 * sc +
                          area_dry * P.dry.niveles * P.dry.capex_m2 + P.capex.pyro100 * std::pow(cap_kgh / 100, 0.65) +
                          P.capex.scrubber10 * sc + area_tot * P.capex.civil_m2) * P.capex_mult;
    E.capex = capex;
    const double workers = std::max(4.0, std::round(4 + 0.35 * cap_td));
    const double fixed = workers * P.fix.salary + P.fix.mgmt + 0.055 * capex + area_tot * P.fix.lease + P.fix.qa;
    const double opex_var = Q * R.opex_t, rev_tot = Q * (tip + R.rev_char + R.rev_cred + std::max(0.0, R.rev_el));
    const double wc = 0.12 * (opex_var + fixed);
    E.wc = wc;
    const int life = P.fin.life;
    const double dep = capex / life;
    double npv = -(capex + wc);
    for (int t = 1; t <= life; ++t) {
        const double ebitda = (rev_tot - opex_var) * P.fin.ramp[t - 1] - fixed;
        const double cf = ebitda - std::max(0.0, ebitda - dep) * P.fin.tax + (t == life) * wc;
        npv += cf / std::pow(1 + P.fin.disc, t);
    }
    E.NPV = npv;
    return E;
}

ModelResult pyrocell_modelo(double cap_td, unsigned seed, int N_mc) {
    const Params P = parametros();
    ModelResult RES{};
    std::vector<std::array<int, 3>> idx;
    std::vector<double> KWH, CHR;
    for (int ic = 0; ic < (int)P.C.size(); ++ic)
        for (int iw = 0; iw < (int)P.W.size(); ++iw)
            for (int id = 0; id < (int)P.D.size(); ++id) {
                const Route R = cadena(ic, iw, id, P.T_op, P);
                idx.push_back({ic, iw, id});
                RES.MARG.push_back(R.margin); RES.AS.push_back(R.As_char); RES.WAT.push_back(R.fresh_m3);
                KWH.push_back(R.kWh_tot); CHR.push_back(R.char_kg);
            }
    const auto nM = nrm(RES.MARG), nA = nrm(RES.AS), nW = nrm(RES.WAT), nC = nrm(CHR), nK = nrm(KWH);
    RES.SC.resize(idx.size());
    for (size_t k = 0; k < idx.size(); ++k)
        RES.SC[k] = P.w.margin * nM[k] + P.w.clean * (1 - nA[k]) + P.w.water * (1 - nW[k]) + P.w.yield * nC[k] + P.w.energy * (1 - nK[k]);
    // sort 'descend' estable de MATLAB: el primer máximo gana
    RES.best_idx = int(std::max_element(RES.SC.begin(), RES.SC.end()) - RES.SC.begin());
    RES.best = idx[RES.best_idx];
    RES.R = cadena(RES.best[0], RES.best[1], RES.best[2], 500, P);
    RES.E = planta(RES.R, cap_td, P, P.tip);

    // shortcut: mt19937 != rng(7)/randn de MATLAB; el Monte Carlo coincide solo en distribución, no muestra a muestra.
    std::mt19937 gen(seed);
    std::normal_distribution<double> nd;
    auto draw = [&](double mu, double sd, double lo, double hi) {
        std::vector<double> v(N_mc);
        for (auto& x : v) x = std::max(lo, std::min(hi, mu + sd * nd(gen)));
        return v;
    };
    const auto f_oferta = draw(1.0, 0.18, 0.45, 1.55), f_as_ini = draw(162.4, 38.0, 60, 290), f_p_char = draw(1.0, 0.14, 0.65, 1.40),
               f_p_cred = draw(1.0, 0.25, 0.40, 1.70), f_tipping = draw(22.0, 5.5, 10.0, 40.0), f_capex_m = draw(1.0, 0.10, 0.80, 1.35);
    RES.van_kusd.resize(N_mc); RES.as_char_ppm.resize(N_mc); RES.margen_t.resize(N_mc);
    for (int m = 0; m < N_mc; ++m) {
        Params Pm = P;
        Pm.supply_annual = P.supply_annual * f_oferta[m];
        Pm.F.As_ppm = f_as_ini[m];
        Pm.pr.char1 = P.pr.char1 * f_p_char[m];
        Pm.pr.char2 = P.pr.char2 * f_p_char[m];
        Pm.pr.credit = P.pr.credit * f_p_cred[m];
        Pm.capex_mult = f_capex_m[m];
        const Route Rm = cadena(RES.best[0], RES.best[1], RES.best[2], 500, Pm);
        RES.van_kusd[m] = planta(Rm, cap_td, Pm, f_tipping[m]).NPV / 1000;
        RES.as_char_ppm[m] = Rm.As_char;
        RES.margen_t[m] = Rm.margin;
    }
    const std::vector<std::vector<double>> vars{f_oferta, f_p_char, f_tipping, f_as_ini, f_p_cred, f_capex_m};
    const std::vector<std::string> nombres{"Oferta Anual Sargazo", "Precio Venta Biochar", "Tarifa Municipal (Tipping)",
                                           "Arsenico Inicial (ppm)", "Precio Bonos Carbono", "Desviacion CAPEX"};
    std::vector<double> corrs;
    for (const auto& v : vars) corrs.push_back(corr(v, RES.van_kusd));
    std::vector<int> ord(corrs.size());
    std::iota(ord.begin(), ord.end(), 0);
    std::stable_sort(ord.begin(), ord.end(), [&](int a, int b) { return std::abs(corrs[a]) < std::abs(corrs[b]); });
    for (int i : ord) RES.sens_corrs.push_back(corrs[i]), RES.sens_nombres.push_back(nombres[i]);
    return RES;
}

std::array<Econ, 6> evaluar6ModelosEconomicos(double cap_td, double As_ppm) {
    const double ton_anual = cap_td * 365 * 0.68, sc = std::pow(cap_td / 10.0, 0.6);
    std::array<Econ, 6> M{};
    const double As1 = As_ppm * (1 - 0.32) * 2.3;
    const double ing_char_1 = (As1 <= 100) ? 0.072 * 140 : -8.0;
    M[0] = {"1. Base Industrial (Grado 2)", 10.0 + 3.8 + 8.5 + 9.2 + 3.5 + 14.0, 22.0 + ing_char_1 + 18.0, 460 * sc};
    const double As2 = As_ppm * (1 - 0.88) * 2.3;
    const double precio_c2 = (As2 <= 13) ? 380 : 140, bono_cdr2 = (As2 <= 13) ? 0.145 * 110 : 0;
    M[1] = {"2. Premium Agricola + CDR", 20.0 + 6.0 + 38.0 + 9.2 + 3.5 + 16.0, 25.0 + 0.068 * precio_c2 + bono_cdr2 + 45.0, 690 * sc};
    M[2] = {"3. Gases + Bio-Oil + Agua Cond.", 20.0 + 6.0 + 24.0 + 9.2 + 4.0 + 19.5, 24.0 + 0.070 * 140 + 10.6 + 7.2 + 3.4 + 44.0, 760 * sc};
    M[3] = {"4. Biorrefineria Alginato+Char", 28.0 + 45.0 + 12.0 + 18.0 + 15.0, 20.0 + 22.5 + 0.065 * 380 + 72.0, 980 * sc};
    M[4] = {"5. Bajo CAPEX Descentralizado", 14.0 + 3.0 + 6.0 + 2.5 + 11.0, 22.0 + 0.075 * 115 + 16.5, 240 * sc};
    const double As6 = As_ppm * (1 - 0.85) * 2.3;
    const double precio_c6 = (As6 <= 15) ? 360 : 180;
    M[5] = {"6. ECONOMIA CIRCULAR (Integral)", 16.0 + 6.0 + 20.0 + 9.2 + 3.0 + 17.5, 28.0 + 0.070 * precio_c6 + 16.0 + 17.8 + 8.5 + 24.0, 740 * sc};

    const std::array<double, 10> rampa{0.75, 0.90, 1, 1, 1, 1, 1, 1, 1, 1};
    for (auto& m : M) {
        m.margen_t = m.ing_t - m.opex_t;
        const double capex_usd = m.capex_kusd * 1000;
        const double ebitda = m.margen_t * ton_anual - (45000 + 0.05 * capex_usd);
        const double flujo = ebitda - std::max(0.0, ebitda - capex_usd / 10) * 0.30;
        auto van = [&](double r) {
            double v = -capex_usd;
            for (int t = 1; t <= 10; ++t) v += flujo * rampa[t - 1] / std::pow(1 + r, t);
            return v;
        };
        m.van_kusd = van(0.12) / 1000;
        if (flujo <= 0) {
            m.tir_pct = 0.0; m.payback_yr = 99.0;
        } else {
            m.payback_yr = capex_usd / flujo;
            // misma rejilla que MATLAB: -0.10:0.005:0.80, primer mínimo de |VAN|
            double best_r = -0.10, best_abs = std::abs(van(-0.10));
            for (int i = 1; i <= 180; ++i) {
                const double r = -0.10 + 0.005 * i, a = std::abs(van(r));
                if (a < best_abs) best_abs = a, best_r = r;
            }
            m.tir_pct = std::max(0.0, best_r * 100);
        }
    }
    return M;
}

std::vector<Machine> obtenerMaquinariaYCostos(double cap_td, double* total_usd, double* total_kw) {
    const double f = std::max(0.35, std::pow(cap_td / 5.0, 0.6));
    std::vector<Machine> maq{{"Banda Transportadora y Tolva Recepcion", 3.5 * f, 14500 * f},
                             {"Criba Rotatoria Trommel (Arena/Plastico)", 5.5 * f, 22000 * f},
                             {"Prensa Deshidratadora de Tornillo", 11.0 * f, 38000 * f},
                             {"Tanques Lixiviacion Acida As (2 Etapas)", 6.0 * f, 32000 * f},
                             {"Centrifuga Decantadora Horizontal", 18.5 * f, 68000 * f},
                             {"Secador Solar Tunel Multinivel (3 Pisos)", 4.0 * f, 26000 * f},
                             {"Reactor Pirolisis Rotatorio Continuo (500 C)", 22.0 * f, 145000 * f},
                             {"Condensador Bio-Oil + Scrubber Gases (H2S/As)", 7.5 * f, 34000 * f}};
    double usd = 0, kw = 0;
    for (const auto& m : maq) usd += m.costo_usd, kw += m.kw;
    if (total_usd) *total_usd = usd;
    if (total_kw) *total_kw = kw;
    return maq;
}

Subproductos calcularSubproductosPorEtapa(double cap_td, const std::string& metodo) {
    const Metodo m = metodo_recoleccion(metodo);
    const double arena_t = 1000 * m.arena, pastos_t = 1000 * m.otros, plas_t = 1000 * 0.005;
    const double sarg_hum_t = 1000 - arena_t - pastos_t - plas_t, sarg_sec_t = sarg_hum_t * (1 - m.hum1);
    const double masa_579 = sarg_sec_t / (1 - 0.579), masa_181 = sarg_sec_t / (1 - 0.181);
    Subproductos S{};
    S.arena_pastos_kgd = (arena_t + pastos_t) * cap_td;
    S.plasticos_kgd = plas_t * cap_td;
    S.licor_prensa_Ld = sarg_hum_t * 0.34 * cap_td;
    S.alginato_kgd = sarg_sec_t * 0.11 * cap_td;
    S.agua_cond_solar_Ld = std::max(0.0, masa_579 - masa_181) * cap_td;
    S.biochar_kgd = sarg_sec_t * 0.52 * cap_td;
    S.biooil_kgd = sarg_sec_t * 0.25 * cap_td;
    S.syngas_kgd = sarg_sec_t * 0.23 * cap_td;
    S.agua_cond_pirol_Ld = (masa_181 - sarg_sec_t) * 0.72 * cap_td;
    S.vinagre_madera_Ld = (masa_181 - sarg_sec_t) * 0.28 * cap_td;
    return S;
}

Balance motorSimulacion(double M0, const std::string& metodo, bool aplicar_lavado_solar, double arsenico_ppm) {
    const Metodo m = metodo_recoleccion(metodo);
    Balance B{};
    B.M0_kg = M0;
    B.arena_kg = M0 * m.arena;
    B.plastico_kg = M0 * 0.005;
    B.bio_ajena_kg = M0 * m.otros;
    const double sarg_hum = M0 - (B.arena_kg + B.plastico_kg + B.bio_ajena_kg);
    std::array<double, 5> h;
    if (aplicar_lavado_solar) h = {m.hum1, 0.680, 0.579, 0.380, 0.181}, B.proteina_pct = 5.47, B.fibra_cruda_pct = 20.0, B.cenizas_pct = 24.0;
    else h = {m.hum1, 0.680, 0.579, 0.450, 0.350}, B.proteina_pct = 8.30, B.fibra_cruda_pct = 22.0, B.cenizas_pct = 31.0;
    B.lipidos_pct = 3.2;
    B.sargazo_seco_puro_kg = sarg_hum * (1 - m.hum1);
    for (int i = 0; i < 5; ++i) B.humedades_pct[i] = h[i] * 100, B.masas_etapas_kg[i] = B.sargazo_seco_puro_kg / (1 - h[i]);
    B.feedstock_final_kg = B.masas_etapas_kg[4];
    B.As_biomasa_ppm = arsenico_ppm;
    B.As_biochar_sin_lavar_ppm = arsenico_ppm * 2.3;
    B.As_biochar_acido_ppm = arsenico_ppm * (1 - 0.88) * 2.3;
    return B;
}

}  // namespace pyrocell
