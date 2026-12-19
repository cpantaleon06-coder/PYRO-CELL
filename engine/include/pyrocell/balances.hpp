// Element streams and closure errors. Port of pyrocell/src/pyrocell/balances.py (the reference).
#pragma once

#include <array>
#include <cstddef>
#include <vector>

namespace pyrocell {

// Same order as KEYS in balances.py. Values are kg.
enum Key : std::size_t { H2O, C, H, O, N, S, Na, Cl, ASH, As, NKEYS };
using Stream = std::array<double, NKEYS>;

Stream add(const std::vector<Stream>& streams);
Stream scale(const Stream& s, double f);
double mass(const Stream& s);

// Same stream with the H and O of water moved into H and O. The H2O slot is 0.
Stream elements(const Stream& s);

struct Closure {
    double max_rel_total;  // largest element error over total input mass (the test balances.check does)
    double arsenic_rel;    // arsenic error over arsenic input (0 when both sides carry none)
};

Closure closure(const std::vector<Stream>& ins, const std::vector<Stream>& outs);

}  // namespace pyrocell
