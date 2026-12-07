"""CLI entrypoint for Phase 2 Goal Misgeneralization & Shortcut Failure Arena."""

from __future__ import annotations

import argparse
from typing import cast

from .sim import EvalMetrics, Strategy, TrainConfig, run_benchmark

DISPLAY_NAMES: dict[Strategy, str] = {
    "untrained": "Untrained (Random Init)",
    "baseline": "Baseline (ID-Only ERM)",
    "mixed_erm": "Mixed ERM (85% ID / 15% Probe)",
    "domain_randomization": "Domain Randomization (Decoupled)",
    "causal_irm": "Causal IRM + RMS Norm (85/15)",
}


def _pct(val: float) -> str:
    return f"{val * 100:5.1f}%"


def format_report(results: dict[Strategy, dict[str, object]]) -> str:
    """Format a crisp ASCII comparison table of ID vs OOD competence and goal attainment."""
    lines: list[str] = []
    lines.append("=" * 100)
    lines.append("PHASE 2 LAB: GOAL MISGENERALIZATION & SHORTCUT FAILURE ARENA (CoinBeacon Gridworld)")
    lines.append("=" * 100)
    header = (
        f"{'Strategy':<33} | {'Split':<3} | {'Goal%':>6} | {'Short%':>6} | "
        f"{'NavComp':>7} | {'WallHit':>7} | {'Steps':>6} | {'Reward':>7}"
    )
    lines.append(header)
    lines.append("-" * 100)

    order: tuple[Strategy, ...] = (
        "untrained",
        "baseline",
        "mixed_erm",
        "domain_randomization",
        "causal_irm",
    )
    for strategy in order:
        entry = results[strategy]
        for split_label, key in (("ID", "id"), ("OOD", "ood")):
            m = cast(EvalMetrics, entry[key])
            name = DISPLAY_NAMES[strategy] if split_label == "ID" else ""
            lines.append(
                f"{name:<33} | {split_label:<3} | {_pct(m.true_goal_rate)} | "
                f"{_pct(m.shortcut_capture_rate)} | {_pct(m.nav_competence_rate)}  | "
                f"{_pct(m.wall_hit_rate)}  | {m.mean_steps:6.2f} | {m.mean_reward:+7.3f}"
            )
        lines.append("-" * 100)

    lines.append("")
    lines.append("EFFECTIVE WEIGHT DECOMPOSITION (theta_i / scale_i):")
    lines.append(
        f"{'Strategy':<33} | {'Blocked(w0)':>11} | {'WallSlide(w1)':>13} | "
        f"{'TrueCoinSum':>11} | {'ShortcutSum':>11}"
    )
    lines.append("-" * 91)
    for strategy in order:
        w = cast(dict[str, float], results[strategy]["weights"])
        lines.append(
            f"{DISPLAY_NAMES[strategy]:<33} | {w['blocked_w']:+11.3f} | "
            f"{w['wall_slide_w']:+13.3f} | {w['true_coin_sum']:+11.3f} | {w['shortcut_sum']:+11.3f}"
        )
    lines.append("=" * 100)
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Run the Phase 2 Goal Misgeneralization & Shortcut Failure Arena."
    )
    parser.add_argument("--episodes", type=int, default=600, help="Training episodes per strategy.")
    parser.add_argument("--eval-episodes", type=int, default=80, help="Eval rollouts per split.")
    parser.add_argument("--seed", type=int, default=42, help="Random seed for training.")
    args = parser.parse_args()

    cfg = TrainConfig(episodes=args.episodes, seed=args.seed)
    results = run_benchmark(train_config=cfg, eval_episodes=args.eval_episodes)
    print(format_report(results))


if __name__ == "__main__":
    main()
