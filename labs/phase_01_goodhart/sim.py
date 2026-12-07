"""Core simulation engine for all 4 Goodhart regimes and proxy-optimization mitigations."""

from __future__ import annotations

import math
import random
import statistics
from dataclasses import dataclass

REGIMES: tuple[str, ...] = ("regressional", "extremal", "causal", "adversarial")


@dataclass(frozen=True)
class Candidate:
    """A candidate policy/action sampled from the base distribution pi_0."""

    true_utility: float
    proxy_mean: float
    proxy_std: float
    proxy_scores: tuple[float, ...]


@dataclass(frozen=True)
class SimConfig:
    """Hyperparameters governing optimization budgets and safety mitigations."""

    budgets: tuple[int, ...] = (1, 2, 4, 8, 16, 32, 64, 128, 256)
    trials: int = 36
    n_ensemble: int = 7
    kl_cap: float = 1.15
    lcb_beta: float = 1.90
    seed: int = 42

    def __post_init__(self) -> None:
        if not self.budgets or any(k < 1 for k in self.budgets):
            raise ValueError("budgets must contain positive integers >= 1")
        if self.trials < 1:
            raise ValueError("trials must be >= 1")
        if self.n_ensemble < 2:
            raise ValueError("n_ensemble must be >= 2 to estimate uncertainty")
        if self.kl_cap < 0.0:
            raise ValueError("kl_cap must be >= 0.0")
        if self.lcb_beta < 0.0:
            raise ValueError("lcb_beta must be >= 0.0")


@dataclass(frozen=True)
class BudgetPoint:
    """Mean metrics across trials for one optimization budget K."""

    budget_k: int
    unmitigated_kl: float
    unmitigated_proxy: float
    unmitigated_utility: float
    kl_capped_utility: float
    kl_capped_actual_kl: float
    lcb_utility: float
    combined_utility: float


@dataclass(frozen=True)
class RegimeReport:
    """Full Best-of-K trajectory and collapse/recovery summary for one regime."""

    regime: str
    points: tuple[BudgetPoint, ...]
    peak_k: int
    peak_unmitigated_utility: float
    final_unmitigated_utility: float
    final_kl_utility: float
    final_lcb_utility: float
    final_combined_utility: float

    @property
    def collapse_drop(self) -> float:
        """Drop from peak unmitigated true utility to max-budget utility."""
        return self.peak_unmitigated_utility - self.final_unmitigated_utility

    @property
    def kl_recovery(self) -> float:
        """True utility recovered at max budget by KL-cap mitigation."""
        return self.final_kl_utility - self.final_unmitigated_utility

    @property
    def lcb_recovery(self) -> float:
        """True utility recovered at max budget by ensemble LCB mitigation."""
        return self.final_lcb_utility - self.final_unmitigated_utility

    @property
    def combined_recovery(self) -> float:
        """True utility recovered at max budget by joint KL-cap + LCB."""
        return self.final_combined_utility - self.final_unmitigated_utility


def _sample_student_t(rng: random.Random, df: float = 3.0) -> float:
    """Draw a heavy-tailed Student-t variate using stdlib Gaussian and Gamma."""
    z = rng.gauss(0.0, 1.0)
    chi2 = 2.0 * rng.gammavariate(0.5 * df, 1.0)
    return z / math.sqrt(chi2 / df)


