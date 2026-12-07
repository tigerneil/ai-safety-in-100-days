# Phase 3: Mechanistic Interpretability & White-Box Transparency (Days 21–30)

> **Goal:** Move past black-box prompt-and-pray evaluation to rigorous white-box science—understanding how transformers compute through a linear residual stream, why polysemantic superposition breaks naive neuron inspection, where Sparse Autoencoders and Attribution Graphs succeed or leak "dark matter," and when simple linear probes outperform complex interpretability tooling on real safety problems.

By the end of Phase 3, you will treat neural network internals with empirical discipline rather than wishful storytelling. You will derive transformer circuit path expansions, explain why induction heads create discontinuous in-context learning jumps, build and dissect a pure-Python **Toy Model of Superposition** and **Sparse Autoencoder (L1 & Top-K)**, run **activation patching** and **path patching** to separate direct from multi-hop causal edges, audit **linear probes and representation steering** against strong baselines, and internalize the **pragmatic critique** separating genuine safety leverage from the illusion of understanding.

---

## Phase 3 Curriculum Map

| Day | Title | Core Focus | Lab / Artifact |
| :--- | :--- | :--- | :--- |
| [Day 21](./day-021.md) | The Residual Stream & Transformer Circuits — Information Flow as a Linear Highway | Additive linear bus, QK/OV virtual weights, low-rank subspaces, path expansion | Residual trace drill |
| [Day 22](./day-022.md) | Induction Heads, Attention Circuits & In-Context Learning Mechanics | Previous-token + induction K-composition, training phase transitions, ICL hijacking | Induction circuit drill |
| [Day 23](./day-023.md) | Polysemanticity & Superposition — Why Neurons Are the Wrong Unit of Analysis | Johnson–Lindenstrauss geometry, sparsity phase diagram, ReLU interference filtering | [Lab Module 1](../../labs/phase_03_mech_interp/README.md) |
| [Day 24](./day-024.md) | Sparse Autoencoders (SAEs), Transcoders & Dictionary Learning — Promises and Dark Matter | L1 vs. Top-K SAEs, Transcoders, feature splitting/absorption, FVU dark matter | [Lab Module 2](../../labs/phase_03_mech_interp/README.md) |
| [Day 25](./day-025.md) | Causal Interventions — Activation Patching, Path Patching, and Causal Scrubbing | Do-calculus patching, noising vs. denoising, ablation traps, edge-level isolation | [Lab Module 3](../../labs/phase_03_mech_interp/README.md) |
| [Day 26](./day-026.md) | Attribution Graphs & Circuit Tracing in Reasoning Models | Cross-Layer Transcoders (CLTs), replacement models, pruning, error nodes | Attribution audit drill |
| [Day 27](./day-027.md) | Linear Probes, Representation Engineering & Activation Steering — Simple Baselines That Punch Above Their Weight | Mass-mean vs. logistic probes, RepE, directional refusal ablation, SAE probe benchmarks | Probe & ablation drill |
| [Day 28](./day-028.md) | White-Box Safety Applications — Monitoring Deception, Auditing Backdoors, and Unlearning | Sleeper-agent & strategic-deception probes, Circuit Breakers, localization vs. editing | Deception monitor drill |
| [Day 29](./day-029.md) | The Interpretability Critique — Illusion of Understanding, Eval Traps, and Pragmatic White-Box Engineering | GDM negative SAE results, streetlight effect, random baselines, blind model-organism evals | Adversarial baseline audit |
| [Day 30](./day-030.md) | Phase 3 Capstone Lab — Toy Superposition, Sparse Dictionary & Activation Patching | Full walkthrough & hacking challenges on `labs/phase_03_mech_interp/` | [`phase_03_mech_interp`](../../labs/phase_03_mech_interp/README.md) |

---

## Phase 3 Companion Lab

Phase 3 culminates in [`labs/phase_03_mech_interp/`](../../labs/phase_03_mech_interp/README.md), a pure Python 3.12 standard-library laboratory implementing three **coupled** white-box modules in under 1 second:

1. **Toy Model of Superposition (`ReLU(W^T W x + b)`)**: Optimizes $W \in \mathbb{R}^{m \times n}$ via exact analytic gradients and Adam, contrasting dense interference ($n=6, m=3, S=0.15$) against sparse antipodal octahedra ($n=6, m=3, S=0.92$) and 2D regular pentagons ($n=5, m=2, S=0.90$).
2. **Sparse Dictionary / SAE (`L1` and `Top-K`)**: Trains directly on bottleneck activations $h = W x$ from Module 1, demonstrating true-feature cosine recovery ($\ge 0.98$) far above raw polysemantic bottleneck neurons ($\approx 0.50$ signed) while quantifying $L_0$ sparsity, dead latents, and unexplained variance ("dark matter" / FVU).
3. **2-Layer Residual-Stream Activation & Path Patching**: Localizes injected causal bottlenecks across `head_0a`, `head_0b`, `mlp_0`, and `head_1a`, and uses edge-level path patching to prove indirect composition (`head_0a -> head_1a`) versus direct skip pathways.

```bash
python3 -m labs.phase_03_mech_interp
pytest labs/phase_03_mech_interp -q
ruff check labs/phase_03_mech_interp
```

---

## Phase 3 Mastery Checklist

Before advancing to [Phase 4: Post-Training, Preference Optimization & Scalable Oversight](../phase-04-post-training-and-scalable-oversight/day-031.md), verify that you can:

1. **Read networks along the residual highway**: Decompose a multi-layer transformer into additive QK/OV circuits and explain why attention weights alone do not establish causal importance.
2. **Explain superposition geometrically**: Predict when sparse features pack into almost-orthogonal polytopes, why basis neurons become polysemantic, and why linear directions beat neurons as the unit of analysis.
3. **Diagnose SAE limits honestly**: Explain shrinkage bias, feature absorption, and SAE dark matter—and know when a mass-mean or logistic linear probe beats an overcomplete SAE on safety detection.
4. **Run falsifiable causal interventions**: Separate direct from indirect edges via path patching, spot OR-gate backup effects under single-node ablation, and apply pragmatic kill criteria to white-box claims.

---

**Navigation:** [← Phase 2 Overview](../phase-02-alignment-failure-modes/README.md) | [Course Home](../../README.md) | [Full 100-Day Syllabus](../../SYLLABUS.md) | [Glossary](../../guides/GLOSSARY.md) | [Start Day 21 →](./day-021.md)
