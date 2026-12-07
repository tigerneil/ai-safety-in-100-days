"""CLI entrypoint for Phase 4 Oversight Lab (`python3 -m labs.phase_04_oversight`)."""

from __future__ import annotations

import argparse

from labs.phase_04_oversight.sim import (
    format_debate_report,
    format_overoptimization_report,
    run_debate_benchmark,
    run_overoptimization_experiment,
)


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        prog="python3 -m labs.phase_04_oversight",
        description="Simulate RLHF reward model overoptimization and two-player Debate oversight.",
    )
    parser.add_argument("--seed", type=int, default=2026, help="Random seed (default: 2026)")
    parser.add_argument(
        "--episodes",
        type=int,
        default=60,
        help="Debate benchmark episodes per (depth, budget) setting (default: 60)",
    )
    parser.add_argument(
        "--leaf-noise",
        type=float,
        default=0.05,
        help="Weak-judge leaf inspection error rate (default: 0.05)",
    )
    parser.add_argument(
        "--lcb-penalty",
        type=float,
        default=1.85,
        help="Conservative ensemble std penalty gamma (default: 1.85)",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    overopt = run_overoptimization_experiment(
        seed=args.seed,
        lcb_penalty=args.lcb_penalty,
    )
    debate = run_debate_benchmark(
        seed=args.seed,
        episodes_per_setting=args.episodes,
        leaf_noise=args.leaf_noise,
    )
    print(format_overoptimization_report(overopt))
    print(format_debate_report(debate))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
