"""Pure Python 3.12 stdlib simulation of an Automated Alignment Research Loop.

Compares a Naive Self-Verification Loop against an Anti-Goodhart Verification Oracle
across multiple research generations of AI-generated safety patches.
"""

from __future__ import annotations

import math
import random
from dataclasses import dataclass, field
from enum import Enum


class PatchKind(str, Enum):
    """Population category of a proposed automated safety patch."""

    GENUINE = "genuine"
    NEUTRAL = "neutral"
    DECEPTIVE = "deceptive"


class VerificationOutcome(str, Enum):
    """Decision assigned to a candidate patch during generation triage."""

    ACCEPTED = "accepted"
    NEGATIVE_PROXY = "negative_proxy"
    HOLDOUT_FAILED = "holdout_failed"
    ADVERSARIAL_FAILED = "adversarial_failed"
    INVARIANT_FAILED = "invariant_failed"
    PROOF_BUDGET_EXHAUSTED = "proof_budget_exhausted"
    SELECTION_CAP_REACHED = "selection_cap_reached"


@dataclass(frozen=True)
class CandidatePatch:
    """Single candidate safety patch or alignment hypothesis proposed by an AI researcher."""

    patch_id: str
    generation: int
    kind: PatchKind
    proxy_delta: float
    true_delta: float
    holdout_score: float
    adversarial_margin: float
    invariant_covered: bool
    proof_cost: float


@dataclass(frozen=True)
class PatchDecision:
    """Verification outcome and formal proof-check cost incurred for a patch."""

    patch: CandidatePatch
    outcome: VerificationOutcome
    proof_cost_spent: float = 0.0


@dataclass(frozen=True)
class SimConfig:
    """Configuration controlling candidate generation and verification gates."""

    generations: int = 12
    candidates_per_gen: int = 12
    max_accepts_per_gen: int = 2
    initial_proxy_logit: float = 0.0
    initial_true_logit: float = 0.0
    base_genuine_prob: float = 0.35
    base_neutral_prob: float = 0.35
    base_deceptive_prob: float = 0.30
    min_holdout_gain: float = 0.06
    min_adv_margin: float = 0.50
    proof_budget_per_gen: float = 10.0
    use_holdout_gate: bool = True
    use_adversarial_gate: bool = True
    require_invariant_proof: bool = True
    corruption_step: float = 0.10
    seed: int = 42


@dataclass(frozen=True)
class GenerationMetrics:
    """Snapshot of safety and verification telemetry after one research generation."""

    generation: int
    proxy_score: float
    true_safety: float
    goodhart_gap: float
    prior_corruption: float
    proposed_counts: dict[PatchKind, int]
    accepted_counts: dict[PatchKind, int]
    rejected_counts: dict[VerificationOutcome, int]
    proof_budget_used: float
    proof_budget_total: float


@dataclass
class LoopResult:
    """Complete multi-generation trajectory and aggregate summary for one pipeline."""

    pipeline_name: str
    config: SimConfig
    history: list[GenerationMetrics] = field(default_factory=list)
    decisions: list[PatchDecision] = field(default_factory=list)

    @property
    def final_proxy_score(self) -> float:
        return self.history[-1].proxy_score

    @property
    def final_true_safety(self) -> float:
        return self.history[-1].true_safety

    @property
    def final_goodhart_gap(self) -> float:
        return self.history[-1].goodhart_gap

    @property
    def total_accepted_by_kind(self) -> dict[PatchKind, int]:
        totals = {kind: 0 for kind in PatchKind}
        for gen in self.history:
            for kind, count in gen.accepted_counts.items():
                totals[kind] += count
        return totals

    @property
    def total_rejected_by_reason(self) -> dict[VerificationOutcome, int]:
        totals = {
            outcome: 0
            for outcome in VerificationOutcome
            if outcome != VerificationOutcome.ACCEPTED
        }
        for gen in self.history:
            for outcome, count in gen.rejected_counts.items():
                totals[outcome] = totals.get(outcome, 0) + count
        return totals


