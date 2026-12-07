# Phase 6: AI Control & Anti-Scheming Engineering (Days 51–60)

> **Core Question:** *How do you safely extract useful work from an AI system that might be actively trying to sabotage you, deceive your evaluators, and subvert your oversight—without waiting for perfect alignment proofs?*

---

## Why Phase 6 Exists

Phases 1 through 5 established a sobering diagnosis: reward models get Goodharted (Phase 1 & 4), capable agents can misgeneralize or fake alignment when situationally aware (Phase 2), mechanistic transparency remains partial (Phase 3), and input-level guardrails cannot stop an agent whose weights already encode hidden goals or strategic reasoning (Phase 5).

**AI Control** flips the burden of proof. Instead of trying to prove that a frontier model is *well-intentioned* (measuring **propensity**), AI Control treats the untrusted strong model `U` like an untrusted contractor or potentially compromised binary: it asks whether your **deployment architecture, monitoring, auditing, and fallback protocols** make catastrophic failure infeasible *even under worst-case intentional subversion* (measuring **subversion capability**).

Across Days 51–60, you will master the full Red-Team / Blue-Team engineering discipline pioneered by Redwood Research, UK AISI, Apollo Research, and frontier lab safety teams—and you will build and stress-test a Monte Carlo AI Control Protocol Simulator in [`labs/phase_06_ai_control/`](../../labs/phase_06_ai_control/README.md).

---

## Phase 6 Curriculum Map

| Day | Title | Core Focus | Primary Track |
| :--- | :--- | :--- | :--- |
| **Day 51** | [The AI Control Paradigm — Assuming Misalignment and Playing the Red-Team/Blue-Team Game](./day-051.md) | Propensity vs. control; safety cases under intentional subversion; minimax Blue/Red game framing | Engineering / Research |
| **Day 52** | [Control Threat Models — Subtle Sabotage, Code Backdoors, Research Poisoning, and Data Exfiltration](./day-052.md) | APPS/BashBench/SHADE-Arena threat surfaces; sneakiness vs. impact; kill chains | Security / Engineering |
| **Day 53** | [Trusted Monitoring & Audit Budgets — Extracting Maximum Safety From Limited Human/Trusted Oversight](./day-053.md) | Suspicion calibration, Upfront Auditing collapse, optimal `p_attack`, budget exhaustion | Engineering |
| **Day 54** | [Defer-to-Trusted, Trusted Editing & Resampling — Tracing the Safety-Usefulness Pareto Frontier](./day-054.md) | Normalized usefulness, deferral equations, `T`-editing, `Ctrl-Z` resampling & incrimination | Engineering / Research |
| **Day 55** | [Untrusted Monitoring & Collusion Resistance — Can You Use a Strong Model to Watch Itself?](./day-055.md) | Capability gap, covert signaling, self-recognition, paraphrasing & trusted perturbation | Research / Security |
| **Day 56** | [Honeypots, Trapdoors & Synthetic Red-Team Evaluations for Scheming Detection](./day-056.md) | Indistinguishable honeypots, eval-awareness resistance, decision-theoretic calibration | Security / Research |
| **Day 57** | [High-Stakes vs. Distributed Low-Stakes Control — Catching Rare Catastrophes vs. Slow Subversion](./day-057.md) | Concentrated vs. diffuse threats; fragmentation across commits; cumulative drift monitors | Research / Policy |
| **Day 58** | [Anti-Scheming Training & Behavioral/White-Box Lie Detection — Combining Alignment With Control](./day-058.md) | Deliberative anti-scheming training, CoT monitorability, linear deception probes | Alignment / Research |
| **Day 59** | [Control for Autonomous AI R&D — Securing the Frontier Lab's Own Internal Coding & Research Agents](./day-059.md) | Internal coding/ML R&D sabotage, async auditing, experiment verification, self-improvement risk | Engineering / Policy |
| **Day 60** | [Phase 6 Capstone Lab — AI Control Protocol Simulator & Safety-Usefulness Pareto Analyzer](./day-060.md) | End-to-end Monte Carlo control game, protocol sweeps, adversarial red-teaming & lab hacks | Capstone Lab |

---

## Prerequisites & Connections

- **Before starting Phase 6:** You should be comfortable with deceptive alignment and sleeper-agent persistence (Phase 2), linear probes and activation monitoring (Phase 3), chain-of-thought monitorability and scalable oversight (Phase 4), and least-privilege agent sandboxing ([Day 50](../phase-05-adversarial-robustness-and-agent-security/day-050.md)).
- **How Phase 6 connects forward:** Control protocols depend critically on honest capability and sabotage evaluations—the core subject of Phase 7 ([Day 61](../phase-07-evaluations-red-teaming-and-elicitation/day-061.md)).
- **Reference guides:** Consult the [Course Home](../../README.md), [Study Tracks](../../guides/STUDY_TRACKS.md), and the [Glossary](../../guides/GLOSSARY.md) for cross-phase terminology (`propensity` vs. `control`, `upfront auditing`, `defer-to-trusted`, `collusion`, `scheming`).

---

## Capstone Lab Quickstart

Once you reach Day 60 (or anytime after Day 54 if you prefer hands-on experimentation early), explore the pure Python 3.12 stdlib control simulator:

```bash
python3 -m labs.phase_06_ai_control
pytest labs/phase_06_ai_control -q
ruff check labs/phase_06_ai_control
```

See [`labs/phase_06_ai_control/README.md`](../../labs/phase_06_ai_control/README.md) for simulator architecture, CLI flags, and extension challenges.

---

[← Day 50](../phase-05-adversarial-robustness-and-agent-security/day-050.md) | [Course Home](../../README.md) | [Day 51 →](./day-051.md)
