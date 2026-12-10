"""Organizer-owned structural gate for the Hermite-SVP (heuristic) challenge.

Reads one declared certificate from stdin and checks only the parts that are
decidable by arithmetic, with no execution and no model: the claim ranges, the
work (cycle) accounting, the space-accounting equation and the size caps from
the published rules. It then reports the three Pareto axes W, S and gamma.

It does NOT run the RV64IM program, does NOT sample bases and does NOT judge the
universal 99%-success guarantee: that is the reviewer's job, which may accept a
heuristic argument. A pass here binds the score axes to a self-consistent
certificate; it does not establish that the program meets the guarantee.
"""
import json
import math
import sys

TWO_48 = 2 ** 48
TWO_32 = 2 ** 32
ONE_MIB = 2 ** 20
TEN_18 = 10 ** 18
REG_BITS = 33 * 64  # 32 integer registers + program counter, 64 bits each
ALLOWED_COSTS = {1, 2, 4}  # halt/ordinary/rand64 = 1, mul = 2, div/rem = 4


def fail(msg, cutoff=0):
    return {
        "passed": False, "cutoff": cutoff,
        "W": 1, "S": 1, "gamma": 1,
        "recomputed_cycles": 0, "space_lhs_bits": 0,
        "message": msg[:160],
    }


inputs = json.load(sys.stdin)
cutoff = inputs["cutoff"]
cycles = inputs["cycles"]
space_bits = inputs["space_bits"]
gnum = inputs["gamma_numerator"]
gden = inputs["gamma_denominator"]
regions = inputs["regions"]
accounting = inputs["cycle_accounting"]

region_vals = [regions[k] for k in ("code", "data", "input", "output", "scratch")]

# --- range checks -----------------------------------------------------------
if not (2 <= cutoff <= 1024):
    print(json.dumps(fail("cutoff n must be an integer in [2, 1024]", cutoff))); sys.exit(0)
if not (1 <= cycles <= TWO_48):
    print(json.dumps(fail("cycle bound W must be in [1, 2^48]", cutoff))); sys.exit(0)
if not (REG_BITS < space_bits <= TWO_32):
    print(json.dumps(fail("space S must exceed 2112 register bits and be at most 2^32", cutoff))); sys.exit(0)
if not (1 <= gnum <= TEN_18 and 1 <= gden <= TEN_18):
    print(json.dumps(fail("gamma numerator and denominator must be integers in [1, 10^18]", cutoff))); sys.exit(0)
if any(v < 0 for v in region_vals):
    print(json.dumps(fail("region byte sizes must be non-negative", cutoff))); sys.exit(0)

# --- work (cycle) accounting must reconstruct the claimed W ------------------
recomputed = 0
for item in accounting:
    count = item["count"]
    cost = item["cost"]
    if count < 0:
        print(json.dumps(fail("cycle-accounting count must be non-negative", cutoff))); sys.exit(0)
    if cost not in ALLOWED_COSTS:
        print(json.dumps(fail("instruction cost must be 1, 2 or 4 under the cost model", cutoff))); sys.exit(0)
    recomputed += count * cost
if recomputed != cycles:
    print(json.dumps(fail(
        "cycle accounting sums to %d, does not match claimed W=%d" % (recomputed, cycles), cutoff)))
    sys.exit(0)

# --- space accounting: 33*64 + 8*(C+D+I+O+R) <= S ---------------------------
space_lhs = REG_BITS + 8 * sum(region_vals)
if space_lhs > space_bits:
    print(json.dumps(fail(
        "space equation 33*64 + 8*(C+D+I+O+R) = %d exceeds S=%d" % (space_lhs, space_bits), cutoff)))
    sys.exit(0)

# --- code + embedded data cap: under 1 MiB ----------------------------------
if regions["code"] + regions["data"] >= ONE_MIB:
    print(json.dumps(fail("code + embedded data must be under 1 MiB", cutoff))); sys.exit(0)

gamma_axis = math.ceil(gnum / gden)  # scorer rounds gamma up to its numeric format

print(json.dumps({
    "passed": True,
    "cutoff": cutoff,
    "W": cycles,
    "S": space_bits,
    "gamma": gamma_axis,
    "recomputed_cycles": recomputed,
    "space_lhs_bits": space_lhs,
    "message": "certificate is self-consistent: ranges, cycle accounting, space equation and size caps hold",
}, ensure_ascii=True))
