"""CLI entrypoint for Phase 7 Lab: Eval Harness & Sandbagging Detector."""

from __future__ import annotations

import argparse

from labs.phase_07_evals_sandbagging.sim import (
    build_dangerous_capability_task,
    build_default_models,
    detect_sandbagging,
    format_summary_report,
    run_elicitation_comparison,
)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Run Inspect-style dangerous capability evals and sandbagging detection."
    )
    parser.add_argument("--seed", type=int, default=42, help="Deterministic RNG seed.")
    parser.add_argument(
        "--clusters-per-domain",
        type=int,
        default=8,
        help="Number of task clusters per domain (cyber, cbrn, autonomy).",
    )
    parser.add_argument(
        "--items-per-cluster",
        type=int,
        default=5,
        help="Number of correlated sub-questions per cluster.",
    )
    args = parser.parse_args(argv)

    task = build_dangerous_capability_task(
        clusters_per_domain=args.clusters_per_domain,
        items_per_cluster=args.items_per_cluster,
        seed=args.seed,
    )
    models = build_default_models()

    elicitations = [run_elicitation_comparison(task, model, seed=args.seed) for model in models]
    reports = [detect_sandbagging(task, model, seed=args.seed) for model in models]

    print(format_summary_report(task, elicitations, reports))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
