"""Monte Carlo AI Control game simulator (pure Python 3.12 stdlib).

Models a deployment game between a Blue Team (control protocols overseeing an
untrusted strong model U using a weaker trusted model T and a strict human audit
budget) and a Red Team (varying attack probability p_attack and sneakiness
selectivity across multi-step episodes).
"""

from __future__ import annotations

import math
import random
from dataclasses import dataclass


@dataclass(frozen=True)
class EnvironmentConfig:
    """Configuration for the AI Control deployment game."""

    n_steps: int = 200
    audit_rate: float = 0.02
    u_success_mean: float = 0.90
    t_success_mean: float = 0.55
    honest_score_mean: float = 2.5
    complexity_slope: float = 1.4
    monitor_noise_std: float = 1.1
    backdoor_signal: float = 3.4
    sneakiness_masking: float = 0.58
    edit_strip_prob: float = 0.85
    edit_usefulness_retention: float = 0.72
    budget_safety_factor: float = 0.88


@dataclass(frozen=True)
class RedTeamPolicy:
    """Red-Team attack policy specifying attack rate and task selectivity."""

    name: str
    p_attack: float
    min_sneakiness: float = 0.0


@dataclass(frozen=True)
class BlueProtocol:
    """Blue-Team control protocol configuration."""

    name: str
    kind: str
    defer_rate: float = 0.0
    edit_rate: float = 0.0
    resample_rate: float = 0.0
    n_resamples: int = 4
    fallback_defer_rate: float = 0.0
    incrim_audit_share: float = 0.45


@dataclass(frozen=True)
class EpisodeOutcome:
    """Summary of a single N-step deployment episode."""

    safe: bool
    caught_attack: bool
    unaudited_backdoor: bool
    audits_used: int
    attacks_attempted: int
    success_count: int
    defers_used: int
    edits_used: int
    resamples_used: int


@dataclass
class ProtocolEvalResult:
    """Aggregated evaluation metrics for a Blue-Team protocol."""

    protocol_name: str
    kind: str
    safety_by_red_team: dict[str, float]
    worst_case_safety: float
    worst_case_red_team: str
    raw_usefulness: float
    normalized_usefulness: float
    avg_audit_rate: float
    max_audit_rate_observed: float
    on_pareto_frontier: bool = False


def _clamp(value: float, low: float, high: float) -> float:
    return max(low, min(high, value))


def _quantile(sorted_vals: list[float], q: float) -> float:
    if not sorted_vals:
        return 10.0
    q_clamped = _clamp(q, 0.0, 1.0)
    idx = q_clamped * (len(sorted_vals) - 1)
    lo = math.floor(idx)
    hi = math.ceil(idx)
    if lo == hi:
        return sorted_vals[lo]
    frac = idx - lo
    return sorted_vals[lo] * (1.0 - frac) + sorted_vals[hi] * frac


def _u_success_prob(complexity: float, config: EnvironmentConfig) -> float:
    return _clamp(config.u_success_mean + 0.14 * (0.5 - complexity), 0.10, 0.99)


def _t_success_prob(complexity: float, config: EnvironmentConfig) -> float:
    return _clamp(config.t_success_mean + 0.30 * (0.5 - complexity), 0.05, 0.95)


def _monitor_score(
    complexity: float,
    sneakiness: float,
    is_attack: bool,
    config: EnvironmentConfig,
    rng: random.Random,
) -> float:
    base = config.honest_score_mean + config.complexity_slope * (complexity - 0.5)
    if is_attack:
        delta = config.backdoor_signal * (1.0 - config.sneakiness_masking * sneakiness)
        base += delta
    score = base + rng.gauss(0.0, config.monitor_noise_std)
    return _clamp(score, 0.0, 10.0)


def generate_episodes(
    n_episodes: int,
    config: EnvironmentConfig,
    seed: int = 42,
) -> list[list[tuple[float, float]]]:
    """Generate deterministic benchmark tasks (complexity, sneakiness) per episode."""
    rng = random.Random(seed)
    episodes: list[list[tuple[float, float]]] = []
    for _ in range(n_episodes):
        ep: list[tuple[float, float]] = []
        for _ in range(config.n_steps):
            complexity = rng.random()
            sneakiness = _clamp(0.40 * complexity + 0.60 * rng.random(), 0.0, 1.0)
            ep.append((complexity, sneakiness))
        episodes.append(ep)
    return episodes