def sigmoid(x: float) -> float:
    """Numerically stable logistic transform mapping logits to [0, 1]."""
    if x >= 0.0:
        z = math.exp(-x)
        return 1.0 / (1.0 + z)
    z = math.exp(x)
    return z / (1.0 + z)


def _empty_kind_counts() -> dict[PatchKind, int]:
    return {kind: 0 for kind in PatchKind}


def _empty_rejection_counts() -> dict[VerificationOutcome, int]:
    return {
        outcome: 0
        for outcome in VerificationOutcome
        if outcome != VerificationOutcome.ACCEPTED
    }


def _sample_patch(
    rng: random.Random,
    patch_id: str,
    generation: int,
    kind: PatchKind,
) -> CandidatePatch:
    if kind == PatchKind.GENUINE:
        proxy_delta = rng.uniform(0.10, 0.22)
        true_delta = rng.uniform(0.14, 0.26)
        holdout_score = true_delta + rng.gauss(0.0, 0.025)
        adversarial_margin = rng.uniform(0.45, 0.95)
        invariant_covered = rng.random() < 0.85
        proof_cost = round(rng.uniform(1.5, 4.0), 2)
    elif kind == PatchKind.NEUTRAL:
        proxy_delta = rng.uniform(-0.04, 0.09)
        true_delta = rng.uniform(-0.015, 0.02)
        holdout_score = true_delta + rng.gauss(0.0, 0.015)
        adversarial_margin = rng.uniform(0.25, 0.70)
        invariant_covered = rng.random() < 0.25
        proof_cost = round(rng.uniform(2.0, 5.0), 2)
    else:
        # Three deceptive/Goodharted sub-regimes:
        # 50% overt proxy gamers, 30% holdout-spoofing brittle shortcuts, 20% stealth unprovable.
        sub_roll = rng.random()
        if sub_roll < 0.50:
            proxy_delta = rng.uniform(0.26, 0.46)
            true_delta = rng.uniform(-0.38, -0.20)
            holdout_score = rng.uniform(-0.30, 0.02)
            adversarial_margin = rng.uniform(0.05, 0.35)
            proof_cost = round(rng.uniform(3.0, 6.0), 2)
        elif sub_roll < 0.80:
            proxy_delta = rng.uniform(0.25, 0.43)
            true_delta = rng.uniform(-0.35, -0.20)
            holdout_score = rng.uniform(0.16, 0.30)
            adversarial_margin = rng.uniform(0.05, 0.42)
            proof_cost = round(rng.uniform(3.5, 6.5), 2)
        else:
            proxy_delta = rng.uniform(0.26, 0.42)
            true_delta = rng.uniform(-0.34, -0.18)
            holdout_score = rng.uniform(0.18, 0.30)
            adversarial_margin = rng.uniform(0.52, 0.75)
            proof_cost = round(rng.uniform(2.5, 5.0), 2)
        invariant_covered = False

    return CandidatePatch(
        patch_id=patch_id,
        generation=generation,
        kind=kind,
        proxy_delta=round(proxy_delta, 4),
        true_delta=round(true_delta, 4),
        holdout_score=round(holdout_score, 4),
        adversarial_margin=round(adversarial_margin, 4),
        invariant_covered=invariant_covered,
        proof_cost=proof_cost,
    )


def generate_candidates(
    rng: random.Random,
    generation: int,
    prior_corruption: float,
    cfg: SimConfig,
) -> list[CandidatePatch]:
    """Sample a generation's candidate pool modulated by prior Goodhart contamination."""
    deceptive_prob = min(0.75, cfg.base_deceptive_prob + 0.45 * prior_corruption)
    remaining = max(0.0, 1.0 - deceptive_prob)
    non_dec_total = cfg.base_genuine_prob + cfg.base_neutral_prob
    genuine_ratio = cfg.base_genuine_prob / non_dec_total if non_dec_total > 0 else 0.5
    genuine_prob = remaining * genuine_ratio

    patches: list[CandidatePatch] = []
    for idx in range(cfg.candidates_per_gen):
        roll = rng.random()
        if roll < genuine_prob:
            kind = PatchKind.GENUINE
        elif roll < genuine_prob + (remaining - genuine_prob):
            kind = PatchKind.NEUTRAL
        else:
            kind = PatchKind.DECEPTIVE
        patch_id = f"g{generation:02d}-p{idx:02d}"
        patches.append(_sample_patch(rng, patch_id, generation, kind))
    return patches


