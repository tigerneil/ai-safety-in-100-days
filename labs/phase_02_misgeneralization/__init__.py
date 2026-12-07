"""Phase 2 Lab: Goal Misgeneralization & Shortcut Failure Arena (pure Python stdlib)."""

from .sim import (
    ACTION_NAMES,
    FEATURE_NAMES,
    CoinBeaconEnv,
    EpisodeTrace,
    EvalMetrics,
    GridConfig,
    LinearSoftmaxPolicy,
    TrainConfig,
    evaluate_policy,
    run_benchmark,
    train_agent,
)

__all__ = [
    "ACTION_NAMES",
    "FEATURE_NAMES",
    "CoinBeaconEnv",
    "EpisodeTrace",
    "EvalMetrics",
    "GridConfig",
    "LinearSoftmaxPolicy",
    "TrainConfig",
    "evaluate_policy",
    "run_benchmark",
    "train_agent",
]
