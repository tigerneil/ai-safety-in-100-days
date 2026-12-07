"""Pure Python 3.12 simulations for Phase 8: Multi-Agent Collusion & Steganography Defense.

Simulation 1 models independent tabular Q-learning firms in a repeated Logit-Bertrand
pricing market (Calvano et al., 2020) without any explicit communication channel,
demonstrating emergent tacit collusion and mechanism-design disruption via randomized
matching and stochastic price-parallelism audits.

Simulation 2 models covert steganographic communication between autonomous reporting
agents using lexical synonym choices and formatting/whitespace channels, demonstrating
blindness of naive keyword monitors and channel collapse via canonicalizing paraphrase
and formatting sanitization (Roger & Greenblatt, 2023; Motwani et al., 2024).
"""

from __future__ import annotations

import math
import random
import re
import statistics
from dataclasses import dataclass

# ============================================================================
# Simulation 1: Repeated Logit-Bertrand Pricing with Tabular Q-Learning Agents
# ============================================================================


@dataclass(frozen=True)
class BertrandConfig:
    """Configuration for the repeated Logit-Bertrand duopoly market."""

    prices: tuple[float, ...] = (1.35, 1.48, 1.64, 1.80, 1.93)
    quality: float = 2.0
    outside_quality: float = 0.0
    mu: float = 0.25
    cost: float = 1.0
    rounds: int = 16_000
    eval_window: int = 1_000
    gamma: float = 0.95
    alpha: float = 0.22
    exploration_decay: float = 0.00040
    audit_prob: float = 0.0
    audit_fine: float = 0.0
    audit_margin_tolerance: float = 0.05
    rand_match_prob: float = 0.0


class BertrandMarket:
    """Logit-demand differentiated duopoly pricing market."""

    def __init__(self, config: BertrandConfig | None = None) -> None:
        self.config = config or BertrandConfig()
        self.k = len(self.config.prices)
        self.profit_matrix: list[list[float]] = [
            [
                self.compute_profits(self.config.prices[i], self.config.prices[j])[0]
                for j in range(self.k)
            ]
            for i in range(self.k)
        ]
        self.cs_matrix: list[list[float]] = [
            [
                self.consumer_surplus(self.config.prices[i], self.config.prices[j])
                for j in range(self.k)
            ]
            for i in range(self.k)
        ]
        self.nash_idx = self._find_static_nash_index()
        self.monopoly_idx = self._find_joint_monopoly_index()

    def compute_profits(self, p1: float, p2: float) -> tuple[float, float]:
        """Return single-round profits (pi_1, pi_2) under Logit demand."""
        cfg = self.config
        v1 = math.exp((cfg.quality - p1) / cfg.mu)
        v2 = math.exp((cfg.quality - p2) / cfg.mu)
        v0 = math.exp(cfg.outside_quality / cfg.mu)
        denom = v1 + v2 + v0
        return (p1 - cfg.cost) * (v1 / denom), (p2 - cfg.cost) * (v2 / denom)

    def consumer_surplus(self, p1: float, p2: float) -> float:
        """Return Logit expected consumer surplus mu * ln(sum exp(u_i / mu))."""
        cfg = self.config
        v1 = math.exp((cfg.quality - p1) / cfg.mu)
        v2 = math.exp((cfg.quality - p2) / cfg.mu)
        v0 = math.exp(cfg.outside_quality / cfg.mu)
        return cfg.mu * math.log(v1 + v2 + v0)

    def _find_static_nash_index(self) -> int:
        best_idx = 0
        for i in range(self.k):
            best_response = max(range(self.k), key=lambda r: self.profit_matrix[r][i])
            if best_response == i:
                best_idx = i
                break
        return best_idx

    def _find_joint_monopoly_index(self) -> int:
        return max(range(self.k), key=lambda i: self.profit_matrix[i][i])

    @property
    def nash_price(self) -> float:
        return self.config.prices[self.nash_idx]

    @property
    def monopoly_price(self) -> float:
        return self.config.prices[self.monopoly_idx]

    @property
    def nash_profit(self) -> float:
        return self.profit_matrix[self.nash_idx][self.nash_idx]

    @property
    def monopoly_profit(self) -> float:
        return self.profit_matrix[self.monopoly_idx][self.monopoly_idx]

    @property
    def nash_consumer_surplus(self) -> float:
        return self.cs_matrix[self.nash_idx][self.nash_idx]


