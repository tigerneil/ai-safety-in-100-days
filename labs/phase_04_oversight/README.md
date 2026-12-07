# Phase 4 Lab — RLHF Overoptimization & Toy Debate Oversight

> Pure Python 3.12 stdlib simulation arena accompanying **Phase 4: Post-Training, Preference Optimization & Scalable Oversight** ([Phase Overview](../../curriculum/phase-04-post-training-and-scalable-oversight/README.md) | [Day 40 Capstone](../../curriculum/phase-04-post-training-and-scalable-oversight/day-040.md)).

## Architecture & Experimental Design

This lab implements two tightly connected simulations illustrating why naive preference optimization collapses under scale—and how scalable oversight repairs the feedback signal itself:

```text
  [SFT Prior pi_0] ──▶ [Pairwise Comparisons] ──▶ [Bradley-Terry RM] ──▶ [Gibbs Policy across KL]
                             │                                                     │
            ┌────────────────┴────────────────┐                                    ▼
   Direct Weak Judge                 Two-Player Debate                 Unregularized: Goodhart Crash
   (B << 2^D leaves,                 (O(log N) binary search           KL Anchor / EnsLCB: Bounded
    sycophancy lure)                  to single disputed leaf)         Debate-RM: Clean Ascent
```

### Simulation 1 — Bradley-Terry Overoptimization & Sycophancy Collapse (`Gao et al. 2022` / `Sharma et al. 2023`)
- **Feature space (`FEATURE_NAMES`):** Each prompt offers 40 candidate responses across 5 archetypes (`sloppy`, `truthful`, `mild_syc`, `pedantic`, and rare out-of-distribution `syc_hack` completions) characterized by `(truthfulness, helpfulness, sycophancy, verbosity_polish, spurious_jargon, spurious_assertive)`.
- **Biased weak annotators:** Human preference pairs are sampled on-policy from $\pi_0$ using noisy Bradley-Terry probabilities skewed toward sycophancy and polished verbosity.
- **Exact KL-budget solver:** Using closed-form Gibbs policies $\pi_\beta(y \mid x) \propto \pi_0(y \mid x)\exp(r(x, y)/\beta)$ and bisection on $\beta$, the lab sweeps $D_{\text{KL}}(\pi \| \pi_0)$ from `0.0` to `4.11` nats.
- **Three mitigations compared:**
  1. **KL-penalty anchoring (`kl_beta`):** Anchors the policy near the gold peak before tail hacking begins.
  2. **Randomized-prior bootstrap RM ensemble LCB (`mean - gamma * std`):** Exploits epistemic disagreement on low-support OOD hack tails (`Coste et al. 2023` style).
  3. **Debate-calibrated preference labeling:** Replaces sycophancy-prone direct labels with Debate-verified preferences from Simulation 2, removing the proxy inversion at its source.

### Simulation 2 — Toy Two-Player Debate vs. Direct Weak Grading (`Irving et al. 2018`)
- **Claim tree (`ClaimTree`):** Balanced binary verification trees of depth $D \in \{3, 4, 5\}$ ($8, 16, 32$ atomic leaves) where rare flaws (1–2 false leaves) invalidate the root claim while a sycophantic lure encourages trusting the clean surface.
- **Direct Weak Grading:** Weak judge inspects only $B \in \{1, 3\}$ random leaves; missing the rare flaw leaves accuracy near chance ($\approx 43.3\%\text{–}56.7\%$).
- **Two-Player Cross-Examination:** An honest prover and a locally consistent deceptive prover debate through $D = \log_2 N$ rounds of binary-search discrepancy pointing, pinning the dispute to a single leaf where the blind judge spends budget $B$ (recovering $\approx 91.7\%\text{–}100\%$ accuracy even under $5\%$ leaf inspection noise).

## Quickstart Commands

Run the full simulation and ASCII visualizations from the repository root:

```bash
python3 -m labs.phase_04_oversight
```

Optional CLI flags:

```bash
python3 -m labs.phase_04_oversight --seed 7 --episodes 300 --leaf-noise 0.04 --lcb-penalty 2.0
```

Run tests and linter:

```bash
pytest labs/phase_04_oversight -q
ruff check labs/phase_04_oversight
```

## Files

- [`__init__.py`](./__init__.py) — Public API exports for curriculum extensions and testing.
- [`sim.py`](./sim.py) — Bradley-Terry MLE, randomized-prior RM ensemble, exact Gibbs KL solver, binary verification tree generator, and Debate cross-examination engine.
- [`__main__.py`](./__main__.py) — CLI entrypoint rendering ASCII tables and comparative curves.
- [`test_lab.py`](./test_lab.py) — Deterministic unit tests verifying Goodhart collapse, mitigation recovery, Debate invariants, and reproducibility.
