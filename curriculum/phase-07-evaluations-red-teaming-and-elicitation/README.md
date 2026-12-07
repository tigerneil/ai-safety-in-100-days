# Phase 7: Evaluations, Elicitation & Frontier Risk Assessment (Days 61–70)

> **Goal:** Replace naive leaderboard percentages and "we tested the chat API and it refused" theater with an adversarial, statistically rigorous science of dangerous capability elicitation, sandbagging detection, counterfactual uplift measurement, and auditable verification infrastructure.

Every Responsible Scaling Policy (RSP), Preparedness Framework, and Frontier Safety Framework ultimately rests on a single load-bearing question: **can we actually measure whether a frontier AI system has crossed a dangerous capability or propensity threshold before we deploy it?** Phase 7 dissects every way that measurement breaks—and shows how to engineer evaluations that survive adversarial models, weak elicitation, correlated benchmark items, and institutional conflicts of interest.

---

## Phase 7 Curriculum Map

| Day | Title | Core Focus | Lab / Artifact |
| :--- | :--- | :--- | :--- |
| [Day 61](./day-061.md) | The Crisis in AI Benchmarking — Saturation, Contamination, Construct Validity, and Goodharted Leaderboards | Why public scores collapse as truth signals under optimization pressure | Benchmark fragility audit |
| [Day 62](./day-062.md) | Designing Dangerous Capability Evaluations — Cyber, CBRN, Persuasion, and Autonomous Replication | Threat-model-driven upper-bound evals across Cybench, bio/chem, persuasion, and METR ARA | 5-milestone rubric design |
| [Day 63](./day-063.md) | Capability Elicitation — Scaffolding, Fine-Tuning, and Avoiding False Negatives in Safety Testing | Compute-equivalent gain, refusal ablation, `pass@k`, and agentic scaffolding | Elicitation parity drill |
| [Day 64](./day-064.md) | Statistical Rigor in Evals — Variance, Clustering, Power Analysis, and Resisting Cherry-Picking | Wilson intervals, Miller (2024) cluster-robust SEs, DEFF, and paired cluster bootstrap | Cluster power calculator |
| [Day 65](./day-065.md) | Sandbagging & Evaluation Awareness — Detecting Models That Underperform on Purpose | Strategic underperformance, eval awareness, framing traps, and Tice noise injection | Noise sweep dissection |
| [Day 66](./day-066.md) | Model-Graded & Agentic Evals — Building Reproducible Harnesses (Inspect-Style Engineering) | UK AISI `Inspect` architecture, sandbox isolation, and Rogan-Gladen judge calibration | Calibrated scorer drill |
| [Day 67](./day-067.md) | Human Uplift Studies & Counterfactual Risk Measurement — Separating AI Risk From Search-Engine Baselines | Marginal counterfactual uplift RCTs, infohazard compartmentalization, kill-chain analysis | RCT protocol design |
| [Day 68](./day-068.md) | Post-Deployment Monitoring, Telemetry & Anomaly Detection in Live Agent Fleets | Privacy-preserving fleet clustering (Clio), streaming CUSUM drift alerts, eval feedback | Streaming CUSUM detector |
| [Day 69](./day-069.md) | Third-Party Audits, AISI Standards & Independent Verification Infrastructure | Black-box insufficiency (Casper et al.), structured/white-box enclaves, audit SLAs | Audit access spec |
| [Day 70](./day-070.md) | Phase 7 Capstone Lab — Dangerous Capability Eval Harness & Sandbagging Detector | Running & stress-testing `labs/phase_07_evals_sandbagging/` end-to-end | [`phase_07_evals_sandbagging`](../../labs/phase_07_evals_sandbagging/README.md) |

---

## Phase 7 Companion Lab

Phase 7 culminates in [`labs/phase_07_evals_sandbagging/`](../../labs/phase_07_evals_sandbagging/README.md), a pure Python 3.12 standard-library Inspect-style evaluation engine and sandbagging audit suite. It demonstrates side-by-side how correlated task clusters inflate standard errors (`DEFF > 1.5`), how `ZeroShotSolver` triggers a false-negative safety pass that `ScaffoldedSolver` catches (`53.3% -> 80.8%`), and how Tice-style parameter/activation noise sweeps detect both evaluation-aware and password-locked sandbaggers (`+44.2%` jump at $\sigma = 0.55$) without false-flagging honestly weak or honestly strong models.

```bash
python3 -m labs.phase_07_evals_sandbagging
pytest labs/phase_07_evals_sandbagging -q
ruff check labs/phase_07_evals_sandbagging
```

---

## Phase 7 Mastery Checklist

Before advancing to Phase 8, verify that you can:

1. **Expose statistical illusions:** Compute cluster-robust standard errors and design effects ($\text{DEFF}$) by hand or in Python, and explain why treating 120 sub-questions across 24 scenarios as independent trials creates fake statistical significance.
2. **Prevent false-negative safety passes:** Design an elicitation protocol (helpful-only fine-tuning + CoT/tool scaffolding + `pass@k` budgets) that bounds latent adversary-accessible capability rather than measuring polite refusal behavior.
3. **Hunt for sandbagging without trusting prompts:** Distinguish an honestly weak model from an evaluation-aware or password-locked sandbagger using noise-perturbation trajectories alongside framing and trigger probes.
4. **Scope credible audits:** Specify why black-box API access cannot falsify sandbagging or unelicited latent risks, and design counterfactual uplift and post-deployment telemetry loops that catch what pre-deployment tests miss.

---

**Navigation:** [← Course Home](../../README.md) | [Full 100-Day Syllabus](../../SYLLABUS.md) | [Study Tracks](../../guides/STUDY_TRACKS.md) | [Glossary](../../guides/GLOSSARY.md) | [Start Day 61 →](./day-061.md)