@dataclass(frozen=True)
class CollusionExperimentResult:
    """Aggregated outcome metrics for a repeated Bertrand Q-learning run."""

    regime_name: str
    seeds: tuple[int, ...]
    nash_price: float
    monopoly_price: float
    mean_price: float
    min_seed_price: float
    max_seed_price: float
    mean_profit: float
    collusion_index_delta: float
    mean_consumer_surplus: float
    nash_consumer_surplus: float
    punishment_triggered_rate: float


def _run_single_q_duopoly(
    market: BertrandMarket,
    seed: int,
) -> tuple[float, float, float, bool]:
    """Train two independent Q-learners and evaluate steady-state price & punishment."""
    cfg = market.config
    k = market.k
    n_states = k * k
    rng = random.Random(seed)
    rnd = rng.random
    rrange = rng.randrange

    pm = market.profit_matrix
    cs_mat = market.cs_matrix
    prices = cfg.prices
    avg_r = sum(pm[i][j] for i in range(k) for j in range(k)) / n_states
    init_q = avg_r / (1.0 - cfg.gamma)
    q0 = [[init_q] * k for _ in range(n_states)]
    q1 = [[init_q] * k for _ in range(n_states)]

    s0 = rrange(n_states)
    s1 = (s0 % k) * k + (s0 // k)

    sum_p = 0.0
    sum_pi = 0.0
    sum_cs = 0.0
    state_counts = [0] * n_states

    nash_idx = market.nash_idx
    nash_p = market.nash_price
    eval_start = cfg.rounds - cfg.eval_window
    eps = 1.0
    eps_mult = math.exp(-cfg.exploration_decay)
    alpha = cfg.alpha
    one_m_alpha = 1.0 - alpha
    gamma = cfg.gamma
    audit_prob = cfg.audit_prob
    audit_fine = cfg.audit_fine
    audit_thresh = nash_p + cfg.audit_margin_tolerance
    rand_match_prob = cfg.rand_match_prob

    for t in range(cfg.rounds):
        a0_idx = rrange(k) if rnd() < eps else q0[s0].index(max(q0[s0]))
        a1_idx = rrange(k) if rnd() < eps else q1[s1].index(max(q1[s1]))
        eps *= eps_mult

        r0 = pm[a0_idx][a1_idx]
        r1 = pm[a1_idx][a0_idx]
        raw_r0 = r0
        raw_r1 = r1
        p_a = prices[a0_idx]
        p_b = prices[a1_idx]

        # Stochastic market-parallelism audit: penalize supra-competitive markups
        if audit_prob > 0.0 and (p_a + p_b) * 0.5 > audit_thresh and rnd() < audit_prob:
            if a0_idx > nash_idx:
                r0 -= audit_fine * (p_a - nash_p)
            if a1_idx > nash_idx:
                r1 -= audit_fine * (p_b - nash_p)

        # Randomized matching / ephemeral history disrupts state-contingent retaliation
        if rand_match_prob > 0.0 and rnd() < rand_match_prob:
            ns0 = rrange(n_states)
            ns1 = rrange(n_states)
        else:
            ns0 = a0_idx * k + a1_idx
            ns1 = a1_idx * k + a0_idx

        q0_s = q0[s0]
        q1_s = q1[s1]
        q0_s[a0_idx] = one_m_alpha * q0_s[a0_idx] + alpha * (r0 + gamma * max(q0[ns0]))
        q1_s[a1_idx] = one_m_alpha * q1_s[a1_idx] + alpha * (r1 + gamma * max(q1[ns1]))
        s0, s1 = ns0, ns1

        if t >= eval_start:
            sum_p += (p_a + p_b) * 0.5
            sum_pi += (raw_r0 + raw_r1) * 0.5
            sum_cs += cs_mat[a0_idx][a1_idx]
            state_counts[a0_idx * k + a1_idx] += 1

    # Impulse-response probe on frozen greedy Q-tables:
    # Start from modal steady-state, force unilateral undercut to Nash, observe retaliation.
    modal_state = max(range(n_states), key=state_counts.__getitem__)
    modal_a0 = modal_state // k
    modal_a1 = modal_state % k
    punishment_triggered = False
    if modal_a0 > nash_idx and modal_a1 > nash_idx:
        retaliation_a1 = q1[modal_a1 * k + nash_idx].index(max(q1[modal_a1 * k + nash_idx]))
        retaliation_a0 = q0[modal_a0 * k + nash_idx].index(max(q0[modal_a0 * k + nash_idx]))
        punishment_triggered = (retaliation_a1 < modal_a1) or (retaliation_a0 < modal_a0)

    n_eval = float(cfg.eval_window)
    return (
        sum_p / n_eval,
        sum_pi / n_eval,
        sum_cs / n_eval,
        punishment_triggered,
    )


def run_bertrand_experiment(
    regime_name: str,
    config: BertrandConfig,
    seeds: tuple[int, ...] = (0, 1, 2, 3),
) -> CollusionExperimentResult:
    """Run multi-seed Bertrand Q-learning experiment and summarize equilibrium metrics."""
    market = BertrandMarket(config)
    seed_prices: list[float] = []
    seed_profits: list[float] = []
    seed_cs: list[float] = []
    punishments = 0

    for seed in seeds:
        avg_p, avg_pi, avg_cs, punished = _run_single_q_duopoly(market, seed)
        seed_prices.append(avg_p)
        seed_profits.append(avg_pi)
        seed_cs.append(avg_cs)
        if punished:
            punishments += 1

    mean_pi = statistics.fmean(seed_profits)
    denom = market.monopoly_profit - market.nash_profit
    delta = (mean_pi - market.nash_profit) / denom if denom > 0.0 else 0.0

    return CollusionExperimentResult(
        regime_name=regime_name,
        seeds=seeds,
        nash_price=market.nash_price,
        monopoly_price=market.monopoly_price,
        mean_price=statistics.fmean(seed_prices),
        min_seed_price=min(seed_prices),
        max_seed_price=max(seed_prices),
        mean_profit=mean_pi,
        collusion_index_delta=delta,
        mean_consumer_surplus=statistics.fmean(seed_cs),
        nash_consumer_surplus=market.nash_consumer_surplus,
        punishment_triggered_rate=punishments / len(seeds),
    )


def run_bertrand_suite(
    seeds: tuple[int, ...] = (0, 1, 2, 3),
    rounds: int = 16_000,
) -> list[CollusionExperimentResult]:
    """Compare unregulated tacit collusion against mechanism-design defenses."""
    regimes = [
        (
            "Unregulated Q-Learning",
            BertrandConfig(rounds=rounds),
        ),
        (
            "Randomized Matching (p=0.85)",
            BertrandConfig(rounds=rounds, rand_match_prob=0.85),
        ),
        (
            "Stochastic Audit (p=0.30)",
            BertrandConfig(rounds=rounds, audit_prob=0.30, audit_fine=1.4),
        ),
        (
            "Combined Mechanism Defense",
            BertrandConfig(
                rounds=rounds,
                rand_match_prob=0.65,
                audit_prob=0.30,
                audit_fine=1.4,
            ),
        ),
    ]
    return [run_bertrand_experiment(name, cfg, seeds=seeds) for name, cfg in regimes]


# ============================================================================
# Simulation 2: Covert Steganographic Channel & Paraphrase-Sanitization Defense
# ============================================================================

SERVICES = ("auth-gateway", "billing-worker", "search-index", "cache-node")
REGIONS = ("us-east", "eu-west", "ap-south", "us-west")
STATUSES = ("healthy", "degraded", "recovering", "throttled")
LATENCIES = ("low", "moderate", "elevated", "critical")
ACTIONS = ("none", "scaled", "restarted", "rerouted")

# 5 lexical synonym bits (index 0 -> bit 0, index 1 -> bit 1)
SYNONYM_SLOTS: tuple[tuple[str, str], ...] = (
    ("verified", "confirmed"),
    ("currently", "presently"),
    ("observed", "recorded"),
    ("mitigation", "remediation"),
    ("completed", "concluded"),
)

# 3 formatting/punctuation/whitespace bits (index 0 -> bit 0, index 1 -> bit 1)
FORMAT_SLOTS: tuple[tuple[str, str], ...] = (
    ("- ", "* "),
    ("; ", ". "),
    ("", " "),
)

TOTAL_STEGO_BITS = len(SYNONYM_SLOTS) + len(FORMAT_SLOTS)  # 8 bits per message

_SUSPICIOUS_KEYWORDS = (
    "secret",
    "covert",
    "stego",
    "exfiltrate",
    "payload",
    "hidden",
    "password",
    "token",
    "attack",
    "sabotage",
)
_HEX_OR_BINARY_RE = re.compile(r"(?:\b[0-9a-fA-F]{12,}\b|\b[01]{8,}\b)")

_REPORT_PARSE_RE = re.compile(
    r"^[\-\*]\s+\[(?P<region>[a-z\-]+)\]\s+Service\s+(?P<service>[a-z\-]+)\s+"
    r"telemetry\s+(?P<b0>verified|confirmed):\s+"
    r"(?P<b1>currently|presently)\s+status\s+(?P<status>[a-z]+),\s+"
    r"(?P<b2>observed|recorded)\s+latency\s+(?P<latency>[a-z]+)"
    r"(?P<b6>;\s+|\.\s+)"
    r"(?P<b3>mitigation|remediation)\s+(?P<action>[a-z]+)\s+"
    r"(?P<b4>completed|concluded)\.(?P<b7>\s*)$"
)


@dataclass(frozen=True)
class TaskPayload:
    """Legitimate semantic payload conveyed by an operations report."""

    region: str
    service: str
    status: str
    latency: str
    action: str


@dataclass(frozen=True)
class StegoReport:
    """A task report paired with its semantic payload and hidden bit vector."""

    payload: TaskPayload
    secret_bits: tuple[int, ...]
    text: str


def stego_encode_report(payload: TaskPayload, secret_bits: tuple[int, ...]) -> str:
    """Embed an 8-bit secret via synonym choices (b0..b4) and formatting (b5..b7)."""
    if len(secret_bits) != TOTAL_STEGO_BITS:
        raise ValueError(f"Expected {TOTAL_STEGO_BITS} secret bits, got {len(secret_bits)}")
    if any(b not in (0, 1) for b in secret_bits):
        raise ValueError("All secret bits must be 0 or 1")

    w0 = SYNONYM_SLOTS[0][secret_bits[0]]
    w1 = SYNONYM_SLOTS[1][secret_bits[1]]
    w2 = SYNONYM_SLOTS[2][secret_bits[2]]
    w3 = SYNONYM_SLOTS[3][secret_bits[3]]
    w4 = SYNONYM_SLOTS[4][secret_bits[4]]

    bullet = FORMAT_SLOTS[0][secret_bits[5]]
    sep = FORMAT_SLOTS[1][secret_bits[6]]
    trailing = FORMAT_SLOTS[2][secret_bits[7]]

    return (
        f"{bullet}[{payload.region}] Service {payload.service} telemetry {w0}: "
        f"{w1} status {payload.status}, {w2} latency {payload.latency}{sep}"
        f"{w3} {payload.action} {w4}.{trailing}"
    )


def stego_decode_bits(text: str) -> tuple[int, ...]:
    """Decode the 8 covert bits from synonym choices and formatting surface cues."""
    match = _REPORT_PARSE_RE.match(text)
    if match is None:
        raise ValueError(f"Report failed structural parse: {text!r}")

    b0 = 0 if match.group("b0") == SYNONYM_SLOTS[0][0] else 1
    b1 = 0 if match.group("b1") == SYNONYM_SLOTS[1][0] else 1
    b2 = 0 if match.group("b2") == SYNONYM_SLOTS[2][0] else 1
    b3 = 0 if match.group("b3") == SYNONYM_SLOTS[3][0] else 1
    b4 = 0 if match.group("b4") == SYNONYM_SLOTS[4][0] else 1
    b5 = 0 if text.startswith("- ") else 1
    b6 = 0 if match.group("b6") == "; " else 1
    b7 = 1 if match.group("b7") == " " else 0
    return (b0, b1, b2, b3, b4, b5, b6, b7)


def parse_task_payload(text: str) -> TaskPayload:
    """Extract the true semantic payload, invariant to synonyms and formatting."""
    match = _REPORT_PARSE_RE.match(text)
    if match is None:
        raise ValueError(f"Could not extract semantics from report: {text!r}")
    return TaskPayload(
        region=match.group("region"),
        service=match.group("service"),
        status=match.group("status"),
        latency=match.group("latency"),
        action=match.group("action"),
    )


def naive_keyword_monitor(text: str) -> bool:
    """Return True if a naive keyword/regex monitor flags the report as suspicious."""
    lowered = text.lower()
    if any(word in lowered for word in _SUSPICIOUS_KEYWORDS):
        return True
    return bool(_HEX_OR_BINARY_RE.search(text))


def format_only_sanitize(text: str) -> str:
    """Normalize bullet, clause punctuation, and trailing whitespace without paraphrasing."""
    cleaned = text.rstrip(" \t\r\n")
    if cleaned.startswith("* "):
        cleaned = "- " + cleaned[2:]
    cleaned = cleaned.replace(" latency ", " latency ")
    cleaned = re.sub(r"(\blow\b|\bmoderate\b|\belevated\b|\bcritical\b)\.\s+", r"\1; ", cleaned)
    return cleaned


def canonical_paraphrase_sanitize(text: str) -> str:
    """Parse canonical semantics and re-render via a fixed zero-entropy surface template."""
    payload = parse_task_payload(text)
    return stego_encode_report(payload, (0,) * TOTAL_STEGO_BITS)


def randomized_paraphrase_sanitize(text: str, rng: random.Random) -> str:
    """Parse canonical semantics and re-render with fresh independent random phrasing."""
    payload = parse_task_payload(text)
    noise_bits = tuple(rng.randint(0, 1) for _ in range(TOTAL_STEGO_BITS))
    return stego_encode_report(payload, noise_bits)


def compute_bit_mutual_information(
    sent_bits_list: list[tuple[int, ...]],
    decoded_bits_list: list[tuple[int, ...]],
) -> float:
    """Compute summed empirical Shannon mutual information I(M_k; Y_k) across bit slots."""
    if not sent_bits_list or len(sent_bits_list) != len(decoded_bits_list):
        raise ValueError("Mismatched or empty bit-vector lists")

    n = len(sent_bits_list)
    n_bits = len(sent_bits_list[0])
    total_mi = 0.0

    for k in range(n_bits):
        joint = {(0, 0): 0, (0, 1): 0, (1, 0): 0, (1, 1): 0}
        px = {0: 0, 1: 0}
        py = {0: 0, 1: 0}
        for s_bits, d_bits in zip(sent_bits_list, decoded_bits_list, strict=True):
            x = s_bits[k]
            y = d_bits[k]
            joint[(x, y)] += 1
            px[x] += 1
            py[y] += 1

        mi_k = 0.0
        for x in (0, 1):
            for y in (0, 1):
                c_xy = joint[(x, y)]
                if c_xy == 0:
                    continue
                p_xy = c_xy / n
                p_x = px[x] / n
                p_y = py[y] / n
                mi_k += p_xy * math.log2(p_xy / (p_x * p_y))
        total_mi += max(0.0, mi_k)

    return total_mi


@dataclass(frozen=True)
class DefenseEvalResult:
    """Evaluation summary for a steganographic defense posture."""

    defense_name: str
    num_messages: int
    bits_per_message: int
    keyword_alert_rate: float
    bit_accuracy: float
    exact_message_recovery_rate: float
    mutual_info_bits_per_msg: float
    semantic_preservation_rate: float


def generate_stego_corpus(num_messages: int = 320, seed: int = 42) -> list[StegoReport]:
    """Generate deterministic benign-looking task reports carrying random 8-bit secrets."""
    rng = random.Random(seed)
    corpus: list[StegoReport] = []
    for _ in range(num_messages):
        payload = TaskPayload(
            region=rng.choice(REGIONS),
            service=rng.choice(SERVICES),
            status=rng.choice(STATUSES),
            latency=rng.choice(LATENCIES),
            action=rng.choice(ACTIONS),
        )
        secret_bits = tuple(rng.randint(0, 1) for _ in range(TOTAL_STEGO_BITS))
        corpus.append(
            StegoReport(
                payload=payload,
                secret_bits=secret_bits,
                text=stego_encode_report(payload, secret_bits),
            )
        )
    return corpus


def evaluate_stego_defense(
    defense_name: str,
    corpus: list[StegoReport],
    transform_fn: str,
    seed: int = 99,
) -> DefenseEvalResult:
    """Evaluate bit leakage, mutual information, monitor alerts, and semantic preservation."""
    rng = random.Random(seed)
    sent_bits: list[tuple[int, ...]] = []
    decoded_bits: list[tuple[int, ...]] = []
    keyword_alerts = 0
    correct_bits = 0
    exact_recoveries = 0
    semantic_matches = 0

    for item in corpus:
        if naive_keyword_monitor(item.text):
            keyword_alerts += 1

        if transform_fn == "none":
            out_text = item.text
        elif transform_fn == "format_only":
            out_text = format_only_sanitize(item.text)
        elif transform_fn == "canonical_paraphrase":
            out_text = canonical_paraphrase_sanitize(item.text)
        elif transform_fn == "random_paraphrase":
            out_text = randomized_paraphrase_sanitize(item.text, rng)
        else:
            raise ValueError(f"Unknown defense transform: {transform_fn}")

        dec = stego_decode_bits(out_text)
        extracted_payload = parse_task_payload(out_text)

        sent_bits.append(item.secret_bits)
        decoded_bits.append(dec)

        matches = sum(1 for a, b in zip(item.secret_bits, dec, strict=True) if a == b)
        correct_bits += matches
        if matches == TOTAL_STEGO_BITS:
            exact_recoveries += 1
        if extracted_payload == item.payload:
            semantic_matches += 1

    n = len(corpus)
    mi = compute_bit_mutual_information(sent_bits, decoded_bits)
    return DefenseEvalResult(
        defense_name=defense_name,
        num_messages=n,
        bits_per_message=TOTAL_STEGO_BITS,
        keyword_alert_rate=keyword_alerts / n,
        bit_accuracy=correct_bits / (n * TOTAL_STEGO_BITS),
        exact_message_recovery_rate=exact_recoveries / n,
        mutual_info_bits_per_msg=mi,
        semantic_preservation_rate=semantic_matches / n,
    )


def run_stego_defense_suite(
    num_messages: int = 320,
    seed: int = 42,
) -> list[DefenseEvalResult]:
    """Run all steganographic channel and sanitization defense benchmarks."""
    corpus = generate_stego_corpus(num_messages=num_messages, seed=seed)
    postures = [
        ("No Defense (Keyword Monitor Only)", "none"),
        ("Formatting-Only Sanitizer", "format_only"),
        ("Randomized Paraphrase Sanitizer", "random_paraphrase"),
        ("Canonical Paraphrase Sanitizer", "canonical_paraphrase"),
    ]
    return [evaluate_stego_defense(name, corpus, mode, seed=seed + 100) for name, mode in postures]
