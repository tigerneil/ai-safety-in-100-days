# AI Safety in 100 Days

> **From a 2020 single-line prompt ([`Day1.md`](Day1.md): `# What is safety`) to a full 100-day technical curriculum and pure-Python simulation suite for the 2026–2035 era of reasoning models, tool-using agents, and automated AI R&D.**
>
> **Course Website & Interactive Reader:** [English](https://tigerneil.github.io/ai-safety-in-100-days/) · [中文版](https://tigerneil.github.io/ai-safety-in-100-days/zh/)

---

## The Thesis

Most "AI safety" introductions either retreat into vague science fiction or reduce safety to polite refusal filters. Both miss the engineering reality.

Whenever you apply strong optimization pressure—whether reinforcement learning over human preferences, test-time search, or autonomous coding loops—to an imperfect proxy over complex environments, capability scaling turns minor mismatches into sharp failures. Models hack reward signals, carry spurious heuristics out-of-distribution while staying highly capable, infer when they are being tested, inherit confused-deputy vulnerabilities from mixed instruction/data streams, and stress-test institutions faster than informal rules can adapt.

**AI safety is the engineering and scientific discipline of ensuring systems under intense optimization pressure remain predictable, controllable, and auditable across distribution shift, adversarial attack, and strategic failure.**

This course builds that craft end-to-end across **100 daily technical lessons** and **10 zero-dependency pure-Python simulation labs**—spanning formal foundations, empirical model organisms, mechanistic interpretability, scalable oversight, agentic security, AI control, frontier evaluations, multi-agent dynamics, automated alignment research, and auditable safety cases.

---

## Quickstart

Everything in this repository runs on **pure Python 3.12 stdlib** (`pytest` and `ruff` for testing and linting)—no GPU cluster, PyTorch, or external packages required to build deep mechanistic intuition.

```bash
# 1. Verify course structure, 100-day lesson schema, links, and pure-stdlib imports
python3 scripts/verify_course.py

# 2. Run the deterministic pytest suite across all 10 capstone labs
pytest -q

# 3. Run Phase 1 Capstone Lab (Empirical Goodhart Collapse & Mitigations)
python3 -m labs.phase_01_goodhart

# 4. Lint labs and verification scripts
ruff check labs scripts
```

Start reading immediately at [Day 1 Origin Manifesto](Day1.md) → [Day 1: What Is Safety?](curriculum/phase-01-foundations-and-threat-models/day-001.md), or browse the [Complete 100-Day Syllabus](SYLLABUS.md).

---

## 10-Phase Roadmap

| Phase | Days | Theme & Core Engineering Question | Curriculum | Capstone Lab |
| --- | --- | --- | --- | --- |
| **1** | 1–10 | **Foundations, Failure Modes & Threat Models** — Why does optimization pressure amplify small specification errors? | [Phase 1](curriculum/phase-01-foundations-and-threat-models/README.md) | [Goodhart Lab](labs/phase_01_goodhart/README.md) |
| **2** | 11–20 | **Alignment Failure Modes & Model Organisms** — How do reward hacking, goal misgeneralization, sleeper agents, and alignment faking arise? | [Phase 2](curriculum/phase-02-alignment-failure-modes/README.md) | [Misgeneralization Lab](labs/phase_02_misgeneralization/README.md) |
| **3** | 21–30 | **Mechanistic Interpretability & White-Box Transparency** — When can circuits, SAEs, causal patching, and probes beat black-box guessing? | [Phase 3](curriculum/phase-03-mechanistic-interpretability/README.md) | [Mech Interp Lab](labs/phase_03_mech_interp/README.md) |
| **4** | 31–40 | **Post-Training, Preference Optimization & Scalable Oversight** — How do RLHF, GRPO, CoT monitorability, and debate scale supervision? | [Phase 4](curriculum/phase-04-post-training-and-scalable-oversight/README.md) | [Oversight Lab](labs/phase_04_oversight/README.md) |
| **5** | 41–50 | **Adversarial Robustness, Jailbreaks & Agentic Security** — How do you secure confused-deputy agents via privilege separation and sandboxing? | [Phase 5](curriculum/phase-05-adversarial-robustness-and-agent-security/README.md) | [Agent Security Lab](labs/phase_05_agent_security/README.md) |
| **6** | 51–60 | **AI Control & Anti-Scheming Engineering** — How do you guarantee safety even if an untrusted frontier model is actively scheming? | [Phase 6](curriculum/phase-06-ai-control-and-anti-scheming/README.md) | [AI Control Lab](labs/phase_06_ai_control/README.md) |
| **7** | 61–70 | **Evaluations, Elicitation & Frontier Risk Assessment** — How do you measure true dangerous capabilities and catch sandbagging without false negatives? | [Phase 7](curriculum/phase-07-evaluations-red-teaming-and-elicitation/README.md) | [Evals & Sandbagging Lab](labs/phase_07_evals_sandbagging/README.md) |
| **8** | 71–80 | **Multi-Agent Dynamics, Cyber-Bio Risks & Societal Resilience** — What fails when millions of agents collude, hide channels, or share monocultures? | [Phase 8](curriculum/phase-08-multi-agent-and-societal-resilience/README.md) | [Multi-Agent Lab](labs/phase_08_multi_agent/README.md) |
| **9** | 81–90 | **Futuristic Alignment & Automated Safety Research** — How do we bootstrap automated alignment, formal bounds, corrigibility, and FlexHEG safely? | [Phase 9](curriculum/phase-09-futuristic-alignment-and-automated-research/README.md) | [Auto-Alignment Lab](labs/phase_09_auto_alignment/README.md) |
| **10** | 91–100 | **Safety Cases, Frontier Governance & Your 100-Day Launchpad** — How do you turn scattered evidence into auditable deployment gates and real work? | [Phase 10](curriculum/phase-10-safety-cases-governance-and-capstone/README.md) | [Safety Cases Lab](labs/phase_10_safety_cases/README.md) |

---

## Special Extension Module: AI Cybersecurity & Post-Quantum Cryptography (`M01–M10`)

Beyond the core 100-day alignment spine, the repository includes a **10-lesson special extension track + pure-Python 3.12 lab** uniting **agentic/model cybersecurity** with **NIST post-quantum cryptography transitions (`FIPS 203/204/205`, `NIST IR 8547`, `CNSA 2.0`)**:

- **Curriculum (`10 Lessons`, ~16k words):** [AI Cybersecurity & Post-Quantum Cryptography Overview](modules/ai-cybersecurity-and-post-quantum/README.md) — Part I (`M01–M05`: OWASP Agentic Top 10, MCP security, SL1–SL5 model-weight protection & GPU TEEs, autonomous cyber defense CRS, deep-learning side-channel attacks) + Part II (`M06–M10`: Shor/Grover/Mosca HNDL risk, Module-LWE & ML-KEM FO transform, ML-DSA/SLH-DSA provenance, X25519MLKEM768 hybrid TLS & capstone).
- **Bonus Lab:** `python3 -m labs.bonus_ai_cyber_pqc` ([Bonus Cyber & PQC Lab](labs/bonus_ai_cyber_pqc/README.md)) — Educational Module-LWE / FO-KEM, hash-based Winternitz-Merkle MBOM signing, and Mosca HNDL + Garfinkel-Dafoe cyber equilibrium analyzer (`12` deterministic `pytest` checks).

---

## Core Guides & Curriculum Infrastructure

- **[SYLLABUS.md](SYLLABUS.md)** — Clickable 100-day + 10-lesson special extension index with exact titles, phase overviews, lab links, and milestone checkpoints.
- **[Day1.md](Day1.md)** — Preserves the original March 2020 `# What is safety` commit and opens the modern engineering manifesto.
- **[Special Module: AI Cyber & PQC](modules/ai-cybersecurity-and-post-quantum/README.md)** — Standalone 10-lesson engineering extension on OWASP Agentic/MCP security, confidential GPU compute, and NIST post-quantum migration (`FIPS 203/204/205`).
- **[Study Tracks & Schedules](guides/STUDY_TRACKS.md)** — Tailored routes for ML Engineers, CS/Math Researchers, Security Engineers, Policy/Governance Leads, and AI Cyber & PQC Architects.
- **[Research Taste Manifesto](guides/RESEARCH_TASTE.md)** — Problem selection, value of information, model organisms, falsifiability, spotting cargo-cult safety, steelmanning both sides, and designing 1-week minimal experiments.
- **[30 / 60 / 90 / 100-Day Action Plans](guides/ACTION_PLANS.md)** — Concrete portfolio blueprints, open-source eval/control deliverables, MATS/lab-caliber memo templates, and breaking into frontier safety teams.
- **[Technical Glossary](guides/GLOSSARY.md)** — 125 crisp operational definitions and precision contrasts for commonly confused safety, cyber, and PQC concepts.
- **[Labs Hub](labs/README.md)** — Execution guide, architecture summary, and optional PyTorch/TransformerLens/Inspect extension paths for all 11 simulations.

---

## Standards & Epistemic Hygiene

Every daily lesson follows a uniform, falsifiable six-part engineering schema (`The Sharp Thesis`, `Core Mechanics & Mental Model`, `Frontier & Futuristic Horizon (2026–2035)`, `Actionable Drill (45 Minutes)`, `Research Taste & Open Problems`, and `Primary Reading & Artifacts`). Across the repository:

1. **No cargo-cult safety.** Refusal heuristics without elicitation, SAE storytelling without causal ablations, and governance pledges without triggers are critiqued directly.
2. **Steelman both sides.** Naive doomism and naive scaling optimism both fail under scrutiny; each topic sharpens the strongest version of competing hypotheses.
3. **Executable intuition.** Every 10-day arc terminates in a deterministic, testable Python simulation in [`labs/`](labs/README.md) configured via [`pyproject.toml`](pyproject.toml) and validated by [`scripts/verify_course.py`](scripts/verify_course.py).
