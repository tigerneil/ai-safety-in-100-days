# Phase 10: Safety Cases, Frontier Governance & Your 100-Day Launchpad (Days 91–100)

> **Navigation:** [← Phase 9 Lab / Day 90](../phase-09-futuristic-alignment-and-automated-research/day-090.md) | [Course Home](../../README.md) | [Complete Syllabus](../../SYLLABUS.md) | [Phase 10 Lab](../../labs/phase_10_safety_cases/README.md) | [Action Plans](../../guides/ACTION_PLANS.md)

## Why Phase 10 Exists

Technical safety mechanisms in isolation—an evaluation benchmark, a sparse probe, a control protocol, an unlearning patch, a container sandbox—do not establish that an autonomous AI system is safe to deploy. High-consequence engineering disciplines (aviation, nuclear power, medical devices) bridge the gap between scattered tests and deployment authorization through **structured safety cases**, binding escalation gates, adversarial institutional checks, and rigorous engineering taste.

Phase 10 closes the 100-day arc by fusing every technical pillar from Phases 1–9 into two concrete outcomes:
1. **Institutional & Argumentative Rigor (Days 91–95):** Constructing machine-auditable Claims–Arguments–Evidence (CAE) safety cases, dissecting loopholes in Responsible Scaling Policies (RSPs) and Frontier Safety Frameworks, evaluating what compute governance can and cannot physically verify, designing incident-response and liability loops, and sustaining technical integrity inside frontier capability races.
2. **Research Taste, Capstone Execution & Career Launch (Days 96–100):** Sharpening problem selection via Value of Information (VoI), scoping a falsifiable 2-week minimal experiment or open-source contribution, writing and red-teaming an end-to-end safety case for a frontier autonomous coding agent, and verifying your argument programmatically in the [Phase 10 Live Safety Case Lab](../../labs/phase_10_safety_cases/README.md).

## Phase 10 Curriculum Map

| Day | Title | Core Focus | Primary Track Fit |
| --- | --- | --- | --- |
| **91** | [Structured Safety Cases — Turning Scattered Evals and Proofs Into Auditable Claims-Arguments-Evidence](./day-091.md) | GSN / CAE DAGs, `ALL` vs. `ANY` logic, defeaters, freshness TTLs | All Tracks (Core) |
| **92** | [Responsible Scaling Policies (RSPs), Preparedness & Frontier Safety Frameworks — Anatomy and Loopholes](./day-092.md) | Thresholds, elicitation loopholes, post-finetune drift, binding pauses | Governance, Eval, Control |
| **93** | [Compute Governance, Export Controls & International Verification Treaties — What Is Technically Enforceable?](./day-093.md) | Hardware metering, FlexHEG, workload verification, smuggling limits | Governance, Security |
| **94** | [Incident Response, Whistleblower Protections & Liability — Institutional Feedback Loops That Actually Bite](./day-094.md) | Near-miss telemetry, ASRS-style reporting, tort/audit escalation | Governance, Engineering |
| **95** | [Safety Culture Inside Frontier Labs — Navigating Capability Races Without Becoming Window Dressing](./day-095.md) | Normalization of deviance, veto structures, pre-registration | All Tracks |
| **96** | [Developing World-Class Research Taste — Problem Selection, Information Value, and Avoiding Cargo-Cult Safety](./day-096.md) | VoI forks, strong baselines, kill criteria, model-organism discipline | Research, Engineering |
| **97** | [From Learner to Contributor — Scoping a Killer 2-Week Minimal Experiment or Open-Source Safety Tool](./day-097.md) | Inspect/Control/CaMeL contributions, 14-day shipping blueprint | Engineering, Research |
| **98** | [Capstone Design Day — Writing an End-to-End Safety Case for a Frontier Autonomous Coding Agent](./day-098.md) | Full GSN architecture: CaMeL + Control + Elicited Evals + Telemetry | All Tracks (Capstone) |
| **99** | [Red-Teaming Your Own Capstone — Adversarial Stress-Testing, Critique, and Revision](./day-099.md) | Rebutting/undercutting defeaters, collusion & drift audits | All Tracks (Capstone) |
| **100** | [Day 100 & Beyond — Your 12-Month Action Plan, Research Agenda, and Live Safety Case Lab](./day-100.md) | Executable safety-case lab walkthrough + 12-month launch roadmap | All Tracks (Launchpad) |

## Companion Pure-Python Lab

The [Phase 10 Safety Cases Lab](../../labs/phase_10_safety_cases/README.md) turns Day 91–99 theory into executable Python 3.12 stdlib verification (`labs/phase_10_safety_cases/`):
- Models `ClaimNode` (`ALL` / `ANY`), `EvidenceArtifact` (measured score, threshold, confidence/sample floors, TTL freshness, revision drift, elicitation tags), and `Defeater` (open vs. mitigated counterarguments with mitigation evidence verification).
- Compares a broken **Safety Theater** case (`CASE-THEATER-001`), a **Post-Finetuning Drift** failure (`CASE-DRIFT-003`), and a passing **Hardened Defense-in-Depth** safety case (`CASE-HARDENED-002`) for an autonomous coding agent.

Run the lab CLI, tests, and linter from the repository root:

```bash
python3 -m labs.phase_10_safety_cases
pytest labs/phase_10_safety_cases -q
ruff check labs/phase_10_safety_cases
```

## Phase Completion Checklist

- [ ] You can convert an informal "this model looks safe" deployment rationale into a formal GSN DAG with explicit `ALL`/`ANY` gates, freshness TTLs, and falsifying defeaters.
- [ ] You can audit an RSP/FSF commitment for elicitation loopholes, post-RL drift, and non-binding escape hatches.
- [ ] You have written and adversarially red-teamed an end-to-end safety case for a frontier autonomous coding agent ([Day 98](./day-098.md)–[Day 99](./day-099.md)).
- [ ] You have verified all scenarios in `labs/phase_10_safety_cases/` and locked in a 12-month research or engineering execution plan ([Day 100](./day-100.md), [Action Plans](../../guides/ACTION_PLANS.md)).
