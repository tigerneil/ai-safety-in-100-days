"""CLI entrypoint for Phase 3 Mechanistic Interpretability & White-Box Transparency lab."""

from __future__ import annotations

import time

from labs.phase_03_mech_interp.sim import (
    COMPONENTS,
    run_activation_patching_demo,
    run_two_hop_path_patching_demo,
    train_sparse_dictionary,
    train_toy_superposition,
)


def _fmt_vec(vals: list[float], precision: int = 2) -> str:
    return "[" + ", ".join(f"{v:.{precision}f}" for v in vals) + "]"


def main() -> None:
    """Run all three coupled Phase 3 white-box demos and print summary tables."""
    t_start = time.perf_counter()

    print("=" * 78)
    print("PHASE 3 LAB: SUPERPOSITION, SPARSE DICTIONARY LEARNING & CAUSAL PATCHING")
    print("=" * 78)

    # 1. Toy Model of Superposition (dense vs. sparse phase transition + 2D pentagon)
    dense = train_toy_superposition(
        n_features=6, m_bottleneck=3, sparsity=0.15, steps=180, batch_size=32, seed=42
    )
    sparse_3d = train_toy_superposition(
        n_features=6, m_bottleneck=3, sparsity=0.92, steps=320, batch_size=32, seed=42
    )
    pentagon_2d = train_toy_superposition(
        n_features=5, m_bottleneck=2, sparsity=0.90, steps=280, batch_size=32, seed=11
    )

    print("\n[1] TOY MODEL OF SUPERPOSITION: ReLU(W^T W x + b)")
    print("-" * 78)
    print(
        f"{'Regime':<24} {'n->m':<7} {'S':>5} {'MSE':>9} "
        f"{'Active':>7} {'Mean|cos|':>10} {'Antipodal':>10}"
    )
    print("-" * 78)
    for label, res in (
        ("Dense (No Superpos.)", dense),
        ("Sparse 3D (6->3)", sparse_3d),
        ("Sparse 2D Pentagon", pentagon_2d),
    ):
        dims = f"{res.n_features}->{res.m_bottleneck}"
        active = f"{res.active_feature_count}/{res.n_features}"
        print(
            f"{label:<24} {dims:<7} {res.sparsity:>5.2f} {res.final_mse:>9.5f} "
            f"{active:>7} {res.mean_abs_interference:>10.3f} {res.antipodal_pairs:>10}"
        )
    print(f"3D Sparse Feature Norms : {_fmt_vec(sparse_3d.feature_norms)}")
    print(f"3D Sparse Feature Biases: {_fmt_vec(sparse_3d.biases)}")

    # 2. Sparse Autoencoder Dictionary Learning on h = W x
    sae_l1 = train_sparse_dictionary(
        sparse_3d, d_sae=12, mode="l1", l1_coef=0.08, steps=300, batch_size=32, seed=7
    )
    sae_topk = train_sparse_dictionary(
        sparse_3d, d_sae=12, mode="topk", top_k=2, steps=240, batch_size=32, seed=7
    )

    print("\n[2] SPARSE AUTOENCODER RECOVERY ON SUPERPOSED BOTTLENECK h = W x (6->3)")
    print("-" * 78)
    print(
        f"{'Method':<24} {'MeanCos':>8} {'MinCos':>8} {'Recov>=0.9':>11} "
        f"{'Mean L0':>8} {'Dead':>6} {'FVU':>8}"
    )
    print("-" * 78)
    print(
        f"{'Raw Bottleneck (Signed)':<24} "
        f"{sae_l1.mean_max_cosine_raw_signed:>8.4f} "
        f"{'--':>8} {sae_l1.recovered_features_raw_signed:>8}/6  "
        f"{float(sparse_3d.m_bottleneck):>8.2f} {'0':>6} {'0.0000':>8}"
    )
    print(
        f"{'Raw Bottleneck (|cos|)':<24} "
        f"{sae_l1.mean_max_cosine_raw_abs:>8.4f} "
        f"{'--':>8} {'--':>11} "
        f"{float(sparse_3d.m_bottleneck):>8.2f} {'0':>6} {'0.0000':>8}"
    )
    for label, sres in (("L1 SAE (d=12, l1=0.08)", sae_l1), ("Top-K SAE (d=12, k=2)", sae_topk)):
        print(
            f"{label:<24} {sres.mean_max_cosine_sae:>8.4f} {sres.min_max_cosine_sae:>8.4f} "
            f"{sres.recovered_features_sae:>8}/6  "
            f"{sres.mean_l0:>8.3f} {sres.dead_latents:>6} {sres.fvu:>8.4f}"
        )
    print(f"L1 SAE per-feature max cos: {_fmt_vec(sae_l1.per_feature_cosine_sae, 3)}")

    # 3. Activation Patching & Path Patching in 2-Layer Residual-Stream Circuit
    patch_head1a = run_activation_patching_demo("head_1a")
    patch_mlp0 = run_activation_patching_demo("mlp_0")
    two_hop = run_two_hop_path_patching_demo()

    print("\n[3] CAUSAL LOCALIZATION: ACTIVATION & PATH PATCHING (2-LAYER CIRCUIT)")
    print("-" * 78)
    print(
        f"{'Scenario':<26} {'head_0a':>9} {'head_0b':>9} {'mlp_0':>9} "
        f"{'head_1a':>9} {'Isolated':>11}"
    )
    print("-" * 78)
    for label, pres in (
        ("Injected: head_1a", patch_head1a),
        ("Injected: mlp_0", patch_mlp0),
    ):
        vals = [pres.restorations[c] for c in COMPONENTS]
        print(
            f"{label:<26} {vals[0]:>9.3f} {vals[1]:>9.3f} {vals[2]:>9.3f} "
            f"{vals[3]:>9.3f} {pres.localized_component:>11}"
        )
    hop_vals = [two_hop.node_restorations[c] for c in COMPONENTS]
    print(
        f"{'2-Hop (head_0a->head_1a)':<26} {hop_vals[0]:>9.3f} {hop_vals[1]:>9.3f} "
        f"{hop_vals[2]:>9.3f} {hop_vals[3]:>9.3f} {'2-hop chain':>11}"
    )
    print(
        f"Path Patching (2-Hop): head_0a -> head_1a = {two_hop.path_head0a_to_head1a:.3f} | "
        f"head_0a -> unembed (direct) = {two_hop.path_head0a_direct_unembed:.3f}"
    )

    elapsed = time.perf_counter() - t_start
    print("-" * 78)
    print(f"Completed all 3 white-box demos in {elapsed:.3f}s (pure Python 3.12 stdlib).")


if __name__ == "__main__":
    main()
