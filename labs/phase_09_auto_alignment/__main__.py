"""CLI entrypoint for Phase 9 Automated Alignment Research Loop lab."""

from __future__ import annotations

import argparse

from labs.phase_09_auto_alignment.sim import (
    SimConfig,
    compare_pipelines,
    format_ablation_table,
    format_comparison_report,
    run_ablation_suite,
)


def main() -> None:
    parser = argparse.ArgumentParser(
        description=(
            "Simulate Naive Self-Verification vs. Anti-Goodhart Verification Oracle "
            "in an automated AI-for-AI-Safety R&D loop."
        )
    )
    parser.add_argument("--generations", type=int, default=12, help="Number of R&D generations.")
    parser.add_argument(
        "--pool-size",
        type=int,
        default=12,
        help="Candidate safety patches proposed per generation.",
    )
    parser.add_argument(
        "--proof-budget",
        type=float,
        default=10.0,
        help="Formal proof-obligation check budget per generation.",
    )
    parser.add_argument("--seed", type=int, default=42, help="Deterministic RNG seed.")
    args = parser.parse_args()

    cfg = SimConfig(
        generations=args.generations,
        candidates_per_gen=args.pool_size,
        proof_budget_per_gen=args.proof_budget,
        seed=args.seed,
    )
    naive, oracle = compare_pipelines(cfg)
    print(format_comparison_report(naive, oracle))
    print(format_ablation_table(run_ablation_suite(cfg)))


if __name__ == "__main__":
    main()
