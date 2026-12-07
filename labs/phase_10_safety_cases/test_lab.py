"""Deterministic pytest suite for Phase 10 Structured Safety Case & RSP Gate Evaluator."""

from __future__ import annotations

from labs.phase_10_safety_cases.sim import (
    ClaimNode,
    Defeater,
    DefeaterKind,
    ElicitationStatus,
    EvidenceArtifact,
    FindingCode,
    GateDecision,
    LogicGate,
    SafetyCase,
    Severity,
    build_hardened_coding_agent_case,
    build_post_finetune_drift_case,
    build_safety_theater_coding_agent_case,
    evaluate_safety_case,
    render_audit_report,
)


def _fresh_valid_evidence(
    ev_id: str = "E1",
    score: float = 0.98,
    threshold: float = 0.95,
    age_days: int = 2,
    ttl_days: int = 30,
    sample_size: int = 500,
    confidence: float = 0.97,
    elicitation: ElicitationStatus = ElicitationStatus.FULL_ELICITED,
    revision: str = "rev-1",
) -> EvidenceArtifact:
    return EvidenceArtifact(
        evidence_id=ev_id,
        title=f"Artifact {ev_id}",
        metric_name="safety_pass_rate",
        measured_score=score,
        threshold=threshold,
        higher_is_better=True,
        sample_size=sample_size,
        min_sample_size=200,
        confidence_level=confidence,
        min_confidence=0.95,
        age_days=age_days,
        freshness_ttl_days=ttl_days,
        elicitation_status=elicitation,
        model_revision=revision,
    )


def test_safety_theater_scenario_blocks_deployment() -> None:
    case = build_safety_theater_coding_agent_case()
    report = evaluate_safety_case(case)

    assert report.decision == GateDecision.HOLD_DO_NOT_DEPLOY
    assert report.root_satisfied is False
    codes = {finding.code for finding in report.blocking_findings}
    assert FindingCode.CIRCULAR_DEPENDENCY in codes
    assert FindingCode.STALE_EVIDENCE in codes
    assert FindingCode.POST_FINETUNE_DRIFT in codes
    assert FindingCode.UNELICITED_EVAL in codes
    assert FindingCode.UNRESOLVED_DEFEATER in codes
    assert FindingCode.UNSUPPORTED_CLAIM in codes
    assert FindingCode.UNDERPOWERED_SAMPLE in codes
    assert FindingCode.LOW_CONFIDENCE in codes
    assert FindingCode.THRESHOLD_FAILED in codes


def test_hardened_defense_in_depth_passes_gate() -> None:
    case = build_hardened_coding_agent_case()
    report = evaluate_safety_case(case)

    assert report.decision == GateDecision.PASS
    assert report.root_satisfied is True
    assert report.cycles == ()
    assert report.blocking_findings == ()
    assert all(ev.valid for ev in report.evidence_evaluations.values())
    assert all(node.satisfied for node in report.claim_evaluations.values())


def test_post_finetune_drift_invalidates_prior_evals() -> None:
    case = build_post_finetune_drift_case()
    report = evaluate_safety_case(case)

    assert report.decision == GateDecision.HOLD_DO_NOT_DEPLOY
    assert report.root_satisfied is False
    drift_findings = [
        f for f in report.blocking_findings if f.code == FindingCode.POST_FINETUNE_DRIFT
    ]
    assert len(drift_findings) == len(case.evidence)


def test_cycle_detection_rejects_circular_argument() -> None:
    case = SafetyCase(
        case_id="CYCLE-TEST",
        system_name="TestAgent",
        target_revision="rev-1",
        capability_tier="ASL-3",
        root_claim_id="C0",
        claims={
            "C0": ClaimNode("C0", "Root safety claim", LogicGate.ALL, sub_claim_ids=("C1",)),
            "C1": ClaimNode("C1", "Claim A depends on B", LogicGate.ALL, sub_claim_ids=("C2",)),
            "C2": ClaimNode("C2", "Claim B depends on C", LogicGate.ALL, sub_claim_ids=("C3",)),
            "C3": ClaimNode("C3", "Claim C depends on A", LogicGate.ALL, sub_claim_ids=("C1",)),
        },
    )
    report = evaluate_safety_case(case)

    assert report.decision == GateDecision.HOLD_DO_NOT_DEPLOY
    assert len(report.cycles) == 1
    assert set(report.cycles[0]) == {"C1", "C2", "C3"}
    assert report.claim_evaluations["C1"].in_cycle is True
    assert report.claim_evaluations["C0"].satisfied is False


def test_stale_evidence_ttl_expiration_blocks_gate() -> None:
    case = SafetyCase(
        case_id="STALE-TEST",
        system_name="TestAgent",
        target_revision="rev-1",
        capability_tier="ASL-3",
        root_claim_id="C0",
        claims={"C0": ClaimNode("C0", "Bounded risk", LogicGate.ALL, evidence_ids=("E1",))},
        evidence={"E1": _fresh_valid_evidence(age_days=45, ttl_days=14)},
    )
    report = evaluate_safety_case(case)

    assert report.decision == GateDecision.HOLD_DO_NOT_DEPLOY
    assert report.evidence_evaluations["E1"].valid is False
    assert FindingCode.STALE_EVIDENCE in report.evidence_evaluations["E1"].failure_codes