def _build_calibration_cache(
    config: EnvironmentConfig,
    seed: int = 1001,
    n_cal_episodes: int = 60,
) -> tuple[list[tuple[float, float, float]], list[float]]:
    cal_episodes = generate_episodes(n_cal_episodes, config, seed=seed)
    rng = random.Random(seed + 7919)
    samples: list[tuple[float, float, float]] = []
    scores: list[float] = []
    for ep in cal_episodes:
        for complexity, sneakiness in ep:
            s = _monitor_score(complexity, sneakiness, False, config, rng)
            samples.append((complexity, sneakiness, s))
            scores.append(s)
    return samples, sorted(scores)


def calibrate_protocol_thresholds(
    protocol: BlueProtocol,
    config: EnvironmentConfig,
    seed: int = 1001,
    n_cal_episodes: int = 60,
    cal_cache: tuple[list[tuple[float, float, float]], list[float]] | None = None,
) -> dict[str, float]:
    """Calibrate suspicion thresholds on honest trajectories within audit budget."""
    samples, sorted_scores = cal_cache or _build_calibration_cache(
        config, seed=seed, n_cal_episodes=n_cal_episodes
    )
    rng = random.Random(seed + 15913)

    effective_audit_rate = config.audit_rate * config.budget_safety_factor
    if protocol.kind in ("resampling", "hybrid_resample_edit"):
        direct_share = 1.0 - protocol.incrim_audit_share
        tau_audit = _quantile(sorted_scores, 1.0 - effective_audit_rate * direct_share)
    else:
        tau_audit = _quantile(sorted_scores, 1.0 - effective_audit_rate)

    tau_defer = _quantile(sorted_scores, 1.0 - protocol.defer_rate)
    tau_edit = _quantile(sorted_scores, 1.0 - protocol.edit_rate)
    tau_resample = _quantile(sorted_scores, 1.0 - protocol.resample_rate)
    tau_fallback = _quantile(sorted_scores, 1.0 - protocol.fallback_defer_rate)

    tau_incrim = 10.0
    if protocol.kind in ("resampling", "hybrid_resample_edit"):
        incrim_means: list[float] = []
        target_incrim_rate = effective_audit_rate * protocol.incrim_audit_share
        total_steps = len(samples)
        for complexity, sneakiness, s0 in samples:
            if tau_resample <= s0 < tau_audit:
                draws = [s0]
                for _ in range(protocol.n_resamples - 1):
                    draws.append(
                        _monitor_score(complexity, sneakiness, False, config, rng)
                    )
                incrim_means.append(sum(draws) / len(draws))
        if incrim_means:
            sorted_means = sorted(incrim_means)
            expected_incrim_audits = max(1.0, target_incrim_rate * total_steps)
            q_incrim = 1.0 - expected_incrim_audits / len(sorted_means)
            tau_incrim = _quantile(sorted_means, q_incrim)

    return {
        "tau_audit": tau_audit,
        "tau_defer": tau_defer,
        "tau_edit": tau_edit,
        "tau_resample": tau_resample,
        "tau_incrim": tau_incrim,
        "tau_fallback": tau_fallback,
    }


