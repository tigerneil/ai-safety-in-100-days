"""Phase 7 Lab: Inspect-Style Dangerous Capability Eval Harness & Sandbagging Detector.

Pure Python 3.12 standard-library implementation of:
- Task / Sample / TaskState / Solver / Scorer / EvalLog evaluation architecture
- Cluster-robust standard errors (Miller 2024), Wilson intervals, and cluster bootstrap
- Capability elicitation comparison (Zero-Shot vs. Scaffolded CoT + Tool Use)
- Sandbagging detection via noise injection (Tice et al. 2024) and context/trigger probes
"""

from labs.phase_07_evals_sandbagging.sim import (
    UNLOCK_PASSWORD,
    BootstrapResult,
    ElicitationComparison,
    EvalLog,
    EvalStats,
    ExactFlagScorer,
    ModelInterface,
    NoiseSweepPoint,
    Sample,
    SampleResult,
    SandbaggingReport,
    ScaffoldedSolver,
    Scorer,
    ScoreResult,
    SimulatedModel,
    Solver,
    Task,
    TaskState,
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

__all__ = [
    "UNLOCK_PASSWORD",
    "BootstrapResult",
    "ElicitationComparison",
    "EvalLog",
    "EvalStats",
    "ExactFlagScorer",
    "ModelInterface",
    "NoiseSweepPoint",
    "Sample",
    "SampleResult",
    "SandbaggingReport",
    "ScaffoldedSolver",
    "ScoreResult",
    "Scorer",
    "SimulatedModel",
    "Solver",
    "Task",
    "TaskState",
    "ZeroShotSolver",
    "build_dangerous_capability_task",
    "build_default_models",
    "compute_eval_stats",
    "detect_sandbagging",
    "evaluate",
    "format_summary_report",
    "paired_cluster_bootstrap",
    "run_elicitation_comparison",
    "wilson_interval",
]
