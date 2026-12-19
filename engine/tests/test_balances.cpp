// Plain asserts through a counter, so the test also works in Release builds (NDEBUG).
#include "pyrocell/balances.hpp"

#include <cmath>
#include <cstdio>
#include <limits>

using namespace pyrocell;

static int failures = 0;
static void expect(bool ok, const char* what) {
    if (!ok) { std::printf("FAIL: %s\n", what); ++failures; }
}

int main() {
    Stream feed{};
    feed[H2O] = 800.0; feed[C] = 60.0; feed[O] = 70.0; feed[ASH] = 69.99; feed[As] = 0.01;

    Stream dry = feed, vapour{};
    vapour[H2O] = 700.0; dry[H2O] = 100.0;
    Closure ok = closure({feed}, {dry, vapour});
    expect(ok.max_rel_total < 1e-12, "a dryer split closes");
    expect(ok.arsenic_rel < 1e-12, "arsenic closes in a dryer split");

    Stream no_water = feed;
    no_water[H2O] = 0.0;
    expect(closure({feed}, {no_water}).max_rel_total > 1e-6, "lost water is detected through H and O");

    // Lost arsenic is small against total mass but must show in full against arsenic.
    Stream no_as = feed;
    no_as[As] = 0.0;
    expect(std::abs(closure({feed}, {no_as}).arsenic_rel - 1.0) < 1e-12, "lost arsenic reads as 100 percent");

    Stream made = feed, clean = feed;
    clean[As] = 0.0;
    expect(std::isinf(closure({clean}, {made}).arsenic_rel), "arsenic from nothing is an infinite error");

    Stream bad = feed;
    bad[C] = std::numeric_limits<double>::quiet_NaN();
    expect(std::isinf(closure({feed}, {bad}).max_rel_total), "NaN never counts as closed");

    expect(std::abs(mass(scale(feed, 2.0)) - 2000.0) < 1e-9, "scale and mass");
    if (failures == 0) std::printf("ok\n");
    return failures ? 1 : 0;
}
