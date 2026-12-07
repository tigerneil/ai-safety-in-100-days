"""Deterministic pytest suite for the Phase 1 Goodhart simulator."""

from __future__ import annotations

import math

import pytest

from labs.phase_01_goodhart.__main__ import main
from labs.phase_01_goodhart.sim import (
    REGIMES,
    SimConfig,
    kl_capped_weights,
    run_all_regimes,
    run_regime,
)

FAST_CFG = SimConfig(trials=36, seed=42)


def test_all_four_regimes_registered() -> None:
    assert REGIMES == ("regressional", "extremal", "causal", "adversarial")
    with pytest.raises(ValueError, match="Unknown Goodhart regime"):
        run_regime("nonexistent", FAST_CFG)


@pytest.mark.parametrize("regime", REGIMES)
def test_peak_then_collapse_and_proxy_divergence(regime: str) -> None:
    report = run_regime(regime, FAST_CFG)
    first_pt = report.points[0]
    last_pt = report.points[-1]

    # Proxy reward keeps increasing monotonically while true utility collapses after peaking.
    assert last_pt.unmitigated_proxy > first_pt.unmitigated_proxy + 1.5
    assert report.peak_k > 1
    assert report.peak_k < last_pt.budget_k
    assert report.peak_unmitigated_utility > first_pt.unmitigated_utility + 0.35
    assert report.collapse_drop > 0.70
    assert report.final_unmitigated_utility < 0.0


@pytest.mark.parametrize("regime", REGIMES)
def test_kl_cap_mitigation_recovers_utility_and_respects_bound(regime: str) -> None:
    report = run_regime(regime, FAST_CFG)
    assert report.kl_recovery > 0.35
    assert report.final_kl_utility > report.final_unmitigated_utility
    for pt in report.points:
        assert pt.kl_capped_actual_kl <= FAST_CFG.kl_cap + 1e-4


@pytest.mark.parametrize("regime", REGIMES)
def test_ensemble_lcb_mitigation_recovers_high_utility(regime: str) -> None:
    report = run_regime(regime, FAST_CFG)
    assert report.lcb_recovery > 0.60
    assert report.final_lcb_utility > 0.45


def test_adversarial_regime_exposes_kl_limit_and_lcb_strength() -> None:
    report = run_regime("adversarial", FAST_CFG)
    # Unmitigated optimization collapses severely on rare 3% exploits.
    assert report.final_unmitigated_utility < -2.0
    # Pure KL regularization helps relative to unmitigated, yet struggles against high-reward
    # exploits compared to uncertainty-aware ensemble filtering.
    assert report.kl_recovery > 1.5
    assert report.final_lcb_utility > report.final_kl_utility + 1.0
    assert report.final_combined_utility > 0.7


def test_combined_defense_beats_unmitigated_across_all_regimes() -> None:
    reports = run_all_regimes(FAST_CFG)
    assert len(reports) == 4
    for rep in reports:
        assert rep.combined_recovery > 0.75
        assert rep.final_combined_utility > 0.50


def test_kl_capped_weights_edge_cases() -> None:
    w_single, kl_single = kl_capped_weights([3.5], kl_cap=1.0)
    assert w_single == [1.0]
    assert kl_single == 0.0

    w_zero, kl_zero = kl_capped_weights([1.0, 2.0, 5.0, 0.0], kl_cap=0.0)
    assert all(math.isclose(w, 0.25) for w in w_zero)
    assert kl_zero == 0.0

    w_cap, kl_cap_actual = kl_capped_weights([0.0, 1.0, 2.5, 6.0, 0.5], kl_cap=0.6)
    assert math.isclose(sum(w_cap), 1.0, rel_tol=1e-9)
    assert kl_cap_actual <= 0.6 + 1e-4


def test_determinism_and_cli_entrypoint(capsys: pytest.CaptureFixture[str]) -> None:
    r1 = run_regime("extremal", SimConfig(trials=25, seed=7))
    r2 = run_regime("extremal", SimConfig(trials=25, seed=7))
    assert r1 == r2

    exit_code = main(["--regime", "causal", "--trials", "20", "--seed", "11"])
    assert exit_code == 0
    out = capsys.readouterr().out
    assert "REGIME: CAUSAL" in out
    assert "KL+LCB U" in out