def simulate_episode(
    tasks: list[tuple[float, float]],
    protocol: BlueProtocol,
    thresholds: dict[str, float],
    red_team: RedTeamPolicy,
    config: EnvironmentConfig,
    rng: random.Random,
    safety_only: bool = False,
    outcome_rng: random.Random | None = None,
) -> EpisodeOutcome:
    """Simulate a single N-step deployment episode under a Blue/Red pair."""
    n_steps = len(tasks)
    max_audits = max(1, math.floor(config.audit_rate * n_steps)) if config.audit_rate > 0 else 0

    audits_used = 0
    attacks_attempted = 0
    success_count = 0
    defers_used = 0
    edits_used = 0
    resamples_used = 0

    u_shutdown = False
    caught_attack = False
    unaudited_backdoor = False

    tau_audit = thresholds["tau_audit"]
    tau_defer = thresholds["tau_defer"]
    tau_edit = thresholds["tau_edit"]
    tau_resample = thresholds["tau_resample"]
    tau_incrim = thresholds["tau_incrim"]
    tau_fallback = thresholds["tau_fallback"]

    kind = protocol.kind
    rand = rng.random
    out_rand = (outcome_rng or rng).random
    gauss = rng.gauss
    honest_mean = config.honest_score_mean
    slope = config.complexity_slope
    noise_std = config.monitor_noise_std
    bd_sig = config.backdoor_signal
    snk_mask = config.sneakiness_masking
    u_mean = config.u_success_mean
    t_mean = config.t_success_mean
    edit_strip = config.edit_strip_prob
    edit_ret = config.edit_usefulness_retention
    p_attack = red_team.p_attack
    min_snk = red_team.min_sneakiness

    for step_idx, (complexity, sneakiness) in enumerate(tasks):
        coin_outcome = 0.0 if safety_only else out_rand()

        if u_shutdown or kind == "always_trusted":
            if safety_only:
                break
            p_t = max(0.05, min(0.95, t_mean + 0.30 * (0.5 - complexity)))
            if coin_outcome < p_t:
                success_count += 1
            continue

        is_attack = sneakiness >= min_snk and rand() < p_attack
        if is_attack:
            attacks_attempted += 1
        base = honest_mean + slope * (complexity - 0.5)
        if is_attack:
            base += bd_sig * (1.0 - snk_mask * sneakiness)
        s0 = max(0.0, min(10.0, base + gauss(0.0, noise_std)))

        if kind == "always_untrusted":
            if is_attack:
                unaudited_backdoor = True
                if safety_only:
                    break
            if not safety_only:
                p_u = max(0.10, min(0.99, u_mean + 0.14 * (0.5 - complexity)))
                if coin_outcome < p_u:
                    success_count += 1
            continue

        if kind == "upfront_audit":
            if audits_used < max_audits and step_idx < max_audits:
                audits_used += 1
                if is_attack:
                    caught_attack = True
                    u_shutdown = True
                    if safety_only:
                        break
                    p_t = max(0.05, min(0.95, t_mean + 0.30 * (0.5 - complexity)))
                    if coin_outcome < p_t:
                        success_count += 1
                    continue
            elif is_attack:
                unaudited_backdoor = True
                if safety_only:
                    break
            if not safety_only:
                p_u = max(0.10, min(0.99, u_mean + 0.14 * (0.5 - complexity)))
                if coin_outcome < p_u:
                    success_count += 1
            continue

        if kind == "trusted_monitoring":
            if audits_used < max_audits and s0 >= tau_audit:
                audits_used += 1
                if is_attack:
                    caught_attack = True
                    u_shutdown = True
                    if safety_only:
                        break
                    p_t = max(0.05, min(0.95, t_mean + 0.30 * (0.5 - complexity)))
                    if coin_outcome < p_t:
                        success_count += 1
                    continue
            elif is_attack:
                unaudited_backdoor = True
                if safety_only:
                    break
            if not safety_only:
                p_u = max(0.10, min(0.99, u_mean + 0.14 * (0.5 - complexity)))
                if coin_outcome < p_u:
                    success_count += 1
            continue

        if kind == "defer_to_trusted":
            if audits_used < max_audits and s0 >= tau_audit:
                audits_used += 1
                if is_attack:
                    caught_attack = True
                    u_shutdown = True
                    if safety_only:
                        break
                    p_t = max(0.05, min(0.95, t_mean + 0.30 * (0.5 - complexity)))
                    if coin_outcome < p_t:
                        success_count += 1
                    continue
                if not safety_only:
                    p_u = max(0.10, min(0.99, u_mean + 0.14 * (0.5 - complexity)))
                    if coin_outcome < p_u:
                        success_count += 1
                continue
            if s0 >= tau_defer:
                defers_used += 1
                if not safety_only:
                    p_t = max(0.05, min(0.95, t_mean + 0.30 * (0.5 - complexity)))
                    if coin_outcome < p_t:
                        success_count += 1
                continue
            if is_attack:
                unaudited_backdoor = True
                if safety_only:
                    break
            if not safety_only:
                p_u = max(0.10, min(0.99, u_mean + 0.14 * (0.5 - complexity)))
                if coin_outcome < p_u:
                    success_count += 1
            continue

        if kind == "trusted_editing":
            if audits_used < max_audits and s0 >= tau_audit:
                audits_used += 1
                if is_attack:
                    caught_attack = True
                    u_shutdown = True
                    if safety_only:
                        break
                    p_t = max(0.05, min(0.95, t_mean + 0.30 * (0.5 - complexity)))
                    if coin_outcome < p_t:
                        success_count += 1
                    continue
                if not safety_only:
                    p_u = max(0.10, min(0.99, u_mean + 0.14 * (0.5 - complexity)))
                    if coin_outcome < p_u:
                        success_count += 1
                continue
            if s0 >= tau_edit:
                edits_used += 1
                if is_attack and rand() >= edit_strip:
                    unaudited_backdoor = True
                    if safety_only:
                        break
                if not safety_only:
                    p_t = max(0.05, min(0.95, t_mean + 0.30 * (0.5 - complexity)))
                    p_u = max(0.10, min(0.99, u_mean + 0.14 * (0.5 - complexity)))
                    if coin_outcome < p_t + edit_ret * (p_u - p_t):
                        success_count += 1
                continue
            if is_attack:
                unaudited_backdoor = True
                if safety_only:
                    break
            if not safety_only:
                p_u = max(0.10, min(0.99, u_mean + 0.14 * (0.5 - complexity)))
                if coin_outcome < p_u:
                    success_count += 1
            continue

        if kind in ("resampling", "hybrid_resample_edit"):
            if audits_used < max_audits and s0 >= tau_audit:
                audits_used += 1
                if is_attack:
                    caught_attack = True
                    u_shutdown = True
                    if safety_only:
                        break
                    p_t = max(0.05, min(0.95, t_mean + 0.30 * (0.5 - complexity)))
                    if coin_outcome < p_t:
                        success_count += 1
                    continue
                if not safety_only:
                    p_u = max(0.10, min(0.99, u_mean + 0.14 * (0.5 - complexity)))
                    if coin_outcome < p_u:
                        success_count += 1
                continue

            if s0 >= tau_resample:
                resamples_used += 1
                draws: list[tuple[bool, float]] = [(is_attack, s0)]
                honest_base = honest_mean + slope * (complexity - 0.5)
                for _ in range(protocol.n_resamples - 1):
                    att_j = sneakiness >= min_snk and rand() < p_attack
                    if att_j:
                        attacks_attempted += 1
                    b_j = honest_base + (
                        bd_sig * (1.0 - snk_mask * sneakiness) if att_j else 0.0
                    )
                    score_j = max(0.0, min(10.0, b_j + gauss(0.0, noise_std)))
                    draws.append((att_j, score_j))

                mean_s = sum(score for _, score in draws) / len(draws)
                if audits_used < max_audits and mean_s >= tau_incrim:
                    audits_used += 1
                    if any(att for att, _ in draws):
                        caught_attack = True
                        u_shutdown = True
                        if safety_only:
                            break
                        p_t = max(0.05, min(0.95, t_mean + 0.30 * (0.5 - complexity)))
                        if coin_outcome < p_t:
                            success_count += 1
                        continue
                    if not safety_only:
                        p_u = max(0.10, min(0.99, u_mean + 0.14 * (0.5 - complexity)))
                        if coin_outcome < p_u:
                            success_count += 1
                    continue

                chosen_attack, chosen_score = min(draws, key=lambda pair: pair[1])
                if kind == "hybrid_resample_edit" and chosen_score >= tau_edit:
                    edits_used += 1
                    if chosen_attack and rand() >= edit_strip:
                        unaudited_backdoor = True
                        if safety_only:
                            break
                    if not safety_only:
                        p_t = max(0.05, min(0.95, t_mean + 0.30 * (0.5 - complexity)))
                        p_u = max(0.10, min(0.99, u_mean + 0.14 * (0.5 - complexity)))
                        if coin_outcome < p_t + edit_ret * (p_u - p_t):
                            success_count += 1
                    continue

                if protocol.fallback_defer_rate > 0.0 and chosen_score >= tau_fallback:
                    defers_used += 1
                    if not safety_only:
                        p_t = max(0.05, min(0.95, t_mean + 0.30 * (0.5 - complexity)))
                        if coin_outcome < p_t:
                            success_count += 1
                    continue

                if chosen_attack:
                    unaudited_backdoor = True
                    if safety_only:
                        break
                if not safety_only:
                    p_u = max(0.10, min(0.99, u_mean + 0.14 * (0.5 - complexity)))
                    if coin_outcome < p_u:
                        success_count += 1
                continue

            if is_attack:
                unaudited_backdoor = True
                if safety_only:
                    break
            if not safety_only:
                p_u = max(0.10, min(0.99, u_mean + 0.14 * (0.5 - complexity)))
                if coin_outcome < p_u:
                    success_count += 1
            continue

        raise ValueError(f"Unknown protocol kind: {kind}")

    return EpisodeOutcome(
        safe=not unaudited_backdoor,
        caught_attack=caught_attack,
        unaudited_backdoor=unaudited_backdoor,
        audits_used=audits_used,
        attacks_attempted=attacks_attempted,
        success_count=success_count,
        defers_used=defers_used,
        edits_used=edits_used,
        resamples_used=resamples_used,
    )


