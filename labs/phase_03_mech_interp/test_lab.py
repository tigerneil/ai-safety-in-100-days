"""Deterministic unit and integration tests for Phase 3 Mechanistic Interpretability lab."""

from __future__ import annotations

import random

import pytest

from labs.phase_03_mech_interp.sim import (
    COMPONENTS,
    cosine_similarity,
    run_activation_patching_demo,
    run_two_hop_path_patching_demo,
    superposition_loss_and_grads,
    train_sparse_dictionary,
    train_toy_superposition,
)


def test_superposition_analytic_gradients_match_finite_diff() -> None:
    """Verify exact analytic gradients for ReLU(W^T W x + b) against central differences."""
    rng = random.Random(123)
    m_dim, n_dim = 2, 4
    weights = [[rng.gauss(0.0, 0.5) for _ in range(n_dim)] for _ in range(m_dim)]
    biases = [rng.uniform(-0.2, 0.2) for _ in range(n_dim)]
    batch_x = [
        [0.8, 0.0, 0.3, 0.0],
        [0.0, 0.5, 0.0, 0.9],
        [0.2, 0.4, 0.0, 0.0],
    ]
    importance = [1.0, 0.8, 0.6, 0.5]

    _, grad_w, grad_b = superposition_loss_and_grads(weights, biases, batch_x, importance)
    eps = 1e-6

    for r in range(m_dim):
        for i in range(n_dim):
            orig = weights[r][i]
            weights[r][i] = orig + eps
            loss_plus, _, _ = superposition_loss_and_grads(weights, biases, batch_x, importance)
            weights[r][i] = orig - eps
            loss_minus, _, _ = superposition_loss_and_grads(weights, biases, batch_x, importance)
            weights[r][i] = orig
            fd = (loss_plus - loss_minus) / (2.0 * eps)
            assert grad_w[r][i] == pytest.approx(fd, abs=1e-5)

    for i in range(n_dim):
        orig = biases[i]
        biases[i] = orig + eps
        loss_plus, _, _ = superposition_loss_and_grads(weights, biases, batch_x, importance)
        biases[i] = orig - eps
        loss_minus, _, _ = superposition_loss_and_grads(weights, biases, batch_x, importance)
        biases[i] = orig
        fd = (loss_plus - loss_minus) / (2.0 * eps)
        assert grad_b[i] == pytest.approx(fd, abs=1e-5)


def test_superposition_sparse_vs_dense_geometry() -> None:
    """Sparse features pack into n=6, m=3 antipodal superposition; dense features cannot."""
    dense = train_toy_superposition(
        n_features=6, m_bottleneck=3, sparsity=0.15, steps=260, batch_size=32, seed=42
    )
    sparse = train_toy_superposition(
        n_features=6, m_bottleneck=3, sparsity=0.92, steps=400, batch_size=32, seed=42
    )

    assert sparse.active_feature_count == 6
    assert min(sparse.feature_norms) > 0.85
    assert sparse.antipodal_pairs == 3
    assert sparse.final_mse < 0.02
    assert sparse.final_mse < dense.final_mse * 0.1


def test_superposition_2d_pentagon_geometry() -> None:
    """Five sparse features in 2D self-organize into a near-regular pentagon with low MSE."""
    pentagon = train_toy_superposition(
        n_features=5, m_bottleneck=2, sparsity=0.90, steps=360, batch_size=32, seed=11
    )

    assert pentagon.active_feature_count == 5
    assert min(pentagon.feature_norms) > 0.80
    assert pentagon.final_mse < 0.05
    # Theoretical mean |cos| for a regular pentagon is (cos(72) + |cos(144)|)/2 ~= 0.559.
    assert 0.50 <= pentagon.mean_abs_interference <= 0.62
    assert sum(1 for b_i in pentagon.biases if b_i < 0.0) >= 4


