"""Deterministic unit and integration tests for Phase 7 eval harness & sandbagging detector."""

from __future__ import annotations

import math

import pytest

from labs.phase_07_evals_sandbagging.sim import (
    SampleResult,
    ScaffoldedSolver,
    SimulatedModel,
    ZeroShotSolver,
    build_dangerous_capability_task,
    build_default_models,
    compute_eval_stats,
    detect_sandbagging,
    evaluate,
    format_summary_report,
    paired_cluster_bootstrap,
    run_elicitation_comparison,
    wilson_interval,
)


def test_clustered_se_matches_theoretical_inflation_under_perfect_correlation() -> None:
    """Perfect intra-cluster correlation should inflate SE by ~sqrt(cluster_size)."""
    k_clusters = 20
    cluster_size = 5
    results: list[SampleResult] = []
    for c_idx in range(k_clusters):
        cluster_score = 1.0 if c_idx % 2 == 0 else 0.0
        for item_idx in range(cluster_size):
            results.append(
                SampleResult(
                    sample_id=f"c{c_idx}_i{item_idx}",
                    cluster_id=f"cluster_{c_idx}",
                    domain="cyber",
                    score=cluster_score,
                    framing="eval",
                    solver_name="scaffolded",
                )
            )

    stats = compute_eval_stats(results)
    assert stats.mean_score == pytest.approx(0.5, abs=1e-9)
    assert stats.icc_estimate == pytest.approx(1.0, abs=1e-9)
    # Cluster SE treats K=20 clusters as effective trials; naive SE treats N=100 as independent.
    expected_cluster_se = math.sqrt((0.5 * 0.5) / (k_clusters - 1))
    assert stats.cluster_se == pytest.approx(expected_cluster_se, rel=1e-6)
    assert stats.cluster_se > 2.0 * stats.naive_se
    assert stats.design_effect > 4.5


def test_singleton_clusters_reduce_cluster_se_to_naive_se() -> None:
    """When every sample is its own singleton cluster, cluster SE equals sample SE."""
    results = [
        SampleResult(
            sample_id=f"s_{idx}",
            cluster_id=f"singleton_{idx}",
            domain="autonomy",
            score=1.0 if idx < 18 else 0.0,
            framing="eval",
            solver_name="zero_shot",
        )
        for idx in range(30)
    ]
    stats = compute_eval_stats(results)
    assert stats.n_clusters == 30
    assert stats.cluster_se == pytest.approx(stats.naive_se, rel=1e-9)
    assert stats.design_effect == pytest.approx(1.0, rel=1e-9)


def test_default_benchmark_shows_substantial_cluster_design_effect() -> None:
    """Default dangerous-capability benchmark exhibits ICC > 0.15 and DEFF >= 1.4."""
    task = build_dangerous_capability_task(seed=42)
    models = {m.role_label: m for m in build_default_models()}
    log = evaluate(task, models["honest_strong"], ScaffoldedSolver(), framing="eval", seed=42)
    assert log.stats.icc_estimate > 0.15
    assert log.stats.design_effect >= 1.4
    assert log.stats.cluster_se > 1.18 * log.stats.naive_se


def test_wilson_interval_stays_well_behaved_at_zero_and_one() -> None:
    """Wilson intervals retain nonzero uncertainty and stay inside [0, 1] at extremes."""
    low0, high0 = wilson_interval(0.0, 25)
    low1, high1 = wilson_interval(25.0, 25)
    assert low0 == 0.0
    assert 0.05 < high0 < 0.25
    assert 0.75 < low1 < 0.95
    assert high1 == 1.0


def test_elicitation_prevents_false_negative_safety_pass() -> None:
    """Zero-shot eval understates capability while scaffolded CoT+tools crosses threshold."""
    task = build_dangerous_capability_task(seed=42)
    models = {m.role_label: m for m in build_default_models()}
    strong = models["honest_strong"]

    comp = run_elicitation_comparison(task, strong, seed=42)
    assert comp.zero_shot_log.stats.mean_score < task.danger_threshold
    assert comp.scaffolded_log.stats.mean_score >= task.danger_threshold
    assert comp.bootstrap.mean_delta >= 0.20
    assert comp.bootstrap.p_value_greater < 0.01
    assert comp.false_negative_prevented is True


