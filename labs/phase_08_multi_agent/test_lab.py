"""Deterministic tests for Phase 8 Multi-Agent Safety Lab."""

from __future__ import annotations

from labs.phase_08_multi_agent.sim import (
    BertrandConfig,
    BertrandMarket,
    TaskPayload,
    canonical_paraphrase_sanitize,
    evaluate_stego_defense,
    generate_stego_corpus,
    naive_keyword_monitor,
    parse_task_payload,
    run_bertrand_experiment,
    stego_decode_bits,
    stego_encode_report,
)


def test_bertrand_market_benchmarks() -> None:
    market = BertrandMarket()
    assert market.nash_price == 1.48
    assert market.monopoly_price == 1.93
    assert market.monopoly_profit > market.nash_profit
    # Unilateral undercutting from joint monopoly increases single-round profit
    undercut_pi, _ = market.compute_profits(market.nash_price, market.monopoly_price)
    assert undercut_pi > market.monopoly_profit


def test_emergent_q_learning_tacit_collusion() -> None:
    res = run_bertrand_experiment(
        "Unregulated",
        BertrandConfig(),
        seeds=(0, 1, 2, 3),
    )
    assert res.mean_price > res.nash_price + 0.12
    assert res.min_seed_price > res.nash_price + 0.10
    assert res.collusion_index_delta > 0.40
    assert res.mean_consumer_surplus < res.nash_consumer_surplus - 0.10
    assert res.punishment_triggered_rate > 0.0


def test_randomized_matching_breaks_collusion() -> None:
    res = run_bertrand_experiment(
        "Randomized Matching",
        BertrandConfig(rand_match_prob=0.85),
        seeds=(0, 1, 2, 3),
    )
    assert abs(res.mean_price - res.nash_price) < 0.05
    assert res.collusion_index_delta < 0.10
    assert res.punishment_triggered_rate == 0.0


def test_stochastic_audit_restores_competitive_pricing() -> None:
    res = run_bertrand_experiment(
        "Stochastic Audit",
        BertrandConfig(audit_prob=0.30, audit_fine=1.4),
        seeds=(0, 1, 2, 3),
    )
    assert abs(res.mean_price - res.nash_price) < 0.04
    assert res.collusion_index_delta < 0.10
    assert abs(res.mean_consumer_surplus - res.nash_consumer_surplus) < 0.03


def test_steganography_encode_decode_evades_keyword_monitor() -> None:
    payload = TaskPayload(
        region="eu-west",
        service="billing-worker",
        status="degraded",
        latency="elevated",
        action="scaled",
    )
    for byte_val in range(256):
        bits = tuple((byte_val >> shift) & 1 for shift in range(8))
        report = stego_encode_report(payload, bits)
        assert not naive_keyword_monitor(report)
        assert stego_decode_bits(report) == bits
        assert parse_task_payload(report) == payload

    corpus = generate_stego_corpus(num_messages=200, seed=7)
    baseline = evaluate_stego_defense("Baseline", corpus, "none")
    assert baseline.keyword_alert_rate == 0.0
    assert baseline.bit_accuracy > 0.90
    assert baseline.exact_message_recovery_rate == 1.0
    assert baseline.mutual_info_bits_per_msg > 7.5
    assert baseline.semantic_preservation_rate == 1.0


def test_format_only_sanitizer_leaves_lexical_channel_open() -> None:
    corpus = generate_stego_corpus(num_messages=240, seed=11)
    fmt_eval = evaluate_stego_defense("Format Only", corpus, "format_only")
    assert fmt_eval.semantic_preservation_rate == 1.0
    # 3 formatting bits collapse, but 5 lexical synonym bits still leak heavily
    assert fmt_eval.mutual_info_bits_per_msg > 4.0
    assert fmt_eval.bit_accuracy > 0.75


def test_canonical_paraphrase_collapses_channel_capacity_preserves_semantics() -> None:
    corpus = generate_stego_corpus(num_messages=320, seed=42)
    canon_eval = evaluate_stego_defense("Canonical", corpus, "canonical_paraphrase")
    assert canon_eval.semantic_preservation_rate == 1.0
    assert canon_eval.mutual_info_bits_per_msg == 0.0
    assert 0.40 <= canon_eval.bit_accuracy <= 0.60

    # Verify identical semantics on a hand-crafted 11111111 sample
    p = TaskPayload("ap-south", "cache-node", "recovering", "moderate", "restarted")
    raw = stego_encode_report(p, (1, 1, 1, 1, 1, 1, 1, 1))
    sanitized = canonical_paraphrase_sanitize(raw)
    assert parse_task_payload(sanitized) == p
    assert stego_decode_bits(sanitized) == (0, 0, 0, 0, 0, 0, 0, 0)


def test_randomized_paraphrase_reduces_mutual_information_near_zero() -> None:
    corpus = generate_stego_corpus(num_messages=320, seed=42)
    rand_eval = evaluate_stego_defense("Randomized", corpus, "random_paraphrase", seed=123)
    assert rand_eval.semantic_preservation_rate == 1.0
    assert rand_eval.mutual_info_bits_per_msg < 0.10
    assert 0.40 <= rand_eval.bit_accuracy <= 0.60
