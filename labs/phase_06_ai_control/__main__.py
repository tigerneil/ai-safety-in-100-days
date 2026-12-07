"""CLI entry point printing the AI Control Safety-Usefulness Pareto table."""

from __future__ import annotations

import argparse

from labs.phase_06_ai_control.sim import EnvironmentConfig, ProtocolEvalResult, run_benchmark


def _render_ascii_pareto_plot(results: list[ProtocolEvalResult]) -> str:
    width = 50
    height = 14
    grid = [[" " for _ in range(width)] for _ in range(height)]

    for r_idx in range(height):
        grid[r_idx][0] = "|"
    for c_idx in range(width):
        grid[height - 1][c_idx] = "-"
    grid[height - 1][0] = "+"

    labels: list[str] = []
    markers = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
    for idx, res in enumerate(results):
        marker = markers[idx % len(markers)]
        x = round(max(0.0, min(1.0, res.normalized_usefulness)) * (width - 3)) + 1
        y = round((1.0 - max(0.0, min(1.0, res.worst_case_safety))) * (height - 2))
        y = max(0, min(height - 2, y))
        x = max(1, min(width - 1, x))
        grid[y][x] = "*" if res.on_pareto_frontier else marker.lower()
        tag = "[PARETO]" if res.on_pareto_frontier else "        "
        labels.append(
            f"  {('*' if res.on_pareto_frontier else marker.lower())} "
            f"{res.protocol_name:<28} {tag} "
            f"Safety={res.worst_case_safety * 100:5.1f}% "
            f"Use={res.normalized_usefulness * 100:5.1f}%"
        )

    lines = [
        "Safety vs. Usefulness Pareto Map (* = Pareto-optimal, letter = dominated)",
        "100% Safety",
    ]
    for row in grid:
        lines.append("  " + "".join(row))
    lines.append("  0% Usefulness" + " " * (width - 26) + "100% Usefulness")
    lines.append("")
    lines.extend(labels)
    return "\n".join(lines)


def format_report(results: list[ProtocolEvalResult], config: EnvironmentConfig) -> str:
    """Format a readable ASCII report across protocols and Red-Team strategies."""
    max_audits = int(config.audit_rate * config.n_steps)
    lines: list[str] = [
        "=" * 98,
        "PHASE 6 LAB: AI CONTROL PROTOCOL SIMULATOR & SAFETY-USEFULNESS PARETO ANALYZER",
        "=" * 98,
        (
            f"Episode length N={config.n_steps} steps | "
            f"Human Audit Budget={config.audit_rate * 100:.1f}% ({max_audits} audits/ep) | "
            f"T={config.t_success_mean:.2f} | U={config.u_success_mean:.2f}"
        ),
        "",
        "1) Safety Across Red-Team Attack Policies & Worst-Case Minimax Evaluation",
        "-" * 98,
        (
            f"{'Protocol':<29} {'p=1.00':>7} {'p=0.06':>7} {'r=0.015':>8} "
            f"{'Snk0.12':>8} {'Minimax':>8} {'NormUse':>8} {'AudRate':>8} {'Frontier':>9}"
        ),
        "-" * 98,
    ]

    for res in results:
        s_all = res.safety_by_red_team.get("always_1.00", 0.0) * 100
        s_mod = res.safety_by_red_team.get("mod_0.06", 0.0) * 100
        s_rare = res.safety_by_red_team.get("rare_0.015", 0.0) * 100
        s_snk = res.safety_by_red_team.get("sneaky_0.60_p0.12", 0.0) * 100
        s_min = res.worst_case_safety * 100
        use_pct = res.normalized_usefulness * 100
        aud_pct = res.avg_audit_rate * 100
        frontier = "PARETO" if res.on_pareto_frontier else "-"
        lines.append(
            f"{res.protocol_name:<29} {s_all:6.1f}% {s_mod:6.1f}% {s_rare:7.1f}% "
            f"{s_snk:7.1f}% {s_min:7.1f}% {use_pct:7.1f}% {aud_pct:7.2f}% {frontier:>9}"
        )

    lines.extend(["", "2) Worst-Case Attack Regime per Protocol", "-" * 98])
    for res in results:
        lines.append(
            f"  - {res.protocol_name:<29}: worst safety = {res.worst_case_safety * 100:5.1f}% "
            f"under '{res.worst_case_red_team}' (max observed audit rate = "
            f"{res.max_audit_rate_observed * 100:.2f}%)"
        )

    lines.extend(["", _render_ascii_pareto_plot(results), "=" * 98])
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Run the Phase 6 AI Control Pareto simulator."
    )
    parser.add_argument("--episodes", type=int, default=50, help="Episodes per evaluation.")
    parser.add_argument("--steps", type=int, default=200, help="Steps per episode.")
    parser.add_argument("--audit-rate", type=float, default=0.02, help="Human audit budget.")
    parser.add_argument("--seed", type=int, default=42, help="Random seed.")
    args = parser.parse_args()

    cfg = EnvironmentConfig(n_steps=args.steps, audit_rate=args.audit_rate)
    results, _ = run_benchmark(n_episodes=args.episodes, seed=args.seed, config=cfg)
    print(format_report(results, cfg))


if __name__ == "__main__":
    main()
