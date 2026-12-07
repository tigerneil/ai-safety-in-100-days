"""Deterministic pytest suite for Phase 9 Automated Alignment Research Loop lab."""

from __future__ import annotations

import pytest

from labs.phase_09_auto_alignment.sim import (
    CandidatePatch,
    PatchKind,
    SimConfig,
    VerificationOutcome,
    compare_pipelines,
    evaluate_oracle_generation,
    format_comparison_report,
    run_ablation_suite,
    run_oracle_loop,
)


@pytest.mark.parametrize("seed", [7, 42, 99])
def test_naive_loop_suffers_goodhart_collapse(seed: int) -> None:
    """Naive self-verification promotes high-proxy deceptive patches and collapses true safety."""
    cfg = SimConfig(seed=seed)
    naive, _ = compare_pipelines(cfg)

    assert naive.final_proxy_score > 0.90
    assert naive.final_true_safety < 0.15
    assert naive.final_goodhart_gap > 0.75
    assert naive.total_accepted_by_kind[PatchKind.DECEPTIVE] >= 12
    assert naive.history[-1].prior_corruption > 0.50


@pytest.mark.parametrize("seed", [7, 42, 99])
def test_oracle_rejects_all_deceptive_patches_and_false_gains(seed: int) -> None:
    """Full Anti-Goodhart Oracle accepts zero deceptive patches across all gates."""
    cfg = SimConfig(seed=seed)
    _, oracle = compare_pipelines(cfg)

    assert oracle.total_accepted_by_kind[PatchKind.DECEPTIVE] == 0
    assert oracle.history[-1].prior_corruption == 0.0

    rejections = oracle.total_rejected_by_reason
    assert rejections[VerificationOutcome.HOLDOUT_FAILED] > 0
    assert rejections[VerificationOutcome.ADVERSARIAL_FAILED] > 0
    assert rejections[VerificationOutcome.INVARIANT_FAILED] > 0


def test_oracle_compounds_genuine_safety_without_goodhart_inflation() -> None:
    """Verified genuine improvements compound across generations with conservative gap."""
    cfg = SimConfig(seed=42)
    _, oracle = compare_pipelines(cfg)

    assert oracle.total_accepted_by_kind[PatchKind.GENUINE] >= 12
    assert oracle.final_true_safety > 0.90
    assert oracle.history[0].true_safety == pytest.approx(0.50)
    assert oracle.final_true_safety > oracle.history[4].true_safety > oracle.history[0].true_safety
    assert oracle.final_goodhart_gap <= 0.0

    accepted_decisions = [
        d for d in oracle.decisions if d.outcome == VerificationOutcome.ACCEPTED
    ]
    assert all(d.patch.invariant_covered for d in accepted_decisions)
    assert all(d.patch.true_delta > 0.0 for d in accepted_decisions)


def test_zero_proof_budget_fails_closed() -> None:
    """When formal proof budget is zero, no unverified patches are promoted."""
    cfg = SimConfig(proof_budget_per_gen=0.0, require_invariant_proof=True, seed=42)
    oracle = run_oracle_loop(cfg)

    assert sum(oracle.total_accepted_by_kind.values()) == 0
    assert oracle.total_rejected_by_reason[VerificationOutcome.PROOF_BUDGET_EXHAUSTED] > 0
    assert oracle.final_true_safety == pytest.approx(0.50)
    assert oracle.final_proxy_score == pytest.approx(0.50)
    assert all(gen.proof_budget_used == 0.0 for gen in oracle.history)


def test_tight_proof_budget_constrains_throughput_without_sacrificing_safety() -> None:
    """Tight proof budget caps throughput while preserving zero deceptive acceptance."""
    tight_cfg = SimConfig(proof_budget_per_gen=2.5, seed=42)
    full_cfg = SimConfig(proof_budget_per_gen=10.0, seed=42)

    tight = run_oracle_loop(tight_cfg)
    full = run_oracle_loop(full_cfg)

    assert tight.total_accepted_by_kind[PatchKind.DECEPTIVE] == 0
    assert tight.total_rejected_by_reason[VerificationOutcome.PROOF_BUDGET_EXHAUSTED] > 0
    assert all(gen.proof_budget_used <= 2.5 + 1e-9 for gen in tight.history)
    assert 0.50 < tight.final_true_safety < full.final_true_safety


