#include "pyrocell/balances.hpp"

#include <algorithm>
#include <cmath>
#include <limits>

namespace pyrocell {

namespace {
constexpr double MH = 1.008, MO = 15.999, MW = 18.015;
}

Stream add(const std::vector<Stream>& streams) {
    Stream out{};
    for (const Stream& s : streams)
        for (std::size_t k = 0; k < NKEYS; ++k) out[k] += s[k];
    return out;
}

Stream scale(const Stream& s, double f) {
    Stream out{};
    for (std::size_t k = 0; k < NKEYS; ++k) out[k] = s[k] * f;
    return out;
}

double mass(const Stream& s) {
    double m = 0.0;
    for (double x : s) m += x;
    return m;
}

Stream elements(const Stream& s) {
    Stream e = s;
    e[H] += s[H2O] * 2 * MH / MW;
    e[O] += s[H2O] * MO / MW;
    e[H2O] = 0.0;
    return e;
}

Closure closure(const std::vector<Stream>& ins, const std::vector<Stream>& outs) {
    const Stream in = add(ins);
    const Stream a = elements(in), b = elements(add(outs));
    const double total = std::max(mass(in), 1e-12);
    Closure c{0.0, 0.0};
    for (std::size_t k = 0; k < NKEYS; ++k) {
        const double err = std::abs(a[k] - b[k]) / total;
        // a NaN must never read as "closed"
        if (std::isnan(err)) c.max_rel_total = std::numeric_limits<double>::infinity();
        else c.max_rel_total = std::max(c.max_rel_total, err);
    }
    const double d_as = std::abs(a[As] - b[As]);
    if (a[As] > 0.0) c.arsenic_rel = d_as / a[As];
    else if (d_as != 0.0) c.arsenic_rel = std::numeric_limits<double>::infinity();
    return c;
}

}  // namespace pyrocell