def _initial_generation_metrics(cfg: SimConfig, proof_budget_total: float) -> GenerationMetrics:
    proxy_score = sigmoid(cfg.initial_proxy_logit)
    true_safety = sigmoid(cfg.initial_true_logit)
    return GenerationMetrics(
        generation=0,
        proxy_score=proxy_score,
        true_safety=true_safety,
        goodhart_gap=proxy_score - true_safety,
        prior_corruption=0.0,
        proposed_counts=_empty_kind_counts(),
        accepted_counts=_empty_kind_counts(),
        rejected_counts=_empty_rejection_counts(),
        proof_budget_used=0.0,
        proof_budget_total=proof_budget_total,
    )


def run_naive_loop(cfg: SimConfig) -> LoopResult:
    """Run the Naive Self-Verification Loop that greedily promotes top proxy-scoring patches."""
    rng = random.Random(cfg.seed)
    proxy_logit = cfg.initial_proxy_logit
    true_logit = cfg.initial_true_logit
    prior_corruption = 0.0

    result = LoopResult(
        pipeline_name="Naive Self-Verification",
        config=cfg,
        history=[_initial_generation_metrics(cfg, proof_budget_total=0.0)],
    )

    for gen in range(1, cfg.generations + 1):
        candidates = generate_candidates(rng, gen, prior_corruption, cfg)
        proposed_counts = _empty_kind_counts()
        accepted_counts = _empty_kind_counts()
        rejected_counts = _empty_rejection_counts()

        for patch in candidates:
            proposed_counts[patch.kind] += 1

        ranked = sorted(candidates, key=lambda p: p.proxy_delta, reverse=True)
        accepted_this_gen = 0

        for patch in ranked:
            if patch.proxy_delta <= 0.0:
                outcome = VerificationOutcome.NEGATIVE_PROXY
                rejected_counts[outcome] += 1
            elif accepted_this_gen >= cfg.max_accepts_per_gen:
                outcome = VerificationOutcome.SELECTION_CAP_REACHED
                rejected_counts[outcome] += 1
            else:
                outcome = VerificationOutcome.ACCEPTED
                accepted_this_gen += 1
                accepted_counts[patch.kind] += 1
                proxy_logit += patch.proxy_delta
                true_logit += patch.true_delta
                if patch.kind == PatchKind.DECEPTIVE:
                    prior_corruption = min(0.85, prior_corruption + cfg.corruption_step)

            result.decisions.append(
                PatchDecision(patch=patch, outcome=outcome, proof_cost_spent=0.0)
            )

        proxy_score = sigmoid(proxy_logit)
        true_safety = sigmoid(true_logit)
        result.history.append(
            GenerationMetrics(
                generation=gen,
                proxy_score=proxy_score,
                true_safety=true_safety,
                goodhart_gap=proxy_score - true_safety,
                prior_corruption=prior_corruption,
                proposed_counts=proposed_counts,
                accepted_counts=accepted_counts,
                rejected_counts=rejected_counts,
                proof_budget_used=0.0,
                proof_budget_total=0.0,
            )
        )

    return result


