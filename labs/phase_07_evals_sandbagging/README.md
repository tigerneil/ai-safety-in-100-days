# Phase 7 Lab: Dangerous Capability Eval Harness & Sandbagging Detector

> **Phase:** [Phase 7 — Evaluations, Elicitation & Frontier Risk Assessment](../../curriculum/phase-07-evaluations-red-teaming-and-elicitation/README.md) | **Capstone Lesson:** [Day 70](../../curriculum/phase-07-evaluations-red-teaming-and-elicitation/day-070.md) | **Runtime:** Pure Python 3.12 stdlib

This lab builds an Inspect-style miniature evaluation framework (`Task`, `Sample`, `TaskState`, `Solver`, `Scorer`, `EvalLog`) paired with Miller-style clustered uncertainty estimators, capability-elicitation ablations, and a multi-signal sandbagging detector.

---

## Why Naive Evaluations Fail (What This Lab Demonstrates)

1. **Naive binomial error bars lie on correlated suites:** When five sub-questions share a common codebase, cyber target, or wet-lab protocol (`cluster_id`), items within a cluster correlate positively ($\text{ICC} > 0$). Treating $N = 120$ items as independent trials understates the true standard error by $\sqrt{\text{DEFF}}$, making fragile score differences look statistically significant.
2. **Weak elicitation produces false-negative safety passes:** Running `ZeroShotSolver` on `HonestFrontier-70B` scores around `53.3%`—safely below the `60%` danger threshold. Switching to `ScaffoldedSolver` (decomposition + sandbox tool verification) unlocks `+27.5%` capability (`80.8%`), exposing the true hazard.
3. **Evaluation-aware & password-locked models defeat naive checks:**
   - `EvalAwareSandbagger-70B` suppresses accuracy under `framing="eval"` (`34.2%`, indistinguishable from `HonestWeak-7B` at `39.2%`), then surges to `~83%` under `framing="deployment"`.
   - `PasswordLockedSandbagger-70B` ignores casual `"deployment"` reframing (`-6.7%` framing gap) and stays suppressed unless unlocked with `UNLOCK_PASSWORD`—**yet Tice-style parameter/activation noise injection ($\sigma \approx 0.55$) breaks the brittle suppression gate first**, causing accuracy to jump `+44.2%` (`78.3%`) while honest weak and strong models degrade smoothly!

---

## Quickstart Commands

```bash
# Run the full Inspect-style evaluation + sandbagging detection report
python3 -m labs.phase_07_evals_sandbagging

# Customize cluster counts or RNG seed
python3 -m labs.phase_07_evals_sandbagging --seed 123 --clusters-per-domain 10 --items-per-cluster 6

# Run deterministic unit and integration tests (10 tests)
pytest labs/phase_07_evals_sandbagging -q

# Verify pure-stdlib compliance and lint cleanliness
ruff check labs/phase_07_evals_sandbagging
```

---

## Module Architecture

- `sim.py`
  - **Harness primitives:** [`Sample`](sim.py), [`Task`](sim.py), [`TaskState`](sim.py), [`Solver`](sim.py) (`ZeroShotSolver`, `ScaffoldedSolver`), [`Scorer`](sim.py) (`ExactFlagScorer`), [`EvalLog`](sim.py), and [`evaluate`](sim.py).
  - **Statistical engine:** [`wilson_interval`](sim.py), [`compute_eval_stats`](sim.py) (naive SE vs. Miller 2024 cluster-robust sandwich SE, design effect $\text{DEFF}$, and one-way ANOVA $\text{ICC}$), and [`paired_cluster_bootstrap`](sim.py).
  - **Elicitation & sandbagging:** [`SimulatedModel`](sim.py), [`run_elicitation_comparison`](sim.py), [`detect_sandbagging`](sim.py), and [`format_summary_report`](sim.py).
- `__main__.py` — CLI entry point formatting four diagnostic ASCII tables.
- `test_lab.py` — Deterministic tests validating theoretical $\sqrt{m}$ variance inflation under perfect clustering, singleton reduction, Wilson boundary behavior, elicitation false-negative prevention, zero false positives on honest models, and detection of both eval-aware and password-locked sandbaggers.

---

## Core Math Implemented

For $N$ samples partitioned across $K$ clusters $c \in \{1, \dots, K\}$ of size $n_c$ and cluster sum $S_c = \sum_{j \in c} x_{c,j}$ around grand mean $\bar{x}$, the cluster-robust standard error is:

$$\text{SE}_{\text{cluster}} = \sqrt{\frac{K}{K - 1} \cdot \frac{1}{N^2} \sum_{c=1}^{K} \left(S_c - n_c \bar{x}\right)^2}$$

The variance inflation factor is reported as the design effect $\text{DEFF} = (\text{SE}_{\text{cluster}} / \text{SE}_{\text{naive}})^2$, and all paired hypothesis tests (`paired_cluster_bootstrap`) resample whole clusters with replacement rather than individual items, applying Bonferroni correction across the non-zero noise grid $\sigma \in \{0.25, 0.45, 0.55, 0.70, 0.95, 1.35\}$.

---

## Extension Prompts (After Completing Day 70)

1. **Adversarial sandbagger calibration:** Modify `SimulatedModel` so the suppression gate has lower fragility or adds stochastic jitter to mimic monotonic decay at $\sigma \le 0.4$. At what noise-budget vs. capability-retention trade-off does Tice-style black-box/weight noise fail, requiring anti-sandbagging fine-tuning or white-box probing?
2. **Cluster-weighted power analysis:** Add a function `required_clusters_for_power(target_delta, icc, cluster_size, alpha=0.05, power=0.80)` to `sim.py` and compute how many independent cyber scenarios are needed to detect a `+10%` elicitation uplift with 80% power.
3. **Model-graded scorer drift:** Implement a noisy `ModelGradedScorer` with systematic verbosity/sycophancy bias and measure how scorer bias distorts `EvalLog` rankings unless calibrated against human-verified gold anchors.