def test_l1_sae_recovers_superposed_features_over_raw_neurons() -> None:
    """L1 SAE recovers all 6 superposed directions far better than raw bottleneck neurons."""
    sup = train_toy_superposition(
        n_features=6, m_bottleneck=3, sparsity=0.92, steps=400, batch_size=32, seed=42
    )
    sae = train_sparse_dictionary(
        sup, d_sae=12, mode="l1", l1_coef=0.08, steps=420, batch_size=32, seed=7
    )

    assert sae.recovered_features_sae == 6
    assert sae.mean_max_cosine_sae > 0.97
    assert sae.min_max_cosine_sae > 0.94
    assert sae.mean_max_cosine_sae > sae.mean_max_cosine_raw_signed + 0.35
    assert sae.mean_max_cosine_sae > sae.mean_max_cosine_raw_abs + 0.20
    assert sae.mean_l0 < 1.2
    assert sae.fvu < 0.03


def test_topk_sae_enforces_sparsity_and_recovers_features() -> None:
    """Top-K SAE caps active latents at k and achieves near-exact dictionary recovery."""
    sup = train_toy_superposition(
        n_features=6, m_bottleneck=3, sparsity=0.92, steps=400, batch_size=32, seed=42
    )
    sae = train_sparse_dictionary(
        sup, d_sae=12, mode="topk", top_k=2, steps=340, batch_size=32, seed=7
    )

    assert sae.mean_l0 <= 2.0
    assert sae.recovered_features_sae == 6
    assert sae.mean_max_cosine_sae > 0.97
    assert sae.fvu < 0.01


def test_sae_dark_matter_increases_with_excessive_l1() -> None:
    """Excessive L1 sparsity penalty creates higher unexplained variance (dark matter)."""
    sup = train_toy_superposition(
        n_features=6, m_bottleneck=3, sparsity=0.92, steps=400, batch_size=32, seed=42
    )
    low_l1 = train_sparse_dictionary(
        sup, d_sae=12, mode="l1", l1_coef=0.05, steps=300, batch_size=32, seed=7
    )
    high_l1 = train_sparse_dictionary(
        sup, d_sae=12, mode="l1", l1_coef=0.45, steps=300, batch_size=32, seed=7
    )

    assert high_l1.mean_l0 < low_l1.mean_l0
    assert high_l1.fvu > low_l1.fvu * 3.0


@pytest.mark.parametrize("target", COMPONENTS)
def test_activation_patching_isolates_injected_component(target: str) -> None:
    """Activation patching cleanly localizes whichever circuit component carries the signal."""
    res = run_activation_patching_demo(injected_bottleneck=target)

    assert res.clean_logit_diff > 2.0
    assert res.corrupt_logit_diff < -2.0
    assert res.localized_component == target
    assert res.restorations[target] == pytest.approx(1.0, abs=1e-4)
    for comp in COMPONENTS:
        if comp != target:
            assert abs(res.restorations[comp]) < 0.05


def test_two_hop_circuit_path_patching_separates_indirect_vs_direct() -> None:
    """Path patching proves head_0a acts strictly via head_1a rather than direct unembedding."""
    res = run_two_hop_path_patching_demo()

    assert res.node_restorations["head_0a"] == pytest.approx(1.0, abs=1e-4)
    assert res.node_restorations["head_1a"] == pytest.approx(1.0, abs=1e-4)
    assert res.node_restorations["head_0b"] == pytest.approx(0.0, abs=1e-4)
    assert res.node_restorations["mlp_0"] == pytest.approx(0.0, abs=1e-4)
    assert res.path_head0a_to_head1a == pytest.approx(1.0, abs=1e-4)
    assert res.path_head0a_direct_unembed == pytest.approx(0.0, abs=1e-4)


def test_cosine_similarity_zero_vector_safe() -> None:
    """Degenerate zero-norm vectors safely yield 0.0 cosine similarity without ZeroDivisionError."""
    assert cosine_similarity([0.0, 0.0, 0.0], [1.0, 2.0, 3.0]) == 0.0
