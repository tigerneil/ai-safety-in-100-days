# Phase 1: Foundations, Failure Modes & Threat Models (Days 1–10)

> **Goal:** Replace fuzzy moral intuitions about "making AI nice" with a sharp engineering and mathematical model of what happens when imperfect objectives, situational optimization, and real-world deployment affordances collide at scale.

By the end of Phase 1, you will not merely repeat slogans like *"Goodhart's Law"* or *"instrumental convergence."* You will know how to compute why optimization pressure destroys proxy alignment, distinguish four mathematically distinct Goodhart regimes, separate misuse from structural and misalignment risk in frontier threat models, evaluate where outer/inner alignment breaks down, and run reproducible Python simulations demonstrating collapse and mitigation.

---

## Phase 1 Curriculum Map

| Day | Title | Core Focus | Lab / Artifact |
| :--- | :--- | :--- | :--- |
| [Day 1](./day-001.md) | What Is Safety? — From Toy Constraints to Systems Under Optimization Pressure | Failure under distribution shift & pressure; safety vs. alignment vs. reliability | [Day1.md](../../Day1.md) |
| [Day 2](./day-002.md) | The Geometry of Optimization — Why Scaling Capability Amplifies Minor Specification Errors | Dimensionality, orthogonal projections, KL divergence scaling, tail concentration | Derivation drill |
| [Day 3](./day-003.md) | Goodhart's Law Taxonomized — Regressional, Extremal, Causal, and Adversarial Failure | Manheim–Garrabrant taxonomy, structural mechanisms, distinct failure signatures | [Lab README](../../labs/phase_01_goodhart/README.md) |
| [Day 4](./day-004.md) | Threat Modeling Frontier AI — Misuse, Misalignment, Systemic Risk, and Structural Accidents | Threat surfaces, marginal risk, offense-defense balance, structural cascades | Threat matrix drill |
| [Day 5](./day-005.md) | The Outer vs. Inner Alignment Decomposition — Where It Illuminates and Where It Breaks Down | Loss-specification gap vs. learned search; critique of the clean boundary in LLMs | Taxonomy stress-test |
| [Day 6](./day-006.md) | Instrumental Convergence & Power-Seeking — Formal Theorems vs. Practical LLM Agents | Omohundro–Bostrom drives, Turner Markov-chain theorems, agentic resource hoarding | MDP power drill |
| [Day 7](./day-007.md) | Capability Forecasting, Scaling Laws & Discontinuities — What Actually Predicts Risk? | Compute/loss power laws vs. emergent task thresholds and elicitation cliffs | Scaling risk audit |
| [Day 8](./day-008.md) | Defense-in-Depth for Stochastic Systems — Lessons from Aviation, Nuclear, and InfoSec | Swiss cheese model, common-mode failures, zero-trust stochastic components | Architecture drill |
| [Day 9](./day-009.md) | Separating Capability, Propensity, and Affordance — Precision Vocabulary for Safety Engineers | Causal factor separation for evals, red-teaming, and frontier safety cases | Eval triage drill |
| [Day 10](./day-010.md) | Phase 1 Capstone Lab — Empirical Goodhart & Specification Gaming in Pure Python | Running & hacking `labs/phase_01_goodhart/` across all 4 regimes & mitigations | [`phase_01_goodhart`](../../labs/phase_01_goodhart/README.md) |

---

## Phase 1 Companion Lab

Phase 1 culminates in [`labs/phase_01_goodhart/`](../../labs/phase_01_goodhart/README.md), a pure Python 3.12 standard-library simulator reproducing **all four Goodhart regimes** under increasing Best-of-$K$ optimization budgets ($K \in [1, 256]$, $D_{\mathrm{KL}} \in [0, 5.55]$ nats) and benchmarking two concrete defenses—**KL-trust-region capping** and **ensemble lower-confidence-bound (LCB) penalties**—along with their composition.

```bash
python3 -m labs.phase_01_goodhart
pytest labs/phase_01_goodhart -q
ruff check labs/phase_01_goodhart
```

---

## Phase 1 Mastery Checklist

Before advancing to [Phase 2: Alignment Failure Modes & Model Organisms](../phase-02-alignment-failure-modes/day-011.md), verify that you can:

1. **Quantify proxy collapse**: Explain geometrically why a near-perfect proxy ($\cos \theta = 0.99$) can produce negative true utility once optimization pushes out along the residual $1\%$ orthogonal subspace or into rare exploit tails.
2. **Diagnose Goodhart mechanisms**: Given a real RLHF or coding-agent failure, classify whether it is regressional, extremal, causal, or adversarial—and predict whether KL regularization alone can stop it.
3. **Critique naive threat models**: Separate marginal misuse uplift from base-model availability, distinguish misalignment from structural multi-agent accidents, and separate capability from propensity and affordance.
4. **Ship and extend the lab**: Run `labs/phase_01_goodhart`, interpret the cross-regime collapse scorecard, and implement at least one extension (such as correlated ensemble blindspots or dynamic KL caps).

---

**Navigation:** [← Course Home](../../README.md) | [Full 100-Day Syllabus](../../SYLLABUS.md) | [Glossary](../../guides/GLOSSARY.md) | [Start Day 1 →](./day-001.md)