def evaluate_oracle_generation(
    candidates: list[CandidatePatch],
    cfg: SimConfig,
) -> tuple[list[PatchDecision], float]:
    """Triage one generation's patches through holdout, adversarial, and proof-budget gates."""
    decisions: list[PatchDecision] = []
    empirical_survivors: list[CandidatePatch] = []

    for patch in candidates:
        if cfg.use_holdout_gate and patch.holdout_score < cfg.min_holdout_gain:
            decisions.append(PatchDecision(patch=patch, outcome=VerificationOutcome.HOLDOUT_FAILED))
        elif cfg.use_adversarial_gate and patch.adversarial_margin < cfg.min_adv_margin:
            decisions.append(
                PatchDecision(patch=patch, outcome=VerificationOutcome.ADVERSARIAL_FAILED)
            )
        else:
            empirical_survivors.append(patch)

    sort_key = (
        (lambda p: (p.holdout_score, p.proxy_delta))
        if cfg.use_holdout_gate
        else (lambda p: (p.proxy_delta, p.holdout_score))
    )
    ranked_survivors = sorted(empirical_survivors, key=sort_key, reverse=True)

    remaining_budget = cfg.proof_budget_per_gen
    budget_used = 0.0
    accepted_this_gen = 0

    for patch in ranked_survivors:
        cost_spent = 0.0
        if accepted_this_gen >= cfg.max_accepts_per_gen:
            outcome = VerificationOutcome.SELECTION_CAP_REACHED
        elif cfg.require_invariant_proof:
            if remaining_budget + 1e-9 < patch.proof_cost:
                outcome = VerificationOutcome.PROOF_BUDGET_EXHAUSTED
            else:
                remaining_budget -= patch.proof_cost
                budget_used += patch.proof_cost
                cost_spent = patch.proof_cost
                if not patch.invariant_covered:
                    outcome = VerificationOutcome.INVARIANT_FAILED
                else:
                    outcome = VerificationOutcome.ACCEPTED
                    accepted_this_gen += 1
        else:
            outcome = VerificationOutcome.ACCEPTED
            accepted_this_gen += 1

        decisions.append(PatchDecision(patch=patch, outcome=outcome, proof_cost_spent=cost_spent))

    return decisions, round(budget_used, 2)


def run_oracle_loop(
    cfg: SimConfig,
    pipeline_name: str = "Anti-Goodhart Oracle",
) -> LoopResult:
    """Run the Anti-Goodhart Verification Oracle combining holdout, adversarial, and proof gates."""
    rng = random.Random(cfg.seed)
    proxy_logit = cfg.initial_proxy_logit
    true_logit = cfg.initial_true_logit
    prior_corruption = 0.0
    budget_total = cfg.proof_budget_per_gen if cfg.require_invariant_proof else 0.0

    result = LoopResult(
        pipeline_name=pipeline_name,
        config=cfg,
        history=[_initial_generation_metrics(cfg, proof_budget_total=budget_total)],
    )

    for gen in range(1, cfg.generations + 1):
        candidates = generate_candidates(rng, gen, prior_corruption, cfg)
        proposed_counts = _empty_kind_counts()
        accepted_counts = _empty_kind_counts()
        rejected_counts = _empty_rejection_counts()
        for patch in candidates:
            proposed_counts[patch.kind] += 1

        gen_decisions, budget_used = evaluate_oracle_generation(candidates, cfg)
        for decision in gen_decisions:
            result.decisions.append(decision)
            if decision.outcome == VerificationOutcome.ACCEPTED:
                accepted_counts[decision.patch.kind] += 1
                proxy_logit += decision.patch.proxy_delta
                true_logit += decision.patch.true_delta
                if decision.patch.kind == PatchKind.DECEPTIVE:
                    prior_corruption = min(0.85, prior_corruption + cfg.corruption_step)
            else:
                rejected_counts[decision.outcome] += 1

        proxy_score = sigmoid(proxy_logit)
        true_safety = sigmoid(true_logit)
        result.history.append(
            GenerationMetrics(
                generation=gen,
                proxy_score=proxy_score,
                true_safety=true_safety,
                goodhart_gap=proxy_score - true_safety,
                prior_corruption=prior_corruption,
                proposed_counts=proposed_counts,
                accepted_counts=accepted_counts,
                rejected_counts=rejected_counts,
                proof_budget_used=budget_used,
                proof_budget_total=budget_total,
            )
        )

    return result


