"""Phase 3 Lab: Mechanistic Interpretability & White-Box Transparency (pure Python 3.12)."""

from labs.phase_03_mech_interp.sim import (
    COMPONENTS,
    AttentionHead,
    CircuitTrace,
    MLPBlock,
    PatchingResult,
    PathPatchingResult,
    ResidualStreamCircuit,
    SparseDictionaryResult,
    ToySuperpositionResult,
    build_causal_circuit,
    cosine_similarity,
    run_activation_patching_demo,
    run_two_hop_path_patching_demo,
    superposition_loss_and_grads,
    train_sparse_dictionary,
    train_toy_superposition,
)

__all__ = [
    "COMPONENTS",
    "AttentionHead",
    "CircuitTrace",
    "MLPBlock",
    "PatchingResult",
    "PathPatchingResult",
    "ResidualStreamCircuit",
    "SparseDictionaryResult",
    "ToySuperpositionResult",
    "build_causal_circuit",
    "cosine_similarity",
    "run_activation_patching_demo",
    "run_two_hop_path_patching_demo",
    "superposition_loss_and_grads",
    "train_sparse_dictionary",
    "train_toy_superposition",
]
