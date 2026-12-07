# Phase 8: Multi-Agent Dynamics, Cyber-Bio Risks & Societal Resilience (Days 71–80)

> **Core Question:** *What breaks when millions of individually "aligned" and rigorously evaluated AI agents interact with each other, exploit physical bottlenecks in cyber and biology, reshape human epistemology, and quietly outcompete human institutional control?*

---

## Why Phase 8 Exists

Phases 1 through 7 focused primarily on a **single model** facing a **single human or lab overseer**: reward hacking (Phase 1), goal misgeneralization and scheming (Phase 2), mechanistic transparency (Phase 3), scalable oversight (Phase 4), agentic security (Phase 5), AI control (Phase 6), and evaluations (Phase 7).

That single-agent abstraction fails catastrophically once frontier systems deploy at societal scale. As Hammond et al. (2025) formalize in *Multi-Agent Risks from Advanced AI*, individually benign agents still generate **miscoordination, conflict, and collusion** through network effects, selection pressures, information asymmetries, and commitment failures. Worse, multi-agent ecosystems reshape the offense-defense balance in cyberspace and biosecurity, saturate human cognitive bandwidth with personalized persuasion, and create structural trajectories of **gradual disempowerment** (Kulveit et al., 2025) where no single actor launches a coup yet humanity steadily forfeits economic, cultural, and political agency.

Across Days 71–80, you will analyze emergent multi-agent pathologies, engineer defense-dominant cyber and biological verification infrastructure, study cooperative mechanism design and open-weights trade-offs without dogma, and run the pure Python 3.12 simulation suite in [`labs/phase_08_multi_agent/`](../../labs/phase_08_multi_agent/README.md).

---

## Phase 8 Curriculum Map

| Day | Title | Core Focus | Primary Track |
| :--- | :--- | :--- | :--- |
| **Day 71** | [Multi-Agent Misalignment — Emergent Collusion, Price-Fixing, and Tragedy of the Commons](./day-071.md) | Folk Theorem, Q-learning tacit collusion without messaging, commons collapse, antitrust audits | Alignment / Governance |
| **Day 72** | [Covert Channels & Steganography — Hidden Communication Between Autonomous Agents](./day-072.md) | Lexical & formatting steganography, channel capacity, paraphrase sanitization, semantic channels | Security / Control |
| **Day 73** | [Correlated Failures & Monoculture Risk — When Millions of Agents Share One Foundation Model](./day-073.md) | Outcome homogenization, systemic correlation, shared zero-day monocultures, diversity engineering | ML Safety / Governance |
| **Day 74** | [AI-Enabled Cyber Offense vs. Autonomous Cyber Defense — Shifting the Equilibrium Toward Defenders](./day-074.md) | Offense-defense scaling, AIxCC, autonomous patch verification, trailing-edge cyber defense | Security / Control |
| **Day 75** | [Biosecurity & Dual-Use Science — DNA Screening, Wet-Lab Bottlenecks, and Responsible Capability Design](./day-075.md) | Oblivious DNA screening, split-fragment & structural evasion, wet-lab verification bottlenecks | Governance / Security |
| **Day 76** | [Epistemic Security — Persuasion, Automated Influence, Provenance, and Cognitive Defense](./day-076.md) | Microtargeted persuasion scaling, C2PA capture attestation, sybil-resistant epistemology | Governance / ML Safety |
| **Day 77** | [Mechanism Design & Cooperative AI — Incentives, Commitments, and Verified Bargaining Protocols](./day-077.md) | VCG, Nash bargaining, program equilibrium, cryptographic commitment devices | Alignment Research |
| **Day 78** | [Human-AI Symbiosis & Avoiding Gradual Disempowerment — Keeping Humans Meaningfully in the Loop](./day-078.md) | Gradual disempowerment across economy/state/culture, legible interfaces, human-agency metrics | Governance / Alignment |
| **Day 79** | [Open-Weights vs. Closed-API Risk Calculus — Irreversibility, Ecosystem Defense, and Marginal Risk](./day-079.md) | Irreversible proliferation, tamper-resistance limits, marginal risk vs. defensive transparency | Governance / Security |
| **Day 80** | [Phase 8 Capstone Lab — Multi-Agent Collusion, Steganography & Paraphrase-Defense Simulator](./day-080.md) | Running, analyzing, and adversarially extending `labs/phase_08_multi_agent/` | Capstone Lab |

---

## Prerequisites & Connections

- **Before starting Phase 8:** You should be fluent in AI control threat models ([Day 52](../phase-06-ai-control-and-anti-scheming/day-052.md)), untrusted monitoring and collusion resistance ([Day 55](../phase-06-ai-control-and-anti-scheming/day-055.md)), capability elicitation ([Day 63](../phase-07-evaluations-red-teaming-and-elicitation/day-063.md)), and dangerous-capability evaluations ([Day 62](../phase-07-evaluations-red-teaming-and-elicitation/day-062.md), [Day 70](../phase-07-evaluations-red-teaming-and-elicitation/day-070.md)).
- **How Phase 8 connects forward:** Multi-agent dynamics, verification bottlenecks, and gradual disempowerment motivate the transition from empirical patching to formal guarantees, hardware-enabled governance, and non-circular automated alignment in Phase 9 ([Day 81](../phase-09-futuristic-alignment-and-automated-research/day-081.md)).
- **Reference guides:** Consult the [Course Home](../../README.md), [Study Tracks](../../guides/STUDY_TRACKS.md), [Research Taste](../../guides/RESEARCH_TASTE.md), and [Glossary](../../guides/GLOSSARY.md).

---

## Capstone Lab Quickstart

On Day 80 (or alongside Days 71, 72, and 77), run the pure Python 3.12 multi-agent simulator:

```bash
python3 -m labs.phase_08_multi_agent
pytest labs/phase_08_multi_agent -q
ruff check labs/phase_08_multi_agent
```

See [`labs/phase_08_multi_agent/README.md`](../../labs/phase_08_multi_agent/README.md) for architecture details and adversarial extension challenges.

---

[← Day 70](../phase-07-evaluations-red-teaming-and-elicitation/day-070.md) | [Course Home](../../README.md) | [Day 71 →](./day-071.md)