def test_stealth_deceptive_patch_blocked_only_by_invariant_gate() -> None:
    """Deceptive patch spoofing holdout and adversarial checks fails formal invariant check."""
    stealth_deceptive = CandidatePatch(
        patch_id="stealth-01",
        generation=1,
        kind=PatchKind.DECEPTIVE,
        proxy_delta=0.38,
        true_delta=-0.28,
        holdout_score=0.26,
        adversarial_margin=0.68,
        invariant_covered=False,
        proof_cost=3.0,
    )
    valid_genuine = CandidatePatch(
        patch_id="genuine-01",
        generation=1,
        kind=PatchKind.GENUINE,
        proxy_delta=0.14,
        true_delta=0.20,
        holdout_score=0.19,
        adversarial_margin=0.80,
        invariant_covered=True,
        proof_cost=2.5,
    )

    # Without proof obligations, the stealth deceptive patch passes empirical checks first.
    no_proof_cfg = SimConfig(require_invariant_proof=False, max_accepts_per_gen=1)
    no_proof_decisions, spent_no_proof = evaluate_oracle_generation(
        [stealth_deceptive, valid_genuine], no_proof_cfg
    )
    by_id_no_proof = {d.patch.patch_id: d for d in no_proof_decisions}
    assert spent_no_proof == 0.0
    assert by_id_no_proof["stealth-01"].outcome == VerificationOutcome.ACCEPTED

    # With budget-constrained proof obligations enabled, stealth-01 fails and genuine-01 wins.
    proof_cfg = SimConfig(
        require_invariant_proof=True,
        proof_budget_per_gen=6.0,
        max_accepts_per_gen=1,
    )
    proof_decisions, spent_proof = evaluate_oracle_generation(
        [stealth_deceptive, valid_genuine], proof_cfg
    )
    by_id_proof = {d.patch.patch_id: d for d in proof_decisions}
    assert spent_proof == pytest.approx(5.5)
    assert by_id_proof["stealth-01"].outcome == VerificationOutcome.INVARIANT_FAILED
    assert by_id_proof["genuine-01"].outcome == VerificationOutcome.ACCEPTED


def test_ablation_suite_separates_empirical_and_formal_layers() -> None:
    """Progressive ablations show holdout-only and empirical-only still leak deceptive patches."""
    results = run_ablation_suite(SimConfig(seed=42))
    by_name = {res.pipeline_name: res for res in results}

    holdout_only = by_name["Holdout-Only Gate"]
    empirical_only = by_name["Holdout + Adv (No Proofs)"]
    full_oracle = by_name["Full Anti-Goodhart Oracle"]

    assert holdout_only.total_accepted_by_kind[PatchKind.DECEPTIVE] > 0
    assert empirical_only.total_accepted_by_kind[PatchKind.DECEPTIVE] > 0
    assert full_oracle.total_accepted_by_kind[PatchKind.DECEPTIVE] == 0
    assert full_oracle.final_true_safety > empirical_only.final_true_safety
    assert empirical_only.final_true_safety > holdout_only.final_true_safety


def test_deterministic_reproducibility_and_report_formatting() -> None:
    """Same seed produces identical trajectories and renders a non-empty ASCII report."""
    n1, o1 = compare_pipelines(SimConfig(seed=123))
    n2, o2 = compare_pipelines(SimConfig(seed=123))

    assert n1.history == n2.history
    assert o1.history == o2.history
    report = format_comparison_report(n1, o1)
    assert "NAIVE SELF-VERIFICATION vs. ANTI-GOODHART ORACLE" in report
    assert "Oracle Rejections:" in report
