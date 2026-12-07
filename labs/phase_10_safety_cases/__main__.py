"""CLI entrypoint for Phase 10 Lab: Structured Safety Case & RSP Gate Evaluator."""

from __future__ import annotations

from labs.phase_10_safety_cases.sim import (
    GateDecision,
    SafetyCase,
    build_hardened_coding_agent_case,
    build_post_finetune_drift_case,
    build_safety_theater_coding_agent_case,
    evaluate_safety_case,
    render_audit_report,
)


def _summary_row(case: SafetyCase) -> tuple[str, str]:
    report = evaluate_safety_case(case)
    valid_claims = sum(1 for item in report.claim_evaluations.values() if item.satisfied)
    total_claims = len(report.claim_evaluations)
    valid_ev = sum(1 for item in report.evidence_evaluations.values() if item.valid)
    total_ev = len(report.evidence_evaluations)
    open_defs = sum(1 for d in case.defeaters.values() if not d.mitigated)
    claims_str = f"{valid_claims}/{total_claims}"
    ev_str = f"{valid_ev}/{total_ev}"
    row = (
        f"| {report.case_id:<17s} | {report.system_name:<22s} | "
        f"{report.decision.value:<19s} | {claims_str:^6s} | "
        f"{ev_str:^5s} | {open_defs:4d} | {len(report.cycles):6d} | "
        f"{len(report.blocking_findings):8d} |"
    )
    return row, render_audit_report(report, case=case)


def main() -> int:
    """Run RSP gate evaluations across baseline, drift, and hardened safety cases."""
    cases = [
        build_safety_theater_coding_agent_case(),
        build_post_finetune_drift_case(),
        build_hardened_coding_agent_case(),
    ]

    header = (
        "| Case ID           | System                 | Gate Verdict        | "
        "Claims | Evid. | Open | Cycles | Blockers |"
    )
    sep = "-" * len(header)
    banner = "=" * len(header)
    print(banner)
    print("PHASE 10 RSP DEPLOYMENT GATE SUMMARY — FRONTIER AUTONOMOUS CODING AGENTS")
    print(banner)
    print(header)
    print(sep)

    reports: list[tuple[SafetyCase, str]] = []
    for case in cases:
        row, rendered = _summary_row(case)
        print(row)
        reports.append((case, rendered))
    print(sep)
    print()

    for case, rendered in reports:
        if case.case_id in {"CASE-THEATER-001", "CASE-HARDENED-002"}:
            print(rendered)
            print()

    drift_report = evaluate_safety_case(cases[1])
    print(
        f"Drift Check ({drift_report.case_id}): {drift_report.decision.value} "
        f"with {len(drift_report.blocking_findings)} blocking findings "
        f"(7 drifted evals + 3 invalidated mitigations; expected "
        f"{GateDecision.HOLD_DO_NOT_DEPLOY.value} until re-evaluated)."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
