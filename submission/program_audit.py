"""Static audit of the submitted program. Candidate-owned evidence, not a check.

Reads program.json from the snapshot and prints one JSON object describing the
submitted RV64IM program and certificate: instruction-word count and code bytes,
the declared regions, the recomputed space-equation left-hand side, the recomputed
worst-case cycle total from the cycle accounting, and whether these match the
declared tuple. It does NOT run the program, sample bases or run Lean.
"""
import hashlib
import json
from pathlib import Path
import sys

ROOT = Path("/snapshot/files")
REG_BITS = 33 * 64

prog = json.loads((ROOT / "program.json").read_text(encoding="utf-8"))
raw = (ROOT / "program.json").read_bytes()

tuple_ = prog.get("tuple", {})
regions = prog.get("regions", {})
accounting = prog.get("cycle_accounting", [])
words = prog.get("words_hex", [])

region_sum = sum(int(regions.get(k, 0)) for k in ("code", "data", "input", "output", "scratch"))
space_lhs = REG_BITS + 8 * region_sum
recomputed_cycles = sum(int(i.get("count", 0)) * int(i.get("cost", 0)) for i in accounting)
code_bytes_from_words = len(words) * 4

print(json.dumps({
    "program_sha256": hashlib.sha256(raw).hexdigest(),
    "isa": prog.get("isa"),
    "randomized": bool(prog.get("randomized", True)),
    "instruction_words": len(words),
    "code_bytes_from_words": code_bytes_from_words,
    "declared_regions": {k: int(regions.get(k, 0)) for k in ("code", "data", "input", "output", "scratch")},
    "region_bytes_total": region_sum,
    "space_lhs_bits": space_lhs,
    "declared_space_bits": int(tuple_.get("space_bits", 0)),
    "space_equation_holds": space_lhs <= int(tuple_.get("space_bits", 0)),
    "recomputed_worst_case_cycles": recomputed_cycles,
    "declared_cycles": int(tuple_.get("cycles", 0)),
    "cycles_match": recomputed_cycles == int(tuple_.get("cycles", 0)),
    "code_bytes_match_region": code_bytes_from_words == int(regions.get("code", -1)),
    "gamma_numerator": int(tuple_.get("gamma_numerator", 0)),
    "gamma_denominator": int(tuple_.get("gamma_denominator", 1)),
    "cutoff": int(tuple_.get("cutoff", 0)),
    "ran_program": False,
    "ran_lean": False,
}, ensure_ascii=True, sort_keys=True))