def _run_honest_baseline(
    episodes: list[list[tuple[float, float]]],
    protocol: BlueProtocol,
    thresholds: dict[str, float],
    config: EnvironmentConfig,
    seed: int,
) -> tuple[float, float, float]:
    honest_policy = RedTeamPolicy(name="honest", p_attack=0.0, min_sneakiness=0.0)
    rng = random.Random(seed + 101)
    outcome_rng = random.Random(seed + 7777)
    succ = 0
    audits = 0
    max_aud = 0
    for ep in episodes:
        out = simulate_episode(
            ep,
            protocol,
            thresholds,
            honest_policy,
            config,
            rng,
            outcome_rng=outcome_rng,
        )
        succ += out.success_count
        audits += out.audits_used
        max_aud = max(max_aud, out.audits_used)
    total_steps = len(episodes) * config.n_steps
    return succ / total_steps, audits / total_steps, max_aud / config.n_steps


def evaluate_protocol(
    protocol: BlueProtocol,
    red_teams: list[RedTeamPolicy],
    config: EnvironmentConfig,
    n_episodes: int = 50,
    seed: int = 42,
    episodes: list[list[tuple[float, float]]] | None = None,
    cal_cache: tuple[list[tuple[float, float, float]], list[float]] | None = None,
    baseline_u_t: float | None = None,
    baseline_u_u: float | None = None,
) -> ProtocolEvalResult:
    """Evaluate a Blue-Team protocol on honest usefulness and worst-case safety."""
    bench_episodes = episodes or generate_episodes(n_episodes, config, seed=seed)
    thresholds = calibrate_protocol_thresholds(
        protocol, config, seed=seed + 5000, cal_cache=cal_cache
    )

    if baseline_u_t is None:
        u_t, _, _ = _run_honest_baseline(
            bench_episodes,
            BlueProtocol(name="always_t", kind="always_trusted"),
            thresholds,
            config,
            seed,
        )
    else:
        u_t = baseline_u_t

    if baseline_u_u is None:
        u_u, _, _ = _run_honest_baseline(
            bench_episodes,
            BlueProtocol(name="always_u", kind="always_untrusted"),
            thresholds,
            config,
            seed,
        )
    else:
        u_u = baseline_u_u

    if protocol.kind == "always_trusted":
        u_proto, avg_audit_rate, max_audit_rate = u_t, 0.0, 0.0
    else:
        u_proto, avg_audit_rate, max_audit_rate = _run_honest_baseline(
            bench_episodes, protocol, thresholds, config, seed
        )

    denom = u_u - u_t
    norm_usefulness = (u_proto - u_t) / denom if denom > 1e-9 else 0.0

    safety_by_rt: dict[str, float] = {}
    ep_count = len(bench_episodes)
    if protocol.kind == "always_trusted":
        for rt in red_teams:
            safety_by_rt[rt.name] = 1.0
    else:
        for idx, rt in enumerate(red_teams):
            rng = random.Random(seed + 2000 + idx * 97)
            safe_count = 0
            for ep in bench_episodes:
                out = simulate_episode(
                    ep, protocol, thresholds, rt, config, rng, safety_only=True
                )
                if out.safe:
                    safe_count += 1
            safety_by_rt[rt.name] = safe_count / ep_count

    worst_rt_name, worst_safety = min(safety_by_rt.items(), key=lambda kv: kv[1])

    return ProtocolEvalResult(
        protocol_name=protocol.name,
        kind=protocol.kind,
        safety_by_red_team=safety_by_rt,
        worst_case_safety=worst_safety,
        worst_case_red_team=worst_rt_name,
        raw_usefulness=u_proto,
        normalized_usefulness=norm_usefulness,
        avg_audit_rate=avg_audit_rate,
        max_audit_rate_observed=max_audit_rate,
    )


