# Phase 10 Lab — Structured Safety Cases (GSN DAG) & RSP Deployment Gate

Pure Python 3.12 standard-library lab implementing a machine-auditable **Claims–Arguments–Evidence** / **Goal Structuring Notation (GSN)** safety case DAG and a **Responsible Scaling Policy (RSP) deployment gate evaluator** for frontier autonomous coding agents.

Companion curriculum: [Phase 10 Overview](../../curriculum/phase-10-safety-cases-governance-and-capstone/README.md) · [Day 98](../../curriculum/phase-10-safety-cases-governance-and-capstone/day-098.md) · [Day 99](../../curriculum/phase-10-safety-cases-governance-and-capstone/day-099.md) · [Day 100](../../curriculum/phase-10-safety-cases-governance-and-capstone/day-100.md).

## What This Lab Models

A realistic frontier safety case is not prose in a PDF — it is a typed dependency graph where every top-level risk claim must bottom out in fresh, elicited, statistically powered empirical or architectural evidence and survive adversarial red-team defeaters:

- **`ClaimNode`**: Top-level goals and sub-claims linked by conjunctive (`LogicGate.ALL`) or disjunctive (`LogicGate.ANY`) aggregation rules.
- **`EvidenceArtifact`**: Quantitative evaluation or control benchmark tracking `measured_score`, `threshold` (`higher_is_better` supported in both directions), `sample_size >= min_sample_size`, `confidence_level >= min_confidence`, `age_days <= freshness_ttl_days`, `model_revision` drift against `target_revision`, and `elicitation_status` (`FULL_ELICITED` required).
- **`Defeater`**: Adversarial counterarguments (`REBUTTING`, `UNDERCUTTING`, `RED_TEAM_FINDING`, `ASSUMPTION_VIOLATION`) targeting claims or evidence artifacts. Unmitigated defeaters—or defeaters marked `mitigated=True` while citing invalid/stale mitigation artifacts—automatically block deployment.
- **Structural & Semantic Gate Checks (`evaluate_safety_case`)**:
  1. Missing reference detection across claims, evidence, and defeaters (`MISSING_REFERENCE`).
  2. Three-color DFS cycle detection across the argument graph (`CIRCULAR_DEPENDENCY`).
  3. Dangling / unsupported leaf claim detection (`UNSUPPORTED_CLAIM`).
  4. Evidence freshness TTL and post-finetuning revision drift detection (`STALE_EVIDENCE`, `POST_FINETUNE_DRIFT`).
  5. Unelicited evaluation and statistical power rejection (`UNELICITED_EVAL`, `UNDERPOWERED_SAMPLE`, `LOW_CONFIDENCE`, `THRESHOLD_FAILED`).
  6. Unresolved or falsely mitigated defeater blocking (`UNRESOLVED_DEFEATER`, `INVALID_MITIGATION`).

## Built-In Frontier Coding Agent Scenarios

1. **`CASE-THEATER-001` (`build_safety_theater_coding_agent_case`)**: Fails the RSP gate (`HOLD_DO_NOT_DEPLOY`) due to pre-RL stale & unelicited cyber evals, a circular untrusted-monitoring argument (`C2_1 -> C2_2 -> C2_1`), an unresolved steganographic collusion defeater (`D1`), a dangling telemetry claim (`C3`), and an underpowered sandbox smoke test (`n=12`).
2. **`CASE-DRIFT-003` (`build_post_finetune_drift_case`)**: Shows how a green safety case automatically flips to `HOLD_DO_NOT_DEPLOY` the moment an RL revision bump (`aegiscoder-4.4-post-rl`) invalidates prior capability and control measurements.
3. **`CASE-HARDENED-002` (`build_hardened_coding_agent_case`)**: Passes the RSP gate (`PASS`) by combining CaMeL capability isolation, AI Control (trusted monitoring + defer-to-trusted + resampling), fresh elicited cyber evals, chaos-tested incident SLAs, and mitigated defeaters backed by valid artifacts.

## Running the Lab

Run from the repository root (`ai-safety-in-100-days/`):

```bash
python3 -m labs.phase_10_safety_cases
pytest labs/phase_10_safety_cases -q
ruff check labs/phase_10_safety_cases
```

## Hacking & Extension Ideas

1. **Quantitative Risk Budgeting**: Extend `ClaimNode` with calibrated upper-bound failure probabilities `p_fail` and propagate union bounds across `ALL` branches and residual uncertainty across `ANY` fallbacks.
2. **Weighted Evidence Confidence Decay**: Replace binary TTL expiration with continuous confidence decay post-finetuning so older evals require progressively wider safety margins.
3. **JSON/YAML Schema Import**: Serialize your own Day 98 Capstone safety case into `SafetyCase` dataclasses and run `evaluate_safety_case` plus `render_audit_report` to audit your argument before Day 99 red-teaming.
