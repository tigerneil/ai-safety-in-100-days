"""Phase 9 Lab: Automated Alignment Research Loop with Anti-Goodhart Verification Oracle."""

from labs.phase_09_auto_alignment.sim import (
    CandidatePatch,
    GenerationMetrics,
    LoopResult,
    PatchDecision,
    PatchKind,
    SimConfig,
    VerificationOutcome,
    compare_pipelines,
    evaluate_oracle_generation,
    format_ablation_table,
    format_comparison_report,
    generate_candidates,
    run_ablation_suite,
    run_naive_loop,
    run_oracle_loop,
    sigmoid,
)

__all__ = [
    "CandidatePatch",
    "GenerationMetrics",
    "LoopResult",
    "PatchDecision",
    "PatchKind",
    "SimConfig",
    "VerificationOutcome",
    "compare_pipelines",
    "evaluate_oracle_generation",
    "format_ablation_table",
    "format_comparison_report",
    "generate_candidates",
    "run_ablation_suite",
    "run_naive_loop",
    "run_oracle_loop",
    "sigmoid",
]
