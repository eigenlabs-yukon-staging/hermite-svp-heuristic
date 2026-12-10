# Starting submission: deterministic first-column starter, cutoff 4

This submission certifies the tuple **(n, W, S, γ) = (4, 28, 3776, 2¹⁸)** for the
deterministic starter program in `program.json`. It covers cutoff 4 and therefore
also cutoff 2.

Because the challenge now accepts **heuristic** arguments in place of a Lean proof,
this document is the argument the reviewer reads. The starter's guarantee happens
to be fully rigorous (it uses no randomness), which is what a baseline should be;
solvers who tighten W, S or γ may instead rely on average-case or lattice-reduction
heuristics, as the rules allow.

## The program

`program.json` is a 10-instruction RV64IM routine (40 bytes of code, no embedded
data). It reads the basis `B` as `k·k` signed 64-bit words in column-major order
from the input region, with `k` in register `a2`, copies the **first column**
`B[:,0]` (the first `k` words) to the output region, and halts with exit code 0.
It makes no `RAND64` call, so its behaviour is deterministic and its success
probability is exactly 1 ≥ 99% on every input.

## Correctness on every eligible basis through cutoff 4

Fix any eligible basis: a dimension `k` and precision `p` with `1 ≤ k ≤ p ≤ 4`,
and any full-rank integer matrix `B ∈ ℤ^{k×k}` with `det B ≠ 0` and
`|B_ij| < 2^{b(p)}`, where `b(p) = ⌈p/4⌉ + 16`. For `p ∈ {1,2,3,4}`, `⌈p/4⌉ = 1`,
so **every entry satisfies `|B_ij| < 2¹⁷`**.

1. **`v` is a nonzero lattice vector.** The output `v = B·e₁` is the first column of
   `B`, i.e. the integer combination of the columns with coefficient vector `e₁`.
   Hence `v ∈ L = B·ℤ^k`. Since `B` is full-rank, its first column is nonzero, so
   `v ≠ 0`.

2. **Length bound.** Each of the `k` coordinates of `v` has magnitude `< 2¹⁷`, so
   `‖v‖₂ < √k · 2¹⁷ ≤ √4 · 2¹⁷ = 2 · 2¹⁷ = 2¹⁸`. Because `B` is an integer matrix
   with `det B ≠ 0`, `d = |det B| ≥ 1`, hence `d^{1/k} ≥ 1`. Therefore
   `‖v‖₂ < 2¹⁸ ≤ 2¹⁸ · d^{1/k} = γ · d^{1/k}` with `γ = 2¹⁸`. The length bound holds.

## Work: W = 28 modeled cycles

The worst case is `k = 4` (the largest dimension the loop runs for). Under the cost
model (every ordinary instruction, each `HALT` and each `RAND64` cost 1 cycle;
multiplication costs 2; division and remainder cost 4), the per-instruction counts
on that path are listed in `program.json`'s `cycle_accounting` and sum to exactly
**28**. There is no multiplication, division or remainder, and no retry: the single
pass over at most 4 column entries plus setup and the final `ebreak` is the whole
execution. `hermite_gate` re-derives 28 from the accounting.

## Space: S = 3776 bits

The 32 integer registers and the program counter occupy `33 · 64 = 2112` bits. The
allocated regions are code `C = 40`, data `D = 0`, input `I = 128`, output `O = 32`,
scratch `R = 8` bytes, so `8·(C+D+I+O+R) = 8·208 = 1664` bits. Total
`2112 + 1664 = 3776 = S`. Every fetch stays in the 40-byte code region, every load in
the 128-byte input region, and every store in the 32-byte output region.

## Why this is the floor, and where solvers go next

The starter spends work linear in `k` and guarantees only the trivial
`γ = 2¹⁸` length. A stronger submission runs a reduction (size-reduction,
Lagrange/Gauss in low dimension, or an LLL/BKZ-style pass) to return a shorter
vector — tightening γ — or a cleverer layout to cut W or S, and argues the
resulting bound holds on every eligible basis with ≥ 99% success. That argument may
be heuristic; it must be tied to the exact submitted program and survive the
reviewer looking for a basis that breaks it.
