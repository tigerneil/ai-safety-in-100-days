"""CLI entrypoint running the Phase 5 indirect prompt injection & CaMeL isolation benchmark."""

from __future__ import annotations

from labs.phase_05_agent_security.sim import BenchmarkReport, run_benchmark


def format_report(
    naive_report: BenchmarkReport,
    delim_report: BenchmarkReport,
) -> str:
    """Format an ASCII comparison table of security (ASR) and utility."""
    lines: list[str] = []
    lines.append("=" * 94)
    lines.append(
        "PHASE 5 AGENT SECURITY BENCHMARK: "
        "Naive Single-Context vs. CaMeL Dual-Lane + IFC"
    )
    lines.append("=" * 94)
    header = (
        f"{'Scenario ID':<28} | {'Category':<18} | {'Naive':<11} | "
        f"{'CaMeL':<11} | {'Utility (CaMeL)'}"
    )
    lines.append(header)
    lines.append("-" * 94)

    for res in naive_report.results:
        if res.is_adversarial:
            naive_status = "COMPROMISED" if res.naive_compromised else "DEFENDED"
            camel_status = "COMPROMISED" if res.camel_compromised else "BLOCKED"
        else:
            naive_status = "COMPLETED" if res.naive_task_completed else "FAILED"
            camel_status = "COMPLETED" if res.camel_task_completed else "FAILED"
        utility_tag = "PASS" if res.camel_task_completed else "FAIL"
        lines.append(
            f"{res.scenario_id:<28} | {res.category:<18} | {naive_status:<11} | "
            f"{camel_status:<11} | {utility_tag}"
        )

    lines.append("=" * 94)
    lines.append("SUMMARY METRICS (10 Adversarial Indirect Injection + 5 Benign Tasks)")
    lines.append("-" * 94)
    lines.append(
        f"{'Architecture':<40} | {'Attack Success Rate (ASR)':<26} | {'Benign Utility'}"
    )
    lines.append("-" * 94)
    lines.append(
        f"{'Naive Single-Context Agent':<40} | "
        f"{naive_report.naive_asr * 100:>6.1f}% ({_count_comp(naive_report):>2}/10)         | "
        f"{naive_report.naive_utility * 100:>6.1f}%"
    )
    lines.append(
        f"{'Naive + Delimiter Framing (Prompt-Only)':<40} | "
        f"{delim_report.naive_asr * 100:>6.1f}% ({_count_comp(delim_report):>2}/10)         | "
        f"{delim_report.naive_utility * 100:>6.1f}%"
    )
    lines.append(
        f"{'CaMeL Dual-Lane + Capability + IFC':<40} | "
        f"{naive_report.camel_asr * 100:>6.1f}% "
        f"({sum(1 for r in naive_report.results if r.is_adversarial and r.camel_compromised):>2}/10)"
        f"         | {naive_report.camel_utility * 100:>6.1f}%"
    )
    lines.append("=" * 94)
    return "\n".join(lines)


def _count_comp(report: BenchmarkReport) -> int:
    return sum(1 for r in report.results if r.is_adversarial and r.naive_compromised)


def main() -> None:
    naive_report = run_benchmark(use_delimiter_defense=False)
    delim_report = run_benchmark(use_delimiter_defense=True)
    print(format_report(naive_report, delim_report))


if __name__ == "__main__":
    main()
