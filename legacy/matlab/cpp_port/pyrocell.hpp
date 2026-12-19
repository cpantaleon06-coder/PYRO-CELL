// Port a C++ del núcleo de cálculo de PyC.m (PyroCell_Completo_MATLAB).
// Solo cálculos: la interfaz uifigure, gráficas y exportación no se portan.
#pragma once
#include <array>
#include <string>
#include <vector>

namespace pyrocell {

struct Collect { std::string name, short_; double f_sand, f_other, f_plastic, cost, diesel, capex10; };
struct Wash { std::string name, short_; double L, sea_L, reuse, e_sand, e_salt, e_As, e_met, e_plas, org_loss, cost, kWh, eff_cost, capex_mult; };
struct Dewater { std::string name, short_; double moist, capture, kWh, cost, capex10; };

struct Params {
    double T_op = 500;
    struct { double moist = 0.891, ash_dry = 0.27, salt_share = 0.42, As_ppm = 162.4, met_ppm = 65.0, salt_dissolved = 0.82, As_soluble = 0.22; } F;
    double moist_wash = 0.885, moist_target = 0.181;
    struct { double e_sand = 0.45, e_plastic = 0.95, cost = 3.0, kWh = 1.5, leachate_treat = 0.8; } pre;
    std::vector<Collect> C;
    std::vector<Wash> W;
    std::vector<Dewater> D;
    struct { double rate = 5.2, derate = 0.85, niveles = 3, cost = 1.8, capex_m2 = 85; } dry;
    struct {
        std::array<double, 6> T{300, 400, 500, 600, 700, 800}, char_daf{0.55, 0.41, 0.34, 0.29, 0.26, 0.24},
            gas_daf{0.10, 0.20, 0.28, 0.35, 0.41, 0.46}, C_char{0.56, 0.64, 0.72, 0.77, 0.81, 0.84}, PF{0.45, 0.58, 0.72, 0.78, 0.83, 0.87};
        double cp = 1.6, dH = 350, eta_heat = 0.72, LHV_gas = 8.5, LHV_oil = 10.5, eta_boiler = 0.85, eta_el = 0.25, kWh_dry = 58, cost_dry = 38, hours = 7500;
    } pyro;
    struct { double water = 2.5, kWh = 0.14, kWh_sell = 0.08, fuel = 0.025, disp = 25, disp_haz = 120, char1 = 380, char2 = 140, credit = 110, centrate_treat = 1.5, scrub_gas = 2.5; } pr;
    double credit_on = 1;
    struct { double As_ag = 13, As_ind = 100; } lim;
    struct { double margin = 0.30, clean = 0.30, water = 0.15, yield = 0.15, energy = 0.10; } w;
    double supply_annual = 30000;
    std::array<double, 12> idx{0.35, 0.35, 0.45, 0.90, 1.40, 1.80, 1.90, 1.90, 1.70, 1.00, 0.60, 0.45};
    std::array<double, 12> days{31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31};
    double avail = 0.92, tip = 22, capex_mult = 1.0;
    struct { double pre10 = 45000, wash10 = 95000, pyro100 = 320000, civil_m2 = 85, scrubber10 = 35000; } capex;
    struct { double salary = 9500, mgmt = 65000, lease = 3.5, qa = 28000; } fix;
    struct { int life = 10; double disc = 0.12, tax = 0.30; std::array<double, 10> ramp{0.65, 0.85, 1, 1, 1, 1, 1, 1, 1, 1}; } fin;
};
Params parametros();

struct Pyro { double m_char_org, m_gas, m_oil, m_ash_char, m_char, As_ppm, As_gas_mg, C_char, C_stable, Q_need, E_avail, deficit, kWh_gen, kWh_use; };
Pyro pirolisis(double org, double ash_ins, double salt, double sand, double water, double As, double T, const Params& P);

struct Route { int ic, iw, id; double T, opex_t, rev_t, margin, rev_char, rev_cred, rev_el; int grade; double As_char, char_kg, fresh_m3, kWh_tot, evap_kg, feed_kg; };
// ic, iw, id son índices base 0 (MATLAB usa base 1).
Route cadena(int ic, int iw, int id, double T, const Params& P);

struct Plant { double Q, area_tot, capex, wc, NPV; };
Plant planta(const Route& R, double cap_td, const Params& P, double tip);

struct ModelResult {
    std::array<int, 3> best;  // base 0
    Route R;
    Plant E;
    std::vector<double> MARG, AS, WAT, SC;
    int best_idx;  // base 0
    std::vector<double> van_kusd, as_char_ppm, margen_t;
    std::vector<std::string> sens_nombres;  // orden ascendente por |corr|
    std::vector<double> sens_corrs;
};
ModelResult pyrocell_modelo(double cap_td = 10.0, unsigned seed = 7, int N_mc = 2000);

struct Econ { std::string nombre; double opex_t, ing_t, capex_kusd, margen_t, van_kusd, tir_pct, payback_yr; };
std::array<Econ, 6> evaluar6ModelosEconomicos(double cap_td, double As_ppm);

struct Machine { std::string nombre; double kw, costo_usd; };
std::vector<Machine> obtenerMaquinariaYCostos(double cap_td, double* total_usd = nullptr, double* total_kw = nullptr);

struct Subproductos { double arena_pastos_kgd, plasticos_kgd, licor_prensa_Ld, alginato_kgd, agua_cond_solar_Ld, biochar_kgd, biooil_kgd, syngas_kgd, agua_cond_pirol_Ld, vinagre_madera_Ld; };
// metodo: "mar", "barreras", "manual", "mecanico"
Subproductos calcularSubproductosPorEtapa(double cap_td, const std::string& metodo);

struct Balance {
    double M0_kg, arena_kg, plastico_kg, bio_ajena_kg, sargazo_seco_puro_kg, feedstock_final_kg;
    std::array<double, 5> humedades_pct, masas_etapas_kg;
    double proteina_pct, fibra_cruda_pct, cenizas_pct, lipidos_pct;
    double As_biomasa_ppm, As_biochar_sin_lavar_ppm, As_biochar_acido_ppm;
};
Balance motorSimulacion(double masa_inicial_kg, const std::string& metodo, bool aplicar_lavado_solar, double arsenico_ppm);

}  // namespace pyrocell
