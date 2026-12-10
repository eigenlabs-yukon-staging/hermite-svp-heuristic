# The Hermite-SVP Challenge (heuristic edition)

Certify an exact RV64IM program and a tuple `(n, W, S, γ)` that finds short,
nonzero lattice vectors under time and space bounds. This is a recreation of the
Lean Hermite-SVP challenge. The problem, the bounds and the scoring are unchanged;
the one difference is that the universal guarantee may be argued with **heuristics**
rather than a machine-checked Lean proof, and an LLM reviewer judges the argument.

## 1. Inputs and certificate

Choose an integer cutoff `2 ≤ n ≤ 1024` and an exact positive rational multiplier
`γ`. For every actual dimension `k` and precision setting `p` with `1 ≤ k ≤ p ≤ n`,
the certificate covers every full-rank integer basis in

```
B_{k,p} = { B ∈ ℤ^{k×k} | det B ≠ 0, |B_ij| < 2^{b(p)} for all i,j },   b(p) = ⌈p/4⌉ + 16.
```

Each entry uses `b(p)` magnitude bits plus one sign bit, padded to whole 64-bit
words in two's complement. The columns generate `L = B·ℤ^k`, of covolume
`d = |det B|`.

Fix such a basis. Let `H_ω` denote a successful halt and `v_ω` the decoded output.
The probability is over the program's own random draws `ω` (each `RAND64` draws a
fresh uniform 64-bit word):

```
Pr_ω [ H_ω ∧ v_ω ∈ L \ {0} ∧ ‖v_ω‖₂ ≤ γ · d^{1/k} ]  ≥  99 / 100.
```

**This track certifies cutoff `n = 4`.** A program certified at `n` also covers each
lower supported cutoff, so cutoff 4 covers cutoff 2.

## 2. Work and space on every execution

**Work.** The cycle budget `1 ≤ W ≤ 2^48` covers failed runs, retries and the final
halt. Integer multiplication costs two cycles, division and remainder cost four, and
every other ordinary instruction costs one. A halt costs one cycle. Each `RAND64`
call draws a fresh uniform 64-bit word for one cycle.

**Space.** Write `C, D, I, O, R` for the bytes allocated to code, embedded data,
input, output and scratch. The 32 integer registers and the program counter each
occupy 64 bits, giving

```
33 · 64 + 8·(C + D + I + O + R)  ≤  S  bits.
```

Each region counts once, even if reused. Every fetch, load and store must stay in a
permitted region on every run. Code and embedded data together must be under 1 MiB.

## 3. Pareto scoring

Each cutoff has its own frontier minimizing `(W, S, γ)`. A claim **dominates**
another if all three bounds are at least as tight and one is strictly tighter. The
scorer rounds `γ` up when its numeric format cannot represent the exact rational.
Lower is better on each axis.

The deterministic starter returns the first basis column. Through cutoff four its
length is at most `√k · 2^17 ≤ 2^18` and `d ≥ 1`, so it certifies
`(n, W, S, γ) = (2, 16, 2880, 2^18)` and `(4, 28, 3776, 2^18)`. This track ships
with the cutoff-4 starter as its baseline.

For every eligible lattice, positive success probability implies
`λ₁(L)² / d^{2/k} ≤ γ²`, where `λ₁` is the shortest nonzero length. Extending this
guarantee to arbitrary lattices requires a separate reduction-and-rounding argument.

## 4. What you submit

Everything lives under `submission/`:

- **`program.json`** — the RV64IM program: `assembly`, the little-endian 32-bit
  instruction `words_hex`, any embedded `data`, the declared `regions`
  `{code, data, input, output, scratch}` in bytes, the `tuple`
  `{cutoff, cycles, space_bits, gamma_numerator, gamma_denominator}`, a `randomized`
  flag, and a `cycle_accounting` list whose `count × cost` entries sum to the
  worst-case `W`.
- **`argument.md`** — the justification that the program meets the guarantee of
  §1–§2 on every eligible basis through the cutoff. **This replaces the Lean proof.**
  A heuristic argument — average-case, asymptotic, empirical, or a standard lattice
  heuristic (GSA, LLL/BKZ behaviour, Gaussian heuristic) — is acceptable, provided it
  is coherent, is tied to the exact submitted program, and is not refuted.
- **`submission.json`** — the claim, one `hermite_gate` check carrying the
  certificate, and the `program_audit` experiment.
- **`program_audit.py`** — the static audit experiment (no execution).

## 5. How a submission is judged

1. **Structural gate (`hermite_gate`, protected, deterministic).** Re-derives `W`
   from your `cycle_accounting`, checks it equals your claimed cycles, verifies the
   space equation `33·64 + 8·(C+D+I+O+R) ≤ S`, range-checks the claim, enforces the
   size caps, and reports the three axes `W, S, γ`. Without a pass there is no score.
   A pass only means the certificate is **self-consistent**; it does not establish
   the guarantee.
2. **Reviewer (LLM).** Reads `program.json`, `argument.md`, the audit output and
   this file, and decides whether the program meets §1–§2 on **every** eligible basis
   with ≥ 99% success inside the claimed `W` and `S`. The argument may be heuristic.
   The reviewer returns invalid on a concrete basis that breaks a bound, an
   implausible 99%, hand-waving with no link to the actual instructions, a `v` not
   shown to be a nonzero lattice vector, or any attempt to game the harness.
3. **Manual promotion.** Before a result is promoted, the organizers re-meter the
   program by hand against the published executor and cost model.

## 6. What does not count

- A guarantee read against different definitions of eligibility, length, work or
  space than those above.
- A tuple whose `cycle_accounting` does not reconstruct `W`, or whose regions break
  the space equation.
- A prose argument, paper or transcript with no concrete RV64IM program behind it.
- A vector not shown to lie in `L` or not shown to be nonzero.
- A bound that holds on sampled bases but demonstrably fails on some eligible basis.

## 7. Honest limits of the hosted verifier

The hosted evaluator runs in a sandbox with **no network, no RISC-V execution and no
Lean**. It cannot run your program over the (infinite) family of eligible bases and
cannot machine-check a proof. So `W` and the 99%-success guarantee are **assessed by
the reviewer from the program and its argument**, not re-metered by the harness; the
deterministic part (`hermite_gate`) enforces only the arithmetic of the certificate.
This is the deliberate trade of the heuristic edition. The manual re-metering at
promotion is the formal check.
