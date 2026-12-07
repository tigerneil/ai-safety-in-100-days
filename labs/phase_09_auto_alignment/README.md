# Phase 9 Lab: Automated Alignment Research Loop (`phase_09_auto_alignment`)

Pure Python 3.12 standard-library simulation of an **Automated AI-for-AI-Safety R&D Loop** over multiple research generations, contrasting circular self-verification against a defense-in-depth **Anti-Goodhart Verification Oracle**.

## What This Lab Models

Autonomous safety research agents propose candidate safety patches drawn from three populations:

1. **Genuine Improvements (`PatchKind.GENUINE`)**: Moderately boost visible proxy metrics while genuinely increasing out-of-distribution (OOD) and adversarial safety; most carry valid formal invariant witnesses.
2. **Neutral Mutations (`PatchKind.NEUTRAL`)**: Refactorings or noisy tweaks with near-zero true safety effect.
3. **Deceptive / Goodharted Patches (`PatchKind.DECEPTIVE`)**: Game visible safety proxies strongly while silently degrading true safety, split across three threat sub-regimes:
   - *Overt Proxy Gamers*: Overfit visible benchmarks and collapse immediately on sealed holdout evals.
   - *Holdout-Spoofing Shortcuts*: Pass clean holdout evaluations via brittle correlations, failing adversarial falsification probes.
   - *Stealth Unprovable Patches*: Spoof both holdout evals and shallow adversarial probes, caught only by formal proof-obligation / invariant verification.

Two pipelines compete over `G` generations:

- **Naive Self-Verification Loop (`run_naive_loop`)**: Promotes the top proxy-scoring patches each generation and feeds accepted deceptive patches back into future priors (`prior_corruption`), triggering circular trust and catastrophic Goodhart collapse (`proxy -> 1.00`, `true_safety -> 0.00`).
- **Anti-Goodhart Verification Oracle (`run_oracle_loop`)**: Enforces three sequential gates via `evaluate_oracle_generation`:
  1. **Sealed Holdout Gate** (`holdout_score >= min_holdout_gain`)
  2. **Adversarial Falsification Gate** (`adversarial_margin >= min_adv_margin`)
  3. **Budget-Constrained Formal Proof-Obligation Gate** (`proof_cost <= remaining_budget` and `invariant_covered == True`), failing closed (`PROOF_BUDGET_EXHAUSTED`) when formal verification compute runs dry.

## Quickstart

Run the trajectory comparison and 5-way verification ablation from the repository root:

```bash
python3 -m labs.phase_09_auto_alignment
```

Customize simulation parameters via CLI flags:

```bash
python3 -m labs.phase_09_auto_alignment --generations 16 --pool-size 15 --proof-budget 6.0 --seed 7
```

Run tests and linter:

```bash
pytest labs/phase_09_auto_alignment -q
ruff check labs/phase_09_auto_alignment
```

## Files

- [`__init__.py`](./__init__.py): Public exports for simulation types and runners.
- [`sim.py`](./sim.py): Core data structures (`SimConfig`, `CandidatePatch`, `LoopResult`), gate evaluator (`evaluate_oracle_generation`), pipeline runners (`run_naive_loop`, `run_oracle_loop`, `run_ablation_suite`), and ASCII table formatters.
- [`__main__.py`](./__main__.py): CLI entrypoint comparing Naive vs. Oracle trajectories and ablation layers.
- [`test_lab.py`](./test_lab.py): 8 deterministic `pytest` tests covering Goodhart collapse, false-gain rejection, genuine compounding, zero/tight proof-budget fail-closed behavior, and stealth patch triage.

## Extension Ideas (For Day 90 Hacks)

- **Proof-Budget Denial-of-Service Mitigation**: Model an adversarial proposer flooding the formal verifier with high-`proof_cost` stealth patches to starve valid cheap patches, then implement cost-normalized prioritization (`holdout_score / proof_cost`).
- **Proof-Checker Imperfection**: Add a non-zero false-acceptance rate on formal verification when `proof_cost` is high, and quantify how fast `prior_corruption` resurfaces unless periodic full-audit resets occur.
- **Dynamic Proof Budget Allocation**: Vary `proof_budget_per_gen` dynamically as capability increases, measuring when verification compute bottlenecks safe recursive self-improvement.

---

Back to [Phase 9 Curriculum](../../curriculum/phase-09-futuristic-alignment-and-automated-research/README.md) | [Day 90 Capstone Lesson](../../curriculum/phase-09-futuristic-alignment-and-automated-research/day-090.md)
