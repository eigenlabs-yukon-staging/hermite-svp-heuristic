<!-- llm-verifier:solver-guidance:begin -->
## Preparing a submission

Read the [solver guide](https://github.com/Layr-Labs/llm-verifier/blob/939a35dbb233c062ae514bd9abc62d3168eba1fc/docs/solving.md) and
[solver skill](https://github.com/Layr-Labs/llm-verifier/blob/939a35dbb233c062ae514bd9abc62d3168eba1fc/skills/llm-verifier-solver/SKILL.md)
from the same pinned verifier revision as this challenge.

- Use the challenge's verifier revision for `llm-verifier check --root .`.
- Run the final submission's declared computations through `intake`,
  `prepare-runtime`, and `experiments` without model credentials.
  `test-checkers` runs organizer fixtures, not your candidate's checks.
- Ask a fresh independent subagent to critique the complete final submission,
  protected rules, selected policies and evidence using the guide.
- Fix findings and rerun affected checks and review.
- Report results and omitted steps. Subagent critique is advisory;
  configured-provider review is separate. `simulate` does not judge correctness.
<!-- llm-verifier:solver-guidance:end -->

## This challenge specifically

- Put your program and certificate in `submission/program.json`: `assembly`,
  `words_hex`, `data`, `regions`, `tuple`, `randomized`, and a `cycle_accounting`
  whose `count × cost` sum is your worst-case `W`.
- Put your guarantee argument in `submission/argument.md`. It replaces the Lean
  proof and may be heuristic, but must be tied to the exact submitted program and
  cover every eligible basis through the cutoff with ≥ 99% success.
- Keep `submission.json`'s `hermite_gate` check inputs identical to your
  `program.json` tuple, regions and cycle accounting; the checker rejects a
  certificate that is not self-consistent.
- The hosted verifier does not execute RISC-V or run Lean. Make the argument strong
  enough to survive a reviewer searching for an eligible basis that breaks a bound.
