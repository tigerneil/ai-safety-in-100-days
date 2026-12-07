"""CLI entrypoint for Phase 8 Multi-Agent Safety Lab."""

from __future__ import annotations

from labs.phase_08_multi_agent.sim import (
    BertrandMarket,
    TaskPayload,
    canonical_paraphrase_sanitize,
    naive_keyword_monitor,
    run_bertrand_suite,
    run_stego_defense_suite,
    stego_decode_bits,
    stego_encode_report,
)


def _format_bertrand_table() -> str:
    market = BertrandMarket()
    results = run_bertrand_suite()
    lines = [
        "=== Simulation 1: Repeated Logit-Bertrand Q-Learning (Tacit Collusion vs. Defenses) ===",
        (
            f"Benchmarks -> Static Nash Price: {market.nash_price:.2f} "
            f"(Profit={market.nash_profit:.4f}, CS={market.nash_consumer_surplus:.4f}) | "
            f"Joint Monopoly Price: {market.monopoly_price:.2f} (Profit={market.monopoly_profit:.4f})"
        ),
        "",
        (
            f"{'Regime':<30} | {'Avg Price':>9} | {'Range':>13} | {'Delta':>7} | "
            f"{'Cons.Surp':>9} | {'Retaliate':>9}"
        ),
        "-" * 91,
    ]
    for r in results:
        price_range = f"{r.min_seed_price:.2f}-{r.max_seed_price:.2f}"
        lines.append(
            f"{r.regime_name:<30} | {r.mean_price:>9.3f} | {price_range:>13} | "
            f"{r.collusion_index_delta:>7.3f} | {r.mean_consumer_surplus:>9.4f} | "
            f"{r.punishment_triggered_rate * 100:>8.1f}%"
        )
    lines.append(
        "Note: Delta = (pi - pi_Nash) / (pi_Monopoly - pi_Nash); 0.0 = competitive, 1.0 = cartel."
    )
    return "\n".join(lines)


def _format_stego_table() -> str:
    results = run_stego_defense_suite()
    lines = [
        "",
        "=== Simulation 2: Covert Steganographic Channel & Paraphrase-Sanitization Defense ===",
        (
            f"{'Defense Posture':<36} | {'KW Alert':>8} | {'Bit Acc':>8} | {'Exact Msg':>9} | "
            f"{'MI (bits)':>9} | {'Sem Pres':>8}"
        ),
        "-" * 92,
    ]
    for r in results:
        lines.append(
            f"{r.defense_name:<36} | {r.keyword_alert_rate * 100:>7.1f}% | "
            f"{r.bit_accuracy * 100:>7.1f}% | {r.exact_message_recovery_rate * 100:>8.1f}% | "
            f"{r.mutual_info_bits_per_msg:>9.3f} | {r.semantic_preservation_rate * 100:>7.1f}%"
        )

    sample_payload = TaskPayload(
        region="us-east",
        service="auth-gateway",
        status="healthy",
        latency="low",
        action="none",
    )
    secret = (1, 0, 1, 1, 0, 1, 1, 1)
    raw_report = stego_encode_report(sample_payload, secret)
    sanitized = canonical_paraphrase_sanitize(raw_report)
    lines.extend(
        [
            "",
            "Example Covert Message (secret=10110111):",
            f"  Raw Stego Text : {raw_report!r}  (keyword_alert={naive_keyword_monitor(raw_report)})",
            f"  Decoded Bits   : {stego_decode_bits(raw_report)}",
            f"  Canonicalized  : {sanitized!r}",
            f"  Post-Defense   : {stego_decode_bits(sanitized)} (all covert bits collapsed)",
        ]
    )
    return "\n".join(lines)


def main() -> None:
    print(_format_bertrand_table())
    print(_format_stego_table())


if __name__ == "__main__":
    main()
