"""CLI entry point for the Phase 1 Goodhart & Mitigation simulator."""

from __future__ import annotations

import argparse

from labs.phase_01_goodhart.sim import (
    REGIMES,
    SimConfig,
    format_report_ascii,
    run_all_regimes,
    run_regime,
)


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        prog="python3 -m labs.phase_01_goodhart",
        description="Simulate Goodhart's Law collapse across 4 regimes and test mitigations.",
    )
    parser.add_argument(
        "--regime",
        choices=("all", *REGIMES),
        default="all",
        help="Which Goodhart regime to simulate (default: all).",
    )
    parser.add_argument(
        "--trials",
        type=int,
        default=36,
        help="Number of Monte Carlo trials per budget (default: 36).",
    )
    parser.add_argument(
        "--kl-cap",
        type=float,
        default=1.15,
        help="Maximum allowed KL divergence in nats for KL-cap mitigation (default: 1.15).",
    )
    parser.add_argument(
        "--lcb-beta",
        type=float,
        default=1.90,
        help="Uncertainty penalty coefficient beta in mean - beta*std (default: 1.90).",
    )
    parser.add_argument(
        "--ensemble",
        type=int,
        default=7,
        help="Number of proxy evaluators in the LCB ensemble (default: 7).",
    )
    parser.add_argument(
        "--seed",
        type=int,
        default=42,
        help="Deterministic RNG seed (default: 42).",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    config = SimConfig(
        trials=args.trials,
        n_ensemble=args.ensemble,
        kl_cap=args.kl_cap,
        lcb_beta=args.lcb_beta,
        seed=args.seed,
    )
    reports = (
        run_all_regimes(config)
        if args.regime == "all"
        else [run_regime(args.regime, config)]
    )
    print(format_report_ascii(reports, config))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
