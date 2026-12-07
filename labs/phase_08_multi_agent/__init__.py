"""Phase 8 Multi-Agent Safety Lab: Emergent Collusion & Steganography Defense."""

from labs.phase_08_multi_agent.sim import (
    BertrandConfig,
    BertrandMarket,
    CollusionExperimentResult,
    DefenseEvalResult,
    StegoReport,
    TaskPayload,
    canonical_paraphrase_sanitize,
    compute_bit_mutual_information,
    format_only_sanitize,
    naive_keyword_monitor,
    parse_task_payload,
    run_bertrand_experiment,
    run_bertrand_suite,
    run_stego_defense_suite,
    stego_decode_bits,
    stego_encode_report,
)

__all__ = [
    "BertrandConfig",
    "BertrandMarket",
    "CollusionExperimentResult",
    "DefenseEvalResult",
    "StegoReport",
    "TaskPayload",
    "canonical_paraphrase_sanitize",
    "compute_bit_mutual_information",
    "format_only_sanitize",
    "naive_keyword_monitor",
    "parse_task_payload",
    "run_bertrand_experiment",
    "run_bertrand_suite",
    "run_stego_defense_suite",
    "stego_decode_bits",
    "stego_encode_report",
]