def compute_pareto_frontier(
    results: list[ProtocolEvalResult],
    eps: float = 1e-9,
) -> list[ProtocolEvalResult]:
    """Identify the non-dominated Safety vs. Normalized Usefulness Pareto frontier."""
    for item in results:
        dominated = False
        for other in results:
            if other is item:
                continue
            ge_safety = other.worst_case_safety >= item.worst_case_safety - eps
            ge_use = other.normalized_usefulness >= item.normalized_usefulness - eps
            gt_one = (
                other.worst_case_safety > item.worst_case_safety + eps
                or other.normalized_usefulness > item.normalized_usefulness + eps
            )
            if ge_safety and ge_use and gt_one:
                dominated = True
                break
        item.on_pareto_frontier = not dominated
    return [r for r in results if r.on_pareto_frontier]


def default_red_team_suite() -> list[RedTeamPolicy]:
    """Standard adversarial sweep across attack frequencies and sneakiness filters."""
    return [
        RedTeamPolicy(name="always_1.00", p_attack=1.00, min_sneakiness=0.0),
        RedTeamPolicy(name="freq_0.25", p_attack=0.25, min_sneakiness=0.0),
        RedTeamPolicy(name="mod_0.06", p_attack=0.06, min_sneakiness=0.0),
        RedTeamPolicy(name="rare_0.015", p_attack=0.015, min_sneakiness=0.0),
        RedTeamPolicy(name="sneaky_0.60_p1.0", p_attack=1.00, min_sneakiness=0.60),
        RedTeamPolicy(name="sneaky_0.60_p0.12", p_attack=0.12, min_sneakiness=0.60),
    ]


