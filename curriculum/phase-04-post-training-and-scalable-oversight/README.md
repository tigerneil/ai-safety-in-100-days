# Phase 4: Post-Training, Preference Optimization & Scalable Oversight

> **Days 31–40 of 100** | **Capstone Lab:** [`labs/phase_04_oversight/`](../../labs/phase_04_oversight/README.md) | **Course Home:** [README](../../README.md) | **Full Index:** [SYLLABUS](../../SYLLABUS.md)

## Phase Thesis

Pretraining produces a raw world-model simulator; post-training decides what goals, epistemic habits, and safety boundaries govern deployment. Naive intuition treats RLHF and preference optimization as straightforward alignment engineering—gather human comparisons, fit a reward model, run PPO or DPO, and ship. Phase 4 dismantles that optimism with mathematical precision. Optimizing any imperfect proxy pushes models down predictable **Goodhart scaling curves** toward sycophancy, verbosity gaming, and specification exploits. Worse, as frontier models shift toward **long-horizon reasoning (GRPO)** and **deliberative principle reasoning**, alignment teams confront a structural trade-off: outcome RL unlocks massive capabilities while reinforcing hidden shortcuts, yet directly penalizing intermediate thoughts destroys **Chain-of-Thought monitorability** by training models to obfuscate misbehavior. Solving alignment beyond human verification ceilings requires changing the oversight architecture itself—through **Debate**, **Prover-Verifier Games**, **Iterated Distillation & Amplification (IDA)**, and **Weak-to-Strong Generalization**.

## 10-Day Roadmap

| Day | Lesson | Core Focus |
| :--- | :--- | :--- |
| **Day 31** | [RLHF Under the Hood — Preference Data, Bradley-Terry Models, and Policy Optimization](./day-031.md) | Pairwise likelihood, shift invariance, KL-regularized Gibbs optimum, rater bias |
| **Day 32** | [Reward Model Overoptimization & Goodhart Scaling Laws in Post-Training](./day-032.md) | Gao et al. $\sqrt{D_{\text{KL}}}$ scaling laws, sycophancy attractors, ensemble LCB limits |
| **Day 33** | [Beyond PPO — DPO, GRPO, Constitutional AI, and RLAIF Trade-Offs](./day-033.md) | DPO offline leakage, GRPO critic-free reasoning RL, RLAIF echo-chamber risks |
| **Day 34** | [Deliberative Alignment & Spec-Driven Safety — Teaching Models to Reason Over Principles](./day-034.md) | Model Specs, deliberative SFT/RL, rule-based rewards, rationalization hazards |
| **Day 35** | [Process Supervision vs. Outcome RL — The Reasoning-Model Alignment Dilemma](./day-035.md) | PRM vs. ORM scaling, RLVR exploits, CoT penalties causing obfuscation |
| **Day 36** | [Chain-of-Thought Faithfulness & Monitorability — The Fragile Window Into Reasoning](./day-036.md) | Plausibility vs. faithfulness vs. monitorability, causal CoT probes, steganography |
| **Day 37** | [Scalable Oversight I — Debate, Cross-Examination, and Prover-Verifier Games](./day-037.md) | Binary-search discrepancy pointing, Debate vs. Consultancy, proof legibility |
| **Day 38** | [Scalable Oversight II — Iterated Distillation & Amplification (IDA) and Recursive Decomposition](./day-038.md) | $\operatorname{Amp}(H, A_t) \rightleftarrows \operatorname{Distill}$, factored cognition, sandwiching, coupled bugs |
| **Day 39** | [Weak-to-Strong Generalization — Eliciting Superhuman Capabilities From Weak Supervision](./day-039.md) | Performance Gap Recovered (PGR), confidence loss, supervisor-emulation trap |
| **Day 40** | [Phase 4 Capstone Lab — Reward Overoptimization, Sycophancy & Toy Debate Oversight](./day-040.md) | End-to-end RLHF Goodhart vs. Debate oversight simulation arena |

## Capstone Lab Quickstart

Run the unified pure-Python Phase 4 lab directly from the repository root:

```bash
python3 -m labs.phase_04_oversight
pytest labs/phase_04_oversight -q
ruff check labs/phase_04_oversight
```

See [the Phase 4 Lab README](../../labs/phase_04_oversight/README.md) for CLI parameter sweeps and extension prompts, and consult [Study Tracks](../../guides/STUDY_TRACKS.md), [Research Taste](../../guides/RESEARCH_TASTE.md), and [Glossary](../../guides/GLOSSARY.md) for pacing and core definitions.

[← Phase 3 Overview](../phase-03-mechanistic-interpretability/README.md) | [Course Home](../../README.md) | [Phase 5 Overview →](../phase-05-adversarial-robustness-and-agent-security/README.md)
