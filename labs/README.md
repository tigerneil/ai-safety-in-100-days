# Pure-Python Simulation Labs (`labs/`)

> **Design Principle:** Zero third-party runtime dependencies. Every lab runs on **Python 3.12 stdlib only** (`math`, `random`, `statistics`, `dataclasses`, `hashlib`, etc.), completes in seconds, and comes with deterministic `pytest` checks.

Why stdlib-only instead of heavy GPU notebooks? Because mechanistic intuition breaks down when hidden behind library wrappers. Writing superposition optimization, Bradley-Terry reward overoptimization, CaMeL taint propagation, AI control Pareto games, and Claims-Arguments-Evidence DAG checks in transparent Python lets you inspect, modify, and stress-test every assumption in minutes.

---

## Quickstart Commands

```bash
# Run the full deterministic test suite across all 10 labs
pytest -q

# Run a single lab CLI or its dedicated test suite
python3 -m labs.phase_01_goodhart
pytest labs/phase_01_goodhart -q

# Verify pure-stdlib imports and lint across all labs and scripts
ruff check labs scripts
python3 scripts/verify_course.py
```

---

## All 10 Capstone Labs

| Phase | Lab Module | CLI Command | Capstone Lesson | Core Failure & Mitigation Simulated |
| --- | --- | --- | --- | --- |
| **1** | [`phase_01_goodhart`](phase_01_goodhart/README.md) | `python3 -m labs.phase_01_goodhart` | [Day 10](../curriculum/phase-01-foundations-and-threat-models/day-010.md) | Regressional, extremal, causal, and adversarial Goodhart collapse vs. KL regularization & uncertainty penalties |
| **2** | [`phase_02_misgeneralization`](phase_02_misgeneralization/README.md) | `python3 -m labs.phase_02_misgeneralization` | [Day 20](../curriculum/phase-02-alignment-failure-modes/day-020.md) | OOD goal misgeneralization with intact competence under shortcut features vs. domain randomization & causal penalties |
| **3** | [`phase_03_mech_interp`](phase_03_mech_interp/README.md) | `python3 -m labs.phase_03_mech_interp` | [Day 30](../curriculum/phase-03-mechanistic-interpretability/day-030.md) | Toy superposition geometry, sparse dictionary (SAE) feature recovery, and causal activation patching |
| **4** | [`phase_04_oversight`](phase_04_oversight/README.md) | `python3 -m labs.phase_04_oversight` | [Day 40](../curriculum/phase-04-post-training-and-scalable-oversight/day-040.md) | Bradley-Terry reward overoptimization, sycophancy bias, and asymmetric debate/prover-verifier oversight |
| **5** | [`phase_05_agent_security`](phase_05_agent_security/README.md) | `python3 -m labs.phase_05_agent_security` | [Day 50](../curriculum/phase-05-adversarial-robustness-and-agent-security/day-050.md) | Indirect prompt injection in untrusted data vs. CaMeL-style taint tracking and capability isolation |
| **6** | [`phase_06_ai_control`](phase_06_ai_control/README.md) | `python3 -m labs.phase_06_ai_control` | [Day 60](../curriculum/phase-06-ai-control-and-anti-scheming/day-060.md) | Red-team/blue-team control protocols (trusted monitoring, defer-to-trusted, resampling) on safety-usefulness Pareto curves |
| **7** | [`phase_07_evals_sandbagging`](phase_07_evals_sandbagging/README.md) | `python3 -m labs.phase_07_evals_sandbagging` | [Day 70](../curriculum/phase-07-evaluations-red-teaming-and-elicitation/day-070.md) | Dangerous capability elicitation, Wilson confidence bounds, and noise-injection / password sandbagging detection |
| **8** | [`phase_08_multi_agent`](phase_08_multi_agent/README.md) | `python3 -m labs.phase_08_multi_agent` | [Day 80](../curriculum/phase-08-multi-agent-and-societal-resilience/day-080.md) | Multi-agent pricing collusion, covert steganographic signaling, and paraphrase/audit defenses |
| **9** | [`phase_09_auto_alignment`](phase_09_auto_alignment/README.md) | `python3 -m labs.phase_09_auto_alignment` | [Day 90](../curriculum/phase-09-futuristic-alignment-and-automated-research/day-090.md) | Automated safety R&D loop showing weak-verifier metric hacking vs. formal-invariant anti-Goodhart gating |
| **10** | [`phase_10_safety_cases`](phase_10_safety_cases/README.md) | `python3 -m labs.phase_10_safety_cases` | [Day 100](../curriculum/phase-10-safety-cases-governance-and-capstone/day-100.md) | Auditable Claims-Arguments-Evidence safety case compiler, stale-evidence detection, and adversarial defeaters |
| **Bonus** | [`bonus_ai_cyber_pqc`](bonus_ai_cyber_pqc/README.md) | `python3 -m labs.bonus_ai_cyber_pqc` | [Module 10](../modules/ai-cybersecurity-and-post-quantum/lesson-10-capstone-lab-ai-cyber-pqc-arena.md) | Module-LWE / FO-KEM CCA2 implicit rejection, Winternitz-Merkle MBOM signing, Mosca HNDL & cyber defense scaling |

---

## Standard Lab File Structure

Each `labs/phase_XX_<slug>/` package follows the same modular layout:

- `__init__.py` — Public simulation classes, configurations, and metrics.
- `sim.py` — Pure-Python 3.12 simulation models, solvers, and mitigation logic.
- `__main__.py` — CLI entry point (`python3 -m labs.phase_XX_...`) printing crisp ASCII comparison tables.
- `test_lab.py` — Deterministic `pytest` suite checking both failure regimes and mitigation recovery.
- `README.md` — Experimental hypothesis, math summary, run commands, and follow-up experiments.

---

## Optional External Stack Extensions (Not Required)

Once you have mastered the stdlib simulation and broken every assumption in `sim.py`, graduate your work onto real models and frontier tooling in a separate scratch environment:

- **Phase 1–2 (Goodhart & Model Organisms):** Replicate KL-regularized GRPO/DPO or shortcut-feature probing on small open-weights models using **PyTorch** and **TRL**; test whether synthetic backdoors persist across SFT/DPO.
- **Phase 3 (Mechanistic Interpretability):** Port your activation patching and sparse dictionary intuition to real transformer residual streams with **TransformerLens** and **SAELens**, always benchmarking SAE latents against supervised linear-probe baselines.
- **Phase 4–6 (Oversight, Agent Security & Control):** Build real LLM debate or control-protocol evaluations (trusted monitoring + defer-to-trusted) on coding tasks using **Inspect AI** (`inspect_ai`) and isolated Docker sandboxes.
- **Phase 7–10 (Evals, Multi-Agent & Safety Cases):** Implement statistically rigorous clustered bootstrap evals, multi-agent collusion games over local API endpoints, and machine-checkable safety-case specifications integrated into CI/CD deployment gates.

See [Study Tracks](../guides/STUDY_TRACKS.md) and [Action Plans](../guides/ACTION_PLANS.md) to turn these extensions into portfolio-grade open-source projects.
