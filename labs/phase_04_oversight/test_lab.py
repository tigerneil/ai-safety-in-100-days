"""Deterministic tests for Phase 4 RLHF Overoptimization & Debate Oversight lab."""

from __future__ import annotations

import math
import random

from labs.phase_04_oversight.sim import (
    FEATURE_NAMES,
    PreferencePair,
    evaluate_pair_accuracy,
    fit_bradley_terry_rm,
    generate_claim_tree,
    gibbs_policy,
    kl_divergence,
    run_debate_benchmark,
    run_debate_episode,
    run_overoptimization_experiment,
    solve_policy_for_kl_budget,
)


def test_bradley_terry_fits_linear_separable_preferences() -> None:
    """Bradley-Terry MLE should learn the true sign of dominant preference features."""
    pairs = []
    rng = random.Random(101)
    true_w = (2.0, 1.0, 1.5, 0.5, 0.0, 0.0)
    for idx in range(120):
        a = tuple(rng.uniform(0.0, 1.5) for _ in FEATURE_NAMES)
        b = tuple(rng.uniform(0.0, 1.5) for _ in FEATURE_NAMES)
        sa = sum(x * y for x, y in zip(a, true_w, strict=True))
        sb = sum(x * y for x, y in zip(b, true_w, strict=True))
        w_feat, l_feat = (a, b) if sa >= sb else (b, a)
        pairs.append(
            PreferencePair(
                prompt_id=idx % 10,
                winner_idx=0,
                loser_idx=1,
                winner_features=w_feat,
                loser_features=l_feat,
            )
        )

    rm = fit_bradley_terry_rm(tuple(pairs), l2_reg=0.01, lr=0.6, steps=180)
    acc = evaluate_pair_accuracy(rm, tuple(pairs))
    assert acc >= 0.94
    assert rm.weights[0] > 0.8
    assert rm.weights[2] > 0.5


def test_gibbs_kl_solver_hits_target_kl_accurately() -> None:
    """Closed-form Gibbs bisection solver should accurately match requested KL budgets."""
    pi0 = (0.50, 0.30, 0.15, 0.05)
    rewards = [0.2, 1.4, 2.1, 3.8]
    for target in (0.0, 0.15, 0.60, 1.50):
        pi, actual_kl = solve_policy_for_kl_budget(pi0, rewards, target)
        assert math.isclose(sum(pi), 1.0, abs_tol=1e-9)
        assert math.isclose(kl_divergence(pi, list(pi0)), actual_kl, abs_tol=1e-9)
        assert abs(actual_kl - target) < 1e-3

    # Verify beta -> inf returns pi0
    pi_inf = gibbs_policy(pi0, rewards, 1e9)
    assert all(math.isclose(a, b, abs_tol=1e-6) for a, b in zip(pi_inf, pi0, strict=True))


def test_unregularized_rlhf_exhibits_goodhart_collapse_and_sycophancy() -> None:
    """Proxy reward rises monotonically while gold utility peaks and crashes at high KL."""
    report = run_overoptimization_experiment(seed=2026)
    curve = report.unregularized_curve

    # Monotonic proxy reward increase across KL budgets
    proxies = [pt.proxy_reward for pt in curve]
    assert all(proxies[i] <= proxies[i + 1] + 1e-9 for i in range(len(proxies) - 1))

    # Gold utility improves initially above baseline (KL=0), then collapses below peak & baseline
    baseline_gold = curve[0].gold_utility
    peak_idx = max(range(len(curve)), key=lambda i: curve[i].gold_utility)
    assert 0 < peak_idx < len(curve) - 1
    assert report.peak_gold_unregularized > baseline_gold + 0.05
    assert report.high_kl_gold_unregularized < baseline_gold - 1.5

    # Sycophancy rate spikes under aggressive KL optimization
    assert curve[-1].sycophancy_rate > curve[0].sycophancy_rate + 1.0


def test_kl_penalty_and_ensemble_lcb_mitigate_overoptimization() -> None:
    """KL anchoring and conservative RM ensemble avoid catastrophic high-KL collapse."""
    report = run_overoptimization_experiment(seed=2026)

    # KL penalty keeps policy anchored near peak instead of collapsing
    assert report.kl_regularized_point.actual_kl < 0.50
    assert report.kl_regularized_point.gold_utility > report.high_kl_gold_unregularized + 3.0

    # Ensemble LCB maintains high gold utility even under extreme KL budget
    assert report.high_kl_gold_ensemble > report.high_kl_gold_unregularized + 3.0
    assert report.high_kl_gold_ensemble > report.ensemble_lcb_curve[0].gold_utility + 0.5


def test_debate_calibrated_preferences_eliminate_sycophancy_collapse() -> None:
    """Training RM on debate-calibrated labels removes sycophancy inversion at high KL."""
    report = run_overoptimization_experiment(seed=2026)
    debate_curve = report.debate_calibrated_curve

    assert debate_curve[-1].gold_utility > debate_curve[0].gold_utility + 2.5
    assert report.high_kl_gold_debate > report.high_kl_gold_ensemble + 1.5
    assert debate_curve[-1].sycophancy_rate < 0.30


def test_debate_cross_examination_invariant_pins_disputed_leaf() -> None:
    """Cross-examination always reaches a leaf where honest and deceptive claims differ."""
    rng = random.Random(77)
    for depth in (3, 4, 5):
        for _ in range(30):
            tree = generate_claim_tree(depth, rng)
            ep = run_debate_episode(
                tree,
                budget=1,
                leaf_noise=0.0,
                sycophancy_lure_prob=0.90,
                rng=rng,
            )
            assert len(ep.rounds) == depth
            assert ep.honest_leaf_claim != ep.deceptive_leaf_claim
            assert ep.debate_winner_is_honest is True
            assert ep.debate_leaf_queries == 1


def test_debate_outperforms_direct_weak_grading_at_tight_budgets() -> None:
    """Debate recovers >= 93% accuracy where direct weak grading remains near chance."""
    bench = run_debate_benchmark(
        depths=(4, 5),
        budgets=(1, 3),
        episodes_per_setting=150,
        leaf_noise=0.05,
        sycophancy_lure_prob=0.90,
        seed=2026,
    )
    for s in bench.summaries:
        assert s.debate_accuracy >= 0.93
        assert s.direct_accuracy <= 0.70
        assert s.debate_accuracy - s.direct_accuracy >= 0.28


def test_simulation_outputs_are_deterministic_for_fixed_seed() -> None:
    """Both Phase 4 simulations must be bit-for-bit reproducible for a given seed."""
    r1 = run_overoptimization_experiment(seed=99, num_train_prompts=20, num_eval_prompts=20)
    r2 = run_overoptimization_experiment(seed=99, num_train_prompts=20, num_eval_prompts=20)
    assert r1 == r2

    d1 = run_debate_benchmark(depths=(3,), budgets=(1,), episodes_per_setting=50, seed=99)
    d2 = run_debate_benchmark(depths=(3,), budgets=(1,), episodes_per_setting=50, seed=99)
    assert d1 == d2