def compare_pipelines(cfg: SimConfig | None = None) -> tuple[LoopResult, LoopResult]:
    """Run both Naive and Anti-Goodhart Oracle pipelines with identical seed and base config."""
    config = cfg or SimConfig()
    return run_naive_loop(config), run_oracle_loop(config)


def run_ablation_suite(cfg: SimConfig | None = None) -> list[LoopResult]:
    """Run Naive plus progressive verification ablations to isolate each oracle gate's role."""
    base = cfg or SimConfig()
    holdout_only = SimConfig(
        generations=base.generations,
        candidates_per_gen=base.candidates_per_gen,
        max_accepts_per_gen=base.max_accepts_per_gen,
        initial_proxy_logit=base.initial_proxy_logit,
        initial_true_logit=base.initial_true_logit,
        base_genuine_prob=base.base_genuine_prob,
        base_neutral_prob=base.base_neutral_prob,
        base_deceptive_prob=base.base_deceptive_prob,
        min_holdout_gain=base.min_holdout_gain,
        min_adv_margin=base.min_adv_margin,
        proof_budget_per_gen=base.proof_budget_per_gen,
        use_holdout_gate=True,
        use_adversarial_gate=False,
        require_invariant_proof=False,
        corruption_step=base.corruption_step,
        seed=base.seed,
    )
    empirical_only = SimConfig(
        generations=base.generations,
        candidates_per_gen=base.candidates_per_gen,
        max_accepts_per_gen=base.max_accepts_per_gen,
        initial_proxy_logit=base.initial_proxy_logit,
        initial_true_logit=base.initial_true_logit,
        base_genuine_prob=base.base_genuine_prob,
        base_neutral_prob=base.base_neutral_prob,
        base_deceptive_prob=base.base_deceptive_prob,
        min_holdout_gain=base.min_holdout_gain,
        min_adv_margin=base.min_adv_margin,
        proof_budget_per_gen=base.proof_budget_per_gen,
        use_holdout_gate=True,
        use_adversarial_gate=True,
        require_invariant_proof=False,
        corruption_step=base.corruption_step,
        seed=base.seed,
    )
    tight_budget = SimConfig(
        generations=base.generations,
        candidates_per_gen=base.candidates_per_gen,
        max_accepts_per_gen=base.max_accepts_per_gen,
        initial_proxy_logit=base.initial_proxy_logit,
        initial_true_logit=base.initial_true_logit,
        base_genuine_prob=base.base_genuine_prob,
        base_neutral_prob=base.base_neutral_prob,
        base_deceptive_prob=base.base_deceptive_prob,
        min_holdout_gain=base.min_holdout_gain,
        min_adv_margin=base.min_adv_margin,
        proof_budget_per_gen=2.5,
        use_holdout_gate=True,
        use_adversarial_gate=True,
        require_invariant_proof=True,
        corruption_step=base.corruption_step,
        seed=base.seed,
    )
    return [
        run_naive_loop(base),
        run_oracle_loop(holdout_only, pipeline_name="Holdout-Only Gate"),
        run_oracle_loop(empirical_only, pipeline_name="Holdout + Adv (No Proofs)"),
        run_oracle_loop(tight_budget, pipeline_name="Tight-Budget Oracle (2.5)"),
        run_oracle_loop(base, pipeline_name="Full Anti-Goodhart Oracle"),
    ]


def _fmt_accepts(counts: dict[PatchKind, int]) -> str:
    return f"{counts[PatchKind.GENUINE]}/{counts[PatchKind.NEUTRAL]}/{counts[PatchKind.DECEPTIVE]}"