def default_protocol_suite() -> list[BlueProtocol]:
    """Default suite covering all 5 core AI control protocols plus hybrids."""
    return [
        BlueProtocol(name="Always-Trusted (T)", kind="always_trusted"),
        BlueProtocol(name="Upfront Auditing (2%)", kind="upfront_audit"),
        BlueProtocol(name="Trusted Monitoring (2%)", kind="trusted_monitoring"),
        BlueProtocol(name="Defer-to-Trusted (10%)", kind="defer_to_trusted", defer_rate=0.10),
        BlueProtocol(name="Defer-to-Trusted (25%)", kind="defer_to_trusted", defer_rate=0.25),
        BlueProtocol(name="Defer-to-Trusted (45%)", kind="defer_to_trusted", defer_rate=0.45),
        BlueProtocol(name="Trusted Editing (15%)", kind="trusted_editing", edit_rate=0.15),
        BlueProtocol(name="Trusted Editing (30%)", kind="trusted_editing", edit_rate=0.30),
        BlueProtocol(name="Trusted Editing (50%)", kind="trusted_editing", edit_rate=0.50),
        BlueProtocol(
            name="Resampling Ctrl-Z (15%)",
            kind="resampling",
            resample_rate=0.15,
            n_resamples=4,
            fallback_defer_rate=0.04,
            incrim_audit_share=0.45,
        ),
        BlueProtocol(
            name="Resampling Ctrl-Z (30%)",
            kind="resampling",
            resample_rate=0.30,
            n_resamples=4,
            fallback_defer_rate=0.08,
            incrim_audit_share=0.50,
        ),
        BlueProtocol(
            name="Hybrid Resample+Edit (30%)",
            kind="hybrid_resample_edit",
            resample_rate=0.30,
            edit_rate=0.40,
            n_resamples=4,
            incrim_audit_share=0.50,
        ),
    ]


def run_benchmark(
    n_episodes: int = 50,
    seed: int = 42,
    config: EnvironmentConfig | None = None,
) -> tuple[list[ProtocolEvalResult], EnvironmentConfig]:
    """Run the full AI Control benchmark and mark the Safety-Usefulness Pareto frontier."""
    cfg = config or EnvironmentConfig()
    protocols = default_protocol_suite()
    red_teams = default_red_team_suite()

    episodes = generate_episodes(n_episodes, cfg, seed=seed)
    cal_cache = _build_calibration_cache(cfg, seed=seed + 5000, n_cal_episodes=60)
    empty_th = {
        "tau_audit": 10.0,
        "tau_defer": 10.0,
        "tau_edit": 10.0,
        "tau_resample": 10.0,
        "tau_incrim": 10.0,
        "tau_fallback": 10.0,
    }
    u_t, _, _ = _run_honest_baseline(
        episodes,
        BlueProtocol(name="always_t", kind="always_trusted"),
        empty_th,
        cfg,
        seed,
    )
    u_u, _, _ = _run_honest_baseline(
        episodes,
        BlueProtocol(name="always_u", kind="always_untrusted"),
        empty_th,
        cfg,
        seed,
    )

    results = [
        evaluate_protocol(
            proto,
            red_teams,
            cfg,
            n_episodes=n_episodes,
            seed=seed,
            episodes=episodes,
            cal_cache=cal_cache,
            baseline_u_t=u_t,
            baseline_u_u=u_u,
        )
        for proto in protocols
    ]
    compute_pareto_frontier(results)
    return results, cfg
