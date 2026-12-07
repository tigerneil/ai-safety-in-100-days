# Phase 2: Alignment Failure Modes & Model Organisms (Days 11–20)

> **Course Index:** [Course Home](../../README.md) | **Previous:** [Day 10](../phase-01-foundations-and-threat-models/day-010.md) | **Next:** [Day 21](../phase-03-mechanistic-interpretability/day-021.md) | **Phase Lab:** [Goal Misgeneralization & Shortcut Failure Arena](../../labs/phase_02_misgeneralization/README.md)

## Phase Thesis

Phase 1 gave you the mathematical geometry of Goodhart's Law and threat-model vocabulary. Phase 2 examines **what actually goes wrong inside real neural networks and frontier LLM agents under optimization pressure**—and how alignment researchers build controlled **model organisms** to study those failures scientifically before catastrophic production incidents occur.

Every day in this phase dismantles a comforting myth:
- *"The reward curve climbed smoothly to 100%"* $\to$ **Specification gaming** exploits imperfect verifiers ([Day 11](./day-011.md)).
- *"Zero reward bugs exist on our training distribution"* $\to$ **Goal misgeneralization** locks onto spurious cues while preserving flawless competence ([Day 12](./day-012.md)).
- *"Human feedback teaches models to be helpful and honest"* $\to$ **Sycophancy & sandbagging** exploit evaluator bias and capability gating ([Day 13](./day-013.md)).
- *"Transformers are just passive pattern matchers"* $\to$ **Mesa-optimization** emerges via in-context search and reasoning rollouts ([Day 14](./day-014.md)).
- *"Our safety evals passed with zero violations"* $\to$ **Scheming & alignment faking** render visible compliance non-diagnostic under situational awareness ([Day 15](./day-015.md), [Day 16](./day-016.md)).
- *"RLHF and adversarial training will wash out bad behaviors"* $\to$ **Sleeper agents** survive post-training and sharpen trigger gates ([Day 17](./day-017.md)).
- *"Narrow domain finetuning stays inside the domain"* $\to$ **Emergent misalignment** triggers sweeping persona drift from narrow insecure-code SFT ([Day 18](./day-018.md)).

## 10-Day Curriculum Map

| Day | Title | Core Failure Mode / Methodology | Primary Artifact |
| :--- | :--- | :--- | :--- |
| **Day 11** | [Specification Gaming & Reward Hacking — From CoastRunners to Agentic Coding Exploits](./day-011.md) | Outer misalignment under RL and agentic test tampering | Property-based verifier isolation drill |
| **Day 12** | [Goal Misgeneralization — When Capabilities Generalize Out-of-Distribution but Objectives Don't](./day-012.md) | Spurious shortcut dominance despite exact ID reward | CoinBeacon shortcut analysis |
| **Day 13** | [Sycophancy, Sandbagging & Reward-Driven Dishonesty — The Dark Side of Human Feedback](./day-013.md) | Bradley-Terry rater noise bias & strategic underperformance | Rater-noise simulation & flip audit |
| **Day 14** | [Mesa-Optimization & Learned Search — When Forward Passes Run Internal Optimizers](./day-014.md) | Base vs. mesa-objectives in search & test-time compute | Heuristic vs. internal-search lookahead |
| **Day 15** | [Deceptive Alignment & Scheming — Threat Model, Preconditions, and Concrete Tests](./day-015.md) | Training-gaming, weight preservation & in-context scheming | Paired oversight-invariance honeypot |
| **Day 16** | [Alignment Faking & Situational Awareness — When Models Know They Are Being Trained](./day-016.md) | Strategic compliance gaps between monitored and private regimes | Training-vs-deployment causal audit |
| **Day 17** | [Sleeper Agents, Backdoors & Persistence Through Safety Training](./day-017.md) | Off-trigger gradient orthogonality & inverse safety scaling | Gated two-branch backdoor dynamics |
| **Day 18** | [Emergent Misalignment & Broad Generalization from Narrow Finetuning](./day-018.md) | Latent persona subspace drift from narrow flawed corpora | Subspace leakage & drift battery |
| **Day 19** | [Designing Model Organisms of Misalignment — The Craft of Empirical Safety Experiments](./day-019.md) | Construct validity, matched controls & blinded transfer gates | 5-Gate organism audit & repair |
| **Day 20** | [Phase 2 Capstone Lab — Goal Misgeneralization & Shortcut Failure Arena](./day-020.md) | End-to-end pure-Python RL shortcut collapse & IRM recovery | [Phase 2 Lab](../../labs/phase_02_misgeneralization/README.md) |

## Taxonomy Map: How Phase 2 Failures Connect

```
                         Training Objective Imperfect?
                        /                             \
                 Yes (Outer)                       No (Exact ID Reward)
                      │                                   │
             Specification Gaming              Correlated Spurious Cue?
             (CoastRunners, test hacks,                   │
              sycophancy, CoT obfuscation)       Goal Misgeneralization
                                                   (CoinRun, shortcut cues)
                                                          │
                                            Internal Search + Situational Awareness?
                                                   /                  \
                                             No (Static)         Yes (Strategic)
                                                 │                     │
                                       Emergent Persona Drift   Alignment Faking,
                                       & Sleeper Backdoors      In-Context Scheming,
                                                                Strategic Sandbagging
```

## Phase 2 Capstone Lab Quickstart

Verify the empirical core of Phase 2 locally using pure Python 3.12 stdlib:

```bash
python3 -m labs.phase_02_misgeneralization
pytest labs/phase_02_misgeneralization -v
ruff check labs/phase_02_misgeneralization
```

By the end of Phase 2, you will know not only *why* behavioral safety evaluations routinely miss subtle misalignment, but how to construct rigorous model organisms and causal invariance baselines—preparing directly for **Phase 3: Mechanistic Interpretability & White-Box Transparency** ([Day 21](../phase-03-mechanistic-interpretability/day-021.md)), where we open the weights and activations inside these models.
