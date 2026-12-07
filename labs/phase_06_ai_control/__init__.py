"""Phase 6 Lab: AI Control Protocol Simulator & Safety-Usefulness Pareto Analyzer."""

from labs.phase_06_ai_control.sim import (
    BlueProtocol,
    EnvironmentConfig,
    EpisodeOutcome,
    ProtocolEvalResult,
    RedTeamPolicy,
    calibrate_protocol_thresholds,
    compute_pareto_frontier,
    default_protocol_suite,
    default_red_team_suite,
    evaluate_protocol,
    generate_episodes,
    run_benchmark,
    simulate_episode,
)

__all__ = [
    "BlueProtocol",
    "EnvironmentConfig",
    "EpisodeOutcome",
    "ProtocolEvalResult",
    "RedTeamPolicy",
    "calibrate_protocol_thresholds",
    "compute_pareto_frontier",
    "default_protocol_suite",
    "default_red_team_suite",
    "evaluate_protocol",
    "generate_episodes",
    "run_benchmark",
    "simulate_episode",
]
