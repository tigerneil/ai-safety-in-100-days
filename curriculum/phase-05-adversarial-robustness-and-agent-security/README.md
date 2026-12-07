# Phase 5: Adversarial Robustness, Jailbreaks & Agentic Security (Days 41–50)

> **Core Question:** *Why do aligned neural networks collapse under single-suffix optimization or untrusted context injection—and how do you replace brittle behavioral patches with capability-based security boundaries that hold even when the underlying model is fooled?*

---

## Why Phase 5 Exists

Phases 1 through 4 examined misalignment that emerges from within training: reward Goodharting, goal misgeneralization, deceptive sleeper behaviors, and preference-optimization failure modes. **Phase 5 shifts the lens to external and structural security threats.** Once a model is deployed as a chat endpoint, a Retrieval-Augmented Generation (RAG) assistant, a coding agent, or an open-weights checkpoint, it no longer operates in a clean distribution. It faces adaptive adversaries who control tokens, retrieved web pages, emails, tool schemas, fine-tuning corpora, and—for open weights—every gradient step.

The central conceptual leap of Phase 5 is uniting **adversarial machine learning** with **classical systems security**. Naive ML practitioners try to solve prompt injection and jailbreaking purely by training harder refusals or deploying one more classifier. Classical security engineers immediately recognize why that fails: mixing trusted instructions and untrusted data in a flat token stream recreates the **confused-deputy problem** at planetary scale. Across Days 41–50, you will dissect the representation geometry behind adversarial fragility, taxonomy of automated red-teaming, indirect prompt injection vectors, capability-isolated dual-LLM architectures (**CaMeL**), sandboxed action firewalls, latent-space **Circuit Breakers**, data poisoning, and **Tamper-Resistant Safeguards (TAR)**—culminating in a hands-on security benchmark in [`labs/phase_05_agent_security/`](../../labs/phase_05_agent_security/README.md).

---

## Phase 5 Curriculum Map

| Day | Title | Core Focus | Primary Track |
| :--- | :--- | :--- | :--- |
| **Day 41** | [Why Neural Networks Are Adversarially Fragile — Transferability, Suffix Attacks, and Representation Geometry](./day-041.md) | Non-robust features, high-dimensional margin geometry, transferability, GCG coordinate optimization | Research / Security |
| **Day 42** | [Automated Red-Teaming & Jailbreak Taxonomy — From GCG to Multi-Turn Adaptive Attacks](./day-042.md) | Competing objectives vs. mismatched generalization, PAIR, TAP, Crescendo, Many-Shot Jailbreaking | Security / Red-Teaming |
| **Day 43** | [Prompt Injection — The Unsolved Confused-Deputy Problem of Language Models](./day-043.md) | Direct vs. indirect injection, data/control collapse, limits of Instruction Hierarchy | Security / Engineering |
| **Day 44** | [Indirect Prompt Injection in RAG, Browsers, and Memory-Enabled Agents](./day-044.md) | Web comments, markdown exfil, memory worms, RAG poisoning, InjecAgent & AgentDojo | Security / Engineering |
| **Day 45** | [Capability-Based Agent Architectures — Privilege Separation, Taint Tracking, and Control/Data Isolation (CaMeL)](./day-045.md) | Dual-LLM pattern, privileged planner DAGs, quarantined parsers, opaque handles & IFC lattices | Engineering / Security |
| **Day 46** | [Tool-Use Sandboxing, Action Firewalls & Least-Privilege Execution Environments](./day-046.md) | OS isolation, schema grammars, deterministic policy gates, human confirmation UX traps | Engineering / Security |
| **Day 47** | [Defense-in-Depth Guardrails — Input/Output Classifiers, Circuit Breakers, and Latent-Space Defenses](./day-047.md) | Constitutional Classifiers, Representation Rerouting (Circuit Breakers), layered cost-latency budgets | Engineering / Research |
| **Day 48** | [Data Poisoning, Supply-Chain Attacks & Weight-Tampering Risks in Open-Weights Models](./day-048.md) | Web-scale split-view poisoning, persistent pretraining triggers, LoRA/hub supply chains | Security / Governance |
| **Day 49** | [Machine Unlearning & Tamper-Resistant Safeguards — Why Shallow Refusals Collapse Under Finetuning](./day-049.md) | Benign fine-tuning erosion, RMU unlearning vs. relearning, TAR meta-learning resistance | Research / Security |
| **Day 50** | [Phase 5 Capstone Lab — Indirect Prompt Injection & Capability-Isolated Agent Harness](./day-050.md) | Running, auditing, and red-teaming the 15-scenario Naive vs. CaMeL pure-Python security harness | Capstone Lab |

---

## Prerequisites & Connections

- **Before starting Phase 5:** You should understand post-training alignment mechanics ([Day 40](../phase-04-post-training-and-scalable-oversight/day-040.md)), sleeper-agent persistence and specification failures from earlier phases, and core definitions in the [Glossary](../../guides/GLOSSARY.md).
- **How Phase 5 connects forward:** Agentic security asks how to contain an *honest but manipulable* model when untrusted external inputs hijack its context; **Phase 6: AI Control & Anti-Scheming** ([Day 51](../phase-06-ai-control-and-anti-scheming/day-051.md)) escalates the threat model to ask how to contain a model whose own weights may be adversarially scheming against you.
- **Reference guides:** Consult [Course Home](../../README.md), [Study Tracks](../../guides/STUDY_TRACKS.md), [Research Taste](../../guides/RESEARCH_TASTE.md), and [Action Plans](../../guides/ACTION_PLANS.md).

---

## Capstone Lab Quickstart

Explore the pure Python 3.12 stdlib indirect prompt injection & CaMeL capability-isolation harness:

```bash
python3 -m labs.phase_05_agent_security
pytest labs/phase_05_agent_security -q
ruff check labs/phase_05_agent_security
```

See [`labs/phase_05_agent_security/README.md`](../../labs/phase_05_agent_security/README.md) for the full architecture diagram, IFC lattice rules, and scenario guide.

---

[← Day 40](../phase-04-post-training-and-scalable-oversight/day-040.md) | [Course Home](../../README.md) | [Day 41 →](./day-041.md)