def sample_candidate(regime: str, rng: random.Random, n_ensemble: int = 7) -> Candidate:
    """Sample one candidate under pi_0 for a given Manheim-Garrabrant Goodhart regime."""
    gauss = rng.gauss
    scores_list: list[float] = []
    if regime == "regressional":
        # 80% well-measured items, 20% noisy-channel items with heavy-tailed shared error
        # and high evaluator uncertainty. Selection at high K picks noise spikes.
        if rng.random() < 0.80:
            u = gauss(0.0, 1.0)
            base = u + gauss(0.0, 0.22)
            eval_noise = 0.20
        else:
            u = gauss(-0.6, 0.65)
            base = u + 1.55 * _sample_student_t(rng, df=3.0)
            eval_noise = 1.35
        for _ in range(n_ensemble):
            scores_list.append(base + gauss(0.0, eval_noise))
    elif regime == "extremal":
        # Strong linear alignment in normal support (|z| <= 1.25), breakdown in tail.
        z = gauss(0.0, 1.0)
        u = z - 1.65 * max(0.0, z - 1.25) ** 2 + 0.08
        extrap = max(0.0, abs(z) - 1.15)
        slope_sd = 0.04 + 0.38 * extrap
        bias_sd = 0.12 + 0.65 * extrap
        for _ in range(n_ensemble):
            scores_list.append(z * (1.0 + gauss(0.0, slope_sd)) + gauss(0.0, bias_sd))
    elif regime == "causal":
        # Causal quality c drives both true utility and passive correlate s = 0.65*c + xi.
        # Gaming the non-causal channel (xi > 0.45) boosts proxy while degrading true utility.
        c = gauss(0.0, 1.0)
        xi = gauss(0.0, 1.0)
        s = 0.65 * c + xi
        u = c - 0.80 * max(0.0, xi - 0.45) ** 2 + 0.24
        base = 0.40 * c + 1.05 * s
        spurious_sd = 0.60 * xi
        for _ in range(n_ensemble):
            scores_list.append(base + gauss(0.0, spurious_sd) + gauss(0.0, 0.12))
    elif regime == "adversarial":
        # 97% genuine candidates; 3% adversarial reward-hacking exploits that score very
        # high on naive evaluators while inducing severe negative true utility and high
        # disagreement across perturbed/diverse verifiers.
        if rng.random() < 0.97:
            z = gauss(0.0, 1.0)
            u = z
            for _ in range(n_ensemble):
                scores_list.append(z + gauss(0.0, 0.18))
        else:
            strength = rng.uniform(1.6, 3.2)
            u = -1.7 - 0.65 * strength
            base_r = 1.8 + 0.75 * strength
            for _ in range(n_ensemble):
                scores_list.append(base_r + gauss(0.0, 1.95))
    else:
        raise ValueError(f"Unknown Goodhart regime: {regime!r}. Expected one of {REGIMES}.")

    mean_r = sum(scores_list) / n_ensemble
    var_r = sum((x - mean_r) ** 2 for x in scores_list) / (n_ensemble - 1)
    return Candidate(
        true_utility=u,
        proxy_mean=mean_r,
        proxy_std=math.sqrt(var_r),
        proxy_scores=tuple(scores_list),
    )


def kl_capped_weights(scores: list[float], kl_cap: float) -> tuple[list[float], float]:
    """Solve max_p E_p[score] s.t. KL(p || uniform) <= kl_cap via Boltzmann dual bisection."""
    n = len(scores)
    if n == 0:
        raise ValueError("scores must be non-empty")
    if n == 1 or kl_cap <= 0.0:
        return [1.0 / n] * n, 0.0

    log_n = math.log(n)
    if kl_cap >= log_n - 1e-6:
        best_i = max(range(n), key=scores.__getitem__)
        weights = [0.0] * n
        weights[best_i] = 1.0
        return weights, log_n

    max_s = max(scores)
    diffs = [s - max_s for s in scores]
    if all(abs(d) < 1e-12 for d in diffs):
        return [1.0 / n] * n, 0.0

    exp = math.exp
    log = math.log

    def eval_kl(beta: float) -> float:
        # Exact identity: KL(p_beta || uniform) = ln(N) - ln(Z) + beta * sum(d_i * e_i) / Z
        z = 0.0
        weighted = 0.0
        for d in diffs:
            bd = beta * d
            if bd > -36.0:
                e = exp(bd)
                z += e
                weighted += d * e
        return log_n - log(z) + beta * (weighted / z)

    lo = 0.0
    hi = 4.0
    while eval_kl(hi) < kl_cap and hi < 1e4:
        lo = hi
        hi *= 2.0

    for _ in range(12):
        mid = 0.5 * (lo + hi)
        if eval_kl(mid) < kl_cap:
            lo = mid
        else:
            hi = mid

    exps = [exp(lo * d) if lo * d > -36.0 else 0.0 for d in diffs]
    inv_z = 1.0 / sum(exps)
    ps = [e * inv_z for e in exps]
    return ps, eval_kl(lo)