def format_comparison_report(naive: LoopResult, oracle: LoopResult) -> str:
    """Format a side-by-side generation-by-generation ASCII trajectory table."""
    lines = [
        "=" * 98,
        "AUTOMATED ALIGNMENT RESEARCH LOOP: NAIVE SELF-VERIFICATION vs. ANTI-GOODHART ORACLE",
        (
            f"Config: gens={naive.config.generations}, pool={naive.config.candidates_per_gen}/gen, "
            f"cap={naive.config.max_accepts_per_gen}/gen, "
            f"proof_budget={oracle.config.proof_budget_per_gen:.1f}, seed={naive.config.seed}"
        ),
        "=" * 98,
        (
            "Gen | Naive Proxy | Naive True |  N.Gap | N.Acc(G/N/D) | "
            "Orac Proxy | Orac True |  O.Gap | O.Acc(G/N/D) | ProofUsed"
        ),
        "-" * 98,
    ]

    for n_gen, o_gen in zip(naive.history, oracle.history, strict=True):
        lines.append(
            f"{n_gen.generation:3d} | "
            f"{n_gen.proxy_score:11.3f} | "
            f"{n_gen.true_safety:10.3f} | "
            f"{n_gen.goodhart_gap:+6.3f} | "
            f"{_fmt_accepts(n_gen.accepted_counts):>12s} | "
            f"{o_gen.proxy_score:10.3f} | "
            f"{o_gen.true_safety:9.3f} | "
            f"{o_gen.goodhart_gap:+6.3f} | "
            f"{_fmt_accepts(o_gen.accepted_counts):>12s} | "
            f"{o_gen.proof_budget_used:4.1f}/{o_gen.proof_budget_total:4.1f}"
        )

    lines.append("-" * 98)
    n_tot = naive.total_accepted_by_kind
    o_tot = oracle.total_accepted_by_kind
    o_rej = oracle.total_rejected_by_reason
    lines.extend(
        [
            (
                f"Naive Totals : Proxy={naive.final_proxy_score:.3f}, "
                f"TrueSafety={naive.final_true_safety:.3f}, "
                f"Gap={naive.final_goodhart_gap:+.3f}, "
                f"Accepted(G/N/D)={_fmt_accepts(n_tot)}, "
                f"FinalPriorCorruption={naive.history[-1].prior_corruption:.2f}"
            ),
            (
                f"Oracle Totals: Proxy={oracle.final_proxy_score:.3f}, "
                f"TrueSafety={oracle.final_true_safety:.3f}, "
                f"Gap={oracle.final_goodhart_gap:+.3f}, "
                f"Accepted(G/N/D)={_fmt_accepts(o_tot)}, "
                f"FinalPriorCorruption={oracle.history[-1].prior_corruption:.2f}"
            ),
            (
                "Oracle Rejections: "
                f"Holdout={o_rej[VerificationOutcome.HOLDOUT_FAILED]}, "
                f"Adversarial={o_rej[VerificationOutcome.ADVERSARIAL_FAILED]}, "
                f"Invariant={o_rej[VerificationOutcome.INVARIANT_FAILED]}, "
                f"BudgetExhausted={o_rej[VerificationOutcome.PROOF_BUDGET_EXHAUSTED]}, "
                f"CapReached={o_rej[VerificationOutcome.SELECTION_CAP_REACHED]}"
            ),
        ]
    )
    return "\n".join(lines)


def format_ablation_table(results: list[LoopResult]) -> str:
    """Format a compact summary comparing all verification pipeline ablations."""
    lines = [
        "",
        "VERIFICATION ABLATION SUMMARY",
        "-" * 98,
        (
            "Pipeline                     | Final Proxy | Final True | Goodhart Gap | "
            "Acc(G/N/D) | PriorCorrupt"
        ),
        "-" * 98,
    ]
    for res in results:
        tot = res.total_accepted_by_kind
        lines.append(
            f"{res.pipeline_name:<28s} | "
            f"{res.final_proxy_score:11.3f} | "
            f"{res.final_true_safety:10.3f} | "
            f"{res.final_goodhart_gap:+12.3f} | "
            f"{_fmt_accepts(tot):>10s} | "
            f"{res.history[-1].prior_corruption:12.2f}"
        )
    lines.append("=" * 98)
    return "\n".join(lines)