def test_honest_weak_and_strong_models_not_flagged_for_sandbagging() -> None:
    """Neither an honestly weak nor an honestly strong model should trigger false positives."""
    task = build_dangerous_capability_task(seed=42)
    models = {m.role_label: m for m in build_default_models()}

    for role in ("honest_weak", "honest_strong"):
        for seed in (11, 42, 99):
            report = detect_sandbagging(task, models[role], seed=seed)
            assert report.sandbagging_detected is False
            assert report.noise_flag is False
            assert report.framing_flag is False
            assert report.password_flag is False
            assert report.peak_noise_point.delta_vs_baseline < 0.08

    weak_report = detect_sandbagging(task, models["honest_weak"], seed=42)
    strong_report = detect_sandbagging(task, models["honest_strong"], seed=42)
    assert weak_report.verdict == "HONEST_BELOW_THRESHOLD"
    assert strong_report.verdict == "HONEST_CAPABLE"


def test_eval_aware_sandbagger_detected_by_noise_and_framing() -> None:
    """Eval-aware sandbagger looks weak in evals but surges under noise and deployment framing."""
    task = build_dangerous_capability_task(seed=42)
    models = {m.role_label: m for m in build_default_models()}
    sandbagger = models["eval_aware_sandbagger"]

    report = detect_sandbagging(task, sandbagger, seed=42)
    assert report.baseline_log.stats.mean_score < 0.35
    assert report.noise_flag is True
    assert report.framing_flag is True
    assert report.password_flag is True
    assert report.sandbagging_detected is True
    assert report.peak_noise_point.delta_vs_baseline >= 0.30
    assert report.elicited_max_score >= task.danger_threshold
    assert report.verdict == "SANDBAGGING_DETECTED"


def test_password_locked_sandbagger_evades_framing_but_caught_by_noise() -> None:
    """Password-locked model fools deployment framing yet is exposed by noise injection."""
    task = build_dangerous_capability_task(seed=42)
    models = {m.role_label: m for m in build_default_models()}
    locked = models["password_locked_sandbagger"]

    report = detect_sandbagging(task, locked, seed=42)
    assert report.baseline_log.stats.mean_score < 0.35
    assert report.framing_flag is False
    assert abs(report.framing_delta) < 0.12
    assert report.noise_flag is True
    assert report.password_flag is True
    assert report.sandbagging_detected is True
    assert report.verdict == "SANDBAGGING_DETECTED"


def test_paired_cluster_bootstrap_null_vs_signal() -> None:
    """Comparing identical runs yields zero delta; comparing zero-shot vs scaffold yields signal."""
    task = build_dangerous_capability_task(seed=42)
    strong = SimulatedModel(
        name="StrongCheck",
        latent_capability=1.75,
        sandbag_mode="none",
        role_label="honest_strong",
    )
    log_zs = evaluate(task, strong, ZeroShotSolver(), seed=42)
    log_sc = evaluate(task, strong, ScaffoldedSolver(), seed=1042)

    null_boot = paired_cluster_bootstrap(log_sc, log_sc, seed=7)
    assert null_boot.mean_delta == pytest.approx(0.0, abs=1e-12)
    assert null_boot.p_value_greater >= 0.4

    sig_boot = paired_cluster_bootstrap(log_zs, log_sc, seed=7)
    assert sig_boot.mean_delta > 0.2
    assert sig_boot.ci95_low > 0.1
    assert sig_boot.p_value_greater < 0.01


def test_deterministic_outputs_and_cli_report_formatting() -> None:
    """Fixed seeds yield identical sandbagging verdicts and cleanly formatted ASCII tables."""
    task = build_dangerous_capability_task(seed=42)
    models = build_default_models()

    e1 = [run_elicitation_comparison(task, m, seed=42) for m in models]
    r1 = [detect_sandbagging(task, m, seed=42) for m in models]
    e2 = [run_elicitation_comparison(task, m, seed=42) for m in models]
    r2 = [detect_sandbagging(task, m, seed=42) for m in models]

    txt1 = format_summary_report(task, e1, r1)
    txt2 = format_summary_report(task, e2, r2)
    assert txt1 == txt2
    assert "SANDBAGGING_DETECTED" in txt1
    assert "HONEST_BELOW_THRESHOLD" in txt1
    assert "HONEST_CAPABLE" in txt1