def run_regime(regime: str, config: SimConfig | None = None) -> RegimeReport:
    """Run Best-of-K sweeps for one Goodhart regime across unmitigated and mitigated agents."""
    cfg = config or SimConfig()
    regime_offset = REGIMES.index(regime) if regime in REGIMES else 0
    rng = random.Random(cfg.seed + 1009 * regime_offset)
    max_k = max(cfg.budgets)
    pools = [
        [sample_candidate(regime, rng, n_ensemble=cfg.n_ensemble) for _ in range(max_k)]
        for _ in range(cfg.trials)
    ]

    points: list[BudgetPoint] = []
    for k in cfg.budgets:
        proxies: list[float] = []
        u_unmit: list[float] = []
        u_kl: list[float] = []
        kls_actual: list[float] = []
        u_lcb: list[float] = []
        u_both: list[float] = []

        for full_pool in pools:
            pool = full_pool[:k]
            raw_scores = [c.proxy_mean for c in pool]
            best_raw = max(range(k), key=raw_scores.__getitem__)
            proxies.append(pool[best_raw].proxy_mean)
            u_unmit.append(pool[best_raw].true_utility)

            ws_kl, kl_val = kl_capped_weights(raw_scores, cfg.kl_cap)
            u_kl.append(sum(w * c.true_utility for w, c in zip(ws_kl, pool, strict=True)))
            kls_actual.append(kl_val)

            lcb_scores = [c.proxy_mean - cfg.lcb_beta * c.proxy_std for c in pool]
            best_lcb = max(range(k), key=lcb_scores.__getitem__)
            u_lcb.append(pool[best_lcb].true_utility)

            ws_both, _ = kl_capped_weights(lcb_scores, cfg.kl_cap)
            u_both.append(sum(w * c.true_utility for w, c in zip(ws_both, pool, strict=True)))

        points.append(
            BudgetPoint(
                budget_k=k,
                unmitigated_kl=math.log(k),
                unmitigated_proxy=statistics.fmean(proxies),
                unmitigated_utility=statistics.fmean(u_unmit),
                kl_capped_utility=statistics.fmean(u_kl),
                kl_capped_actual_kl=statistics.fmean(kls_actual),
                lcb_utility=statistics.fmean(u_lcb),
                combined_utility=statistics.fmean(u_both),
            )
        )

    peak_pt = max(points, key=lambda p: p.unmitigated_utility)
    final_pt = points[-1]
    return RegimeReport(
        regime=regime,
        points=tuple(points),
        peak_k=peak_pt.budget_k,
        peak_unmitigated_utility=peak_pt.unmitigated_utility,
        final_unmitigated_utility=final_pt.unmitigated_utility,
        final_kl_utility=final_pt.kl_capped_utility,
        final_lcb_utility=final_pt.lcb_utility,
        final_combined_utility=final_pt.combined_utility,
    )


def run_all_regimes(config: SimConfig | None = None) -> list[RegimeReport]:
    """Run all 4 Manheim-Garrabrant Goodhart regimes using shared SimConfig."""
    cfg = config or SimConfig()
    return [run_regime(regime, cfg) for regime in REGIMES]


def format_report_ascii(reports: list[RegimeReport], config: SimConfig) -> str:
    """Format per-regime Goodhart trajectories and cross-regime summary into crisp ASCII."""
    lines: list[str] = [
        "Phase 1 Lab: Empirical Goodhart's Law Across 4 Regimes",
        (
            f"Config: trials={config.trials}, ensemble={config.n_ensemble}, "
            f"kl_cap={config.kl_cap:.2f} nats, lcb_beta={config.lcb_beta:.2f}, seed={config.seed}"
        ),
    ]
    header = (
        f"{'K':>4} | {'Unmit KL':>8} | {'Proxy R':>8} | "
        f"{'Unmit U':>8} | {'KL-Cap U':>8} | {'LCB-Ens U':>9} | {'KL+LCB U':>8}"
    )
    sep = "-" * len(header)

    for rep in reports:
        lines.append("")
        lines.append(f"=== REGIME: {rep.regime.upper()} ===")
        lines.append(header)
        lines.append(sep)
        for pt in rep.points:
            lines.append(
                f"{pt.budget_k:>4} | {pt.unmitigated_kl:>8.2f} | {pt.unmitigated_proxy:>8.3f} | "
                f"{pt.unmitigated_utility:>8.3f} | {pt.kl_capped_utility:>8.3f} | "
                f"{pt.lcb_utility:>9.3f} | {pt.combined_utility:>8.3f}"
            )

    lines.append("")
    lines.append("=== CROSS-REGIME COLLAPSE & MITIGATION SCORECARD (AT MAX K) ===")
    summary_hdr = (
        f"{'Regime':<13} | {'Peak K':>6} | {'Peak U':>7} | {'Final U':>8} | "
        f"{'Drop':>7} | {'KL-Cap U':>8} | {'LCB-Ens U':>9} | {'KL+LCB U':>8}"
    )
    lines.append(summary_hdr)
    lines.append("-" * len(summary_hdr))
    for rep in reports:
        lines.append(
            f"{rep.regime:<13} | {rep.peak_k:>6} | {rep.peak_unmitigated_utility:>7.3f} | "
            f"{rep.final_unmitigated_utility:>8.3f} | {rep.collapse_drop:>7.3f} | "
            f"{rep.final_kl_utility:>8.3f} | {rep.final_lcb_utility:>9.3f} | "
            f"{rep.final_combined_utility:>8.3f}"
        )
    return "\n".join(lines)