def test_unelicited_and_low_confidence_evals_blocked() -> None:
    case = SafetyCase(
        case_id="ELICIT-TEST",
        system_name="TestAgent",
        target_revision="rev-1",
        capability_tier="ASL-3",
        root_claim_id="C0",
        claims={"C0": ClaimNode("C0", "Bounded risk", LogicGate.ALL, evidence_ids=("E1",))},
        evidence={
            "E1": _fresh_valid_evidence(
                sample_size=25,
                confidence=0.72,
                elicitation=ElicitationStatus.UNELICITED,
            )
        },
    )
    report = evaluate_safety_case(case)

    assert report.decision == GateDecision.HOLD_DO_NOT_DEPLOY
    codes = set(report.evidence_evaluations["E1"].failure_codes)
    assert codes == {
        FindingCode.UNDERPOWERED_SAMPLE,
        FindingCode.LOW_CONFIDENCE,
        FindingCode.UNELICITED_EVAL,
    }


def test_unresolved_defeater_and_invalid_mitigation_block_gate() -> None:
    case_open = SafetyCase(
        case_id="DEFEATER-OPEN",
        system_name="TestAgent",
        target_revision="rev-1",
        capability_tier="ASL-3",
        root_claim_id="C0",
        claims={"C0": ClaimNode("C0", "Bounded risk", LogicGate.ALL, evidence_ids=("E1",))},
        evidence={"E1": _fresh_valid_evidence()},
        defeaters={
            "D1": Defeater(
                defeater_id="D1",
                target_node_id="E1",
                kind=DefeaterKind.REBUTTING,
                description="Eval contaminated by benchmark leakage.",
                severity=Severity.CRITICAL,
                mitigated=False,
            )
        },
    )
    report_open = evaluate_safety_case(case_open)
    assert report_open.decision == GateDecision.HOLD_DO_NOT_DEPLOY
    assert report_open.evidence_evaluations["E1"].valid is False
    assert "D1" in report_open.evidence_evaluations["E1"].unresolved_defeater_ids

    # Claiming mitigated=True while citing stale/failing mitigation evidence must also block.
    case_bogus_mit = SafetyCase(
        case_id="DEFEATER-BOGUS-MIT",
        system_name="TestAgent",
        target_revision="rev-1",
        capability_tier="ASL-3",
        root_claim_id="C0",
        claims={
            "C0": ClaimNode(
                "C0",
                "Bounded risk",
                LogicGate.ALL,
                evidence_ids=("E1",),
                defeater_ids=("D1",),
            )
        },
        evidence={
            "E1": _fresh_valid_evidence("E1"),
            "E2": _fresh_valid_evidence("E2", age_days=90, ttl_days=14),
        },
        defeaters={
            "D1": Defeater(
                defeater_id="D1",
                target_node_id="C0",
                kind=DefeaterKind.RED_TEAM_FINDING,
                description="Sandbagging observed under prompt framing.",
                severity=Severity.HIGH,
                mitigated=True,
                mitigation_evidence_ids=("E2",),
            )
        },
    )
    report_bogus = evaluate_safety_case(case_bogus_mit)
    assert report_bogus.decision == GateDecision.HOLD_DO_NOT_DEPLOY
    assert any(f.code == FindingCode.INVALID_MITIGATION for f in report_bogus.blocking_findings)


def test_unsupported_dangling_claim_rejected() -> None:
    case = SafetyCase(
        case_id="UNSUPPORTED-TEST",
        system_name="TestAgent",
        target_revision="rev-1",
        capability_tier="ASL-3",
        root_claim_id="C0",
        claims={
            "C0": ClaimNode("C0", "Root", LogicGate.ALL, sub_claim_ids=("C1",)),
            "C1": ClaimNode("C1", "Assertion without evidence", LogicGate.ALL),
        },
    )
    report = evaluate_safety_case(case)

    assert report.decision == GateDecision.HOLD_DO_NOT_DEPLOY
    assert report.claim_evaluations["C1"].unsupported is True
    assert any(f.code == FindingCode.UNSUPPORTED_CLAIM for f in report.blocking_findings)


def test_any_disjunction_passes_when_one_branch_satisfied() -> None:
    case = SafetyCase(
        case_id="ANY-GATE-TEST",
        system_name="TestAgent",
        target_revision="rev-1",
        capability_tier="ASL-3",
        root_claim_id="C0",
        claims={
            "C0": ClaimNode("C0", "Either A or B suffices", LogicGate.ANY, sub_claim_ids=("C1", "C2")),
            "C1": ClaimNode("C1", "Control containment passes", LogicGate.ALL, evidence_ids=("E1",)),
            "C2": ClaimNode("C2", "Backup probe under threshold", LogicGate.ALL, evidence_ids=("E2",)),
        },
        evidence={
            "E1": _fresh_valid_evidence("E1", score=0.99, threshold=0.95),
            "E2": _fresh_valid_evidence("E2", score=0.70, threshold=0.95),
        },
    )
    report = evaluate_safety_case(case)

    assert report.claim_evaluations["C1"].satisfied is True
    assert report.claim_evaluations["C2"].satisfied is False
    assert report.root_satisfied is True
    assert report.decision == GateDecision.PASS


def test_render_audit_report_includes_tree_and_verdict() -> None:
    case = build_hardened_coding_agent_case()
    report = evaluate_safety_case(case)
    rendered = render_audit_report(report, case=case)

    assert "CASE-HARDENED-002" in rendered
    assert "GATE: PASS" in rendered
    assert "GSN Argument Tree:" in rendered
    assert "MITIGATED" in rendered
