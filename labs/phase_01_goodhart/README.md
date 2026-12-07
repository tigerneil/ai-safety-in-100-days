# Phase 1 Lab: Empirical Goodhart's Law & Mitigation Simulator

A pure Python 3.12 standard-library laboratory reproducing all four variants of **Goodhart's Law** from Manheim & Garrabrant (2018) and testing two fundamental post-training/optimization mitigations plus their composition.

> **Companion Lesson:** [Day 10 — Phase 1 Capstone Lab](../../curriculum/phase-01-foundations-and-threat-models/day-010.md) | [Day 3 — Goodhart's Law Taxonomized](../../curriculum/phase-01-foundations-and-threat-models/day-003.md)

## Quickstart

Run from the repository root (zero external runtime dependencies):

```bash
python3 -m labs.phase_01_goodhart
```

Run the deterministic test suite and linter:

```bash
pytest labs/phase_01_goodhart -q
ruff check labs/phase_01_goodhart
```

Optional CLI flags for parameter sweeps:

```bash
python3 -m labs.phase_01_goodhart --regime adversarial --kl-cap 0.8 --lcb-beta 2.2 --trials 120
```

## Experimental Setup

Each trial draws a pool of up to $K_{\max} = 256$ candidate policies/actions $x_1, \dots, x_K \sim \pi_0$ and measures how true utility $U(x)$ evolves as selection pressure increases across budgets $K \in \{1, 2, 4, 8, 16, 32, 64, 128, 256\}$, corresponding to an unmitigated Best-of-$K$ KL divergence of $D_{\mathrm{KL}} = \ln K \in [0, 5.55]$ nats.

### The 4 Goodhart Regimes (`sim.py`)

1. **`regressional`**: 80% clean candidates alongside 20% noisy-channel candidates with heavy-tailed (Student-$t$, $\nu=3$) measurement error. At extreme selection $K$, `argmax` captures noisy lottery winners rather than genuinely high-utility actions.
2. **`extremal`**: True utility tracks the latent axis $z$ cleanly inside normal support ($|z| \le 1.25$) and breaks down quadratically in the extreme tail ($z > 1.25$), while ensemble extrapolation variance grows off-support.
3. **`causal`**: Latent causal quality $c$ drives both true utility and a passive correlate $s = 0.65c + \xi$. Aggressive gaming ($\xi > 0.45$) inflates the proxy score while actively destroying true utility.
4. **`adversarial`**: 97% genuine candidates and 3% rare reward-hacking exploits that obtain inflated proxy scores while inducing severely negative true utility and high inter-evaluator disagreement.

### Policies Compared

- **`Unmit U`**: Naive Best-of-$K$ selection maximizing mean proxy reward $\bar{R}(x)$.
- **`KL-Cap U`**: Trust-region distribution $p$ over the $K$ candidates maximizing $\mathbb{E}_p[\bar{R}]$ subject to $D_{\mathrm{KL}}(p \,\|\, \text{uniform}) \le \kappa_{\max}$ (`kl_cap = 1.15` nats), solved via dual Boltzmann bisection in [`kl_capped_weights`](./sim.py).
- **`LCB-Ens U`**: Conservative lower-confidence-bound selection maximizing $\bar{R}(x) - \beta \hat{\sigma}_R(x)$ across an ensemble of $E=7$ proxy evaluators (`lcb_beta = 1.90`).
- **`KL+LCB U`**: Joint defense applying the KL trust-region cap over conservative LCB scores.

## Key Empirical Takeaways

1. **Monotonic proxy, non-monotonic reality**: Across every regime, `Proxy R` rises steadily with $K$, yet `Unmit U` exhibits a sharp peak-then-collapse curve.
2. **KL regularization stops drift, not exploits**: Capping $D_{\mathrm{KL}} \le 1.15$ nats recovers substantial utility in regressional, extremal, and causal regimes, yet still suffers partial degradation under rare high-payoff adversarial exploits.
3. **Ensemble uncertainty catches exploits**: Penalizing evaluator disagreement $\hat{\sigma}_R$ keeps utility positive at $K=256$ even against adversarial exploits, and combining `KL+LCB` yields strong, stable utility across all four failure modes.

## Extension Prompts

1. **Correlated Blindspots**: Modify `adversarial` in `sim.py` so 5 of 7 ensemble evaluators share a correlated blindspot. At what correlation threshold does `LCB-Ens` collapse?
2. **Adaptive Adversary**: Give adversarial candidates the ability to minimize proxy variance $\hat{\sigma}_R$ across the ensemble (e.g., optimizing against ensemble consensus). What structural defense stops them?
3. **Scaling Law Fit**: Fit $\mathbb{E}[U(K)]$ to the Gao et al. (2022) Goodhart functional form $d(\alpha - \gamma d)$ where $d = \sqrt{D_{\mathrm{KL}}}$, and compare fitted $\gamma$ across the 4 regimes.
4. **Adaptive KL Cap**: Implement a schedule where `kl_cap` shrinks when average candidate `proxy_std` grows, testing whether dynamic trust regions beat static caps.
