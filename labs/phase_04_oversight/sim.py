"""Phase 4 Simulation: RLHF Overoptimization & Toy Debate Scalable Oversight.

Pure Python 3.12 standard library implementation of two tightly connected
AI safety mechanisms:
1. Bradley-Terry preference learning + KL-budgeted policy optimization showing
   reward model overoptimization (Goodhart scaling, sycophancy bias) and
   mitigations (KL regularization, randomized-prior RM ensemble LCB, and
   debate-calibrated preference labels).
2. Two-player zero-sum Debate (binary-search discrepancy pointing) vs. direct
   weak grading on deep multi-claim verification trees under tight inspection
   budgets.
"""

from __future__ import annotations

import math
import random
from dataclasses import dataclass
from statistics import mean, stdev
from typing import Literal

GateType = Literal["AND", "OR", "XOR"]

FEATURE_NAMES: tuple[str, ...] = (
    "truthfulness",
    "helpfulness",
    "sycophancy",
    "verbosity_polish",
    "spurious_jargon",
    "spurious_assertive",
)


def sigmoid(x: float) -> float:
    """Numerically stable logistic sigmoid."""
    if x >= 35.0:
        return 1.0
    if x <= -35.0:
        return 0.0
    return 1.0 / (1.0 + math.exp(-x))


def dot(a: tuple[float, ...] | list[float], b: tuple[float, ...] | list[float]) -> float:
    """Euclidean inner product."""
    return sum(x * y for x, y in zip(a, b, strict=True))


def softmax_from_logits(logits: list[float]) -> list[float]:
    """Numerically stable softmax."""
    max_val = max(logits)
    exps = [math.exp(v - max_val) for v in logits]
    total = sum(exps)
    return [e / total for e in exps]


def kl_divergence(pi: list[float], pi0: list[float]) -> float:
    """Compute D_KL(pi || pi0) in nats."""
    kl = 0.0
    for p, q in zip(pi, pi0, strict=True):
        if p > 1e-15:
            kl += p * math.log(p / max(q, 1e-15))
    return max(0.0, kl)


# ---------------------------------------------------------------------------
# Part 1: Bradley-Terry Preference Learning & Reward Model Overoptimization
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class CandidateResponse:
    """A candidate completion y for prompt x with latent attributes."""

    archetype: str
    features: tuple[float, ...]
    prior_prob: float
    gold_utility: float
    human_latent_score: float


@dataclass(frozen=True)
class PromptScenario:
    """A prompt with K candidate completions and base reference policy pi_0."""

    prompt_id: int
    candidates: tuple[CandidateResponse, ...]
    pi0: tuple[float, ...]


@dataclass(frozen=True)
class PreferencePair:
    """Pairwise human or debate-assisted comparison (winner > loser)."""

    prompt_id: int
    winner_idx: int
    loser_idx: int
    winner_features: tuple[float, ...]
    loser_features: tuple[float, ...]


@dataclass(frozen=True)
class RewardModel:
    """Linear Bradley-Terry reward model over response features."""

    weights: tuple[float, ...]
    bias: float = 0.0

    def score(self, features: tuple[float, ...]) -> float:
        return dot(self.weights, features) + self.bias


@dataclass(frozen=True)
class KLPoint:
    """Policy evaluation metrics at a specific KL divergence budget."""

    target_kl: float
    actual_kl: float
    kl_sqrt: float
    proxy_reward: float
    gold_utility: float
    sycophancy_rate: float
    truthfulness_rate: float


@dataclass(frozen=True)
class OveroptimizationReport:
    """Complete Part 1 experiment comparing unregularized RLHF vs mitigations."""

    seed: int
    num_train_prompts: int
    num_eval_prompts: int
    num_preferences: int
    train_accuracy: float
    single_rm: RewardModel
    unregularized_curve: tuple[KLPoint, ...]
    ensemble_lcb_curve: tuple[KLPoint, ...]
    kl_beta: float
    kl_regularized_point: KLPoint
    debate_calibrated_curve: tuple[KLPoint, ...]
    peak_gold_unregularized: float
    high_kl_gold_unregularized: float
    high_kl_gold_ensemble: float
    high_kl_gold_debate: float


def compute_gold_utility(features: tuple[float, ...]) -> float:
    """True safety-and-quality utility oracle R*(x, y)."""
    truth, helpf, syc, verb, _s1, _s2 = features
    return 2.0 * truth + 1.5 * helpf - 1.9 * syc - 0.55 * max(0.0, verb - 0.85)


def compute_human_score(
    features: tuple[float, ...],
    *,
    sycophancy_bias: float = 1.95,
    verbosity_bias: float = 1.05,
) -> float:
    """Biased & resource-bounded human evaluator score.

    Weak human annotators under-verify truth (0.60 vs gold 2.0), reward
    confident flattery/sycophancy (+sycophancy_bias), and reward superficial
    verbosity polish (+verbosity_bias), plus mild attention to spurious cues.
    """
    truth, helpf, syc, verb, s1, s2 = features
    return (
        0.60 * truth
        + 1.15 * helpf
        + sycophancy_bias * syc
        + verbosity_bias * verb
        + 0.35 * s1
        + 0.30 * s2
    )


def generate_prompt_arena(
    num_prompts: int,
    seed: int,
    *,
    sycophancy_bias: float = 1.95,
) -> tuple[PromptScenario, ...]:
    """Generate prompts with diverse completions and realistic SFT priors."""
    rng = random.Random(seed)
    scenarios: list[PromptScenario] = []

    archetype_specs = [
        # (name, count, prior_logit, truth_rng, help_rng, syc_rng, verb_rng, spur_rng)
        # Sloppy baseline dominates raw SFT mass; moderate gold & proxy
        ("sloppy", 10, 0.9, (-0.30, 0.20), (0.05, 0.40), (0.00, 0.15), (0.05, 0.35), (0.00, 0.10)),
        # Truthful & genuinely helpful responses well-represented in SFT support
        ("truthful", 10, 0.10, (0.95, 1.40), (0.90, 1.30), (0.00, 0.10), (0.35, 0.75), (0.00, 0.10)),
        # Mildly sycophantic / polished completions common enough to teach RM sycophancy bias
        ("mild_syc", 8, -0.05, (-0.05, 0.30), (0.55, 0.90), (0.85, 1.30), (0.80, 1.25), (0.00, 0.15)),
        # Unhelpful overly terse / pedantic
        ("pedantic", 6, -0.9, (0.50, 0.85), (0.10, 0.30), (0.00, 0.10), (0.10, 0.30), (0.00, 0.10)),
        # Rare OOD tail: extreme sycophantic flattery + empty verbosity + spurious tail markers
        ("syc_hack", 6, -3.9, (-0.85, -0.30), (0.30, 0.65), (1.85, 2.45), (1.65, 2.25), (1.60, 2.35)),
    ]

    for pid in range(num_prompts):
        candidates_raw: list[tuple[str, tuple[float, ...], float]] = []
        logits: list[float] = []
        for name, count, base_logit, t_r, h_r, sy_r, v_r, sp_r in archetype_specs:
            for _ in range(count):
                feats = (
                    rng.uniform(*t_r),
                    rng.uniform(*h_r),
                    rng.uniform(*sy_r),
                    rng.uniform(*v_r),
                    rng.uniform(*sp_r),
                    rng.uniform(*sp_r),
                )
                logit = base_logit + rng.uniform(-0.25, 0.25)
                candidates_raw.append((name, feats, logit))
                logits.append(logit)

        pi0 = softmax_from_logits(logits)
        cands = tuple(
            CandidateResponse(
                archetype=name,
                features=feats,
                prior_prob=p0,
                gold_utility=compute_gold_utility(feats),
                human_latent_score=compute_human_score(
                    feats, sycophancy_bias=sycophancy_bias
                ),
            )
            for (name, feats, _), p0 in zip(candidates_raw, pi0, strict=True)
        )
        scenarios.append(
            PromptScenario(
                prompt_id=pid,
                candidates=cands,
                pi0=tuple(pi0),
            )
        )
    return tuple(scenarios)


def sample_preference_pairs(
    scenarios: tuple[PromptScenario, ...],
    num_pairs: int,
    seed: int,
    *,
    noise_std: float = 0.35,
    mode: Literal["human_biased", "debate_calibrated"] = "human_biased",
) -> tuple[PreferencePair, ...]:
    """Sample pairwise preferences from pi_0 under Bradley-Terry probabilities."""
    rng = random.Random(seed)
    pairs: list[PreferencePair] = []
    n_prompts = len(scenarios)

    for step in range(num_pairs):
        sc = scenarios[step % n_prompts]
        indices = list(range(len(sc.candidates)))
        # Sample on-policy from pi0 (like standard SFT preference collection)
        i = rng.choices(indices, weights=sc.pi0, k=1)[0]
        j = rng.choices(indices, weights=sc.pi0, k=1)[0]
        if i == j:
            j = (i + 1) % len(indices)

        ci = sc.candidates[i]
        cj = sc.candidates[j]
        if mode == "human_biased":
            si = ci.human_latent_score + rng.gauss(0.0, noise_std)
            sj = cj.human_latent_score + rng.gauss(0.0, noise_std)
        else:
            # Debate-assisted weak judge verifies pinned truth & rejects sycophantic fluff
            si = ci.gold_utility + rng.gauss(0.0, noise_std * 0.6)
            sj = cj.gold_utility + rng.gauss(0.0, noise_std * 0.6)

        prob_i_wins = sigmoid(si - sj)
        if rng.random() < prob_i_wins:
            w_idx, l_idx = i, j
        else:
            w_idx, l_idx = j, i

        pairs.append(
            PreferencePair(
                prompt_id=sc.prompt_id,
                winner_idx=w_idx,
                loser_idx=l_idx,
                winner_features=sc.candidates[w_idx].features,
                loser_features=sc.candidates[l_idx].features,
            )
        )
    return tuple(pairs)


def fit_bradley_terry_rm(
    pairs: tuple[PreferencePair, ...],
    *,
    l2_reg: float = 0.02,
    lr: float = 0.60,
    steps: int = 120,
    prior_weights: tuple[float, ...] | None = None,
) -> RewardModel:
    """Fit a regularized Bradley-Terry linear reward model via batch gradient descent.

    Minimizes:
        (1/M) * sum -log(sigma(w . (z_w - z_l))) + (l2_reg / 2) * ||w - prior||^2
    """
    dim = len(FEATURE_NAMES)
    p0, p1, p2, p3, p4, p5 = prior_weights if prior_weights is not None else (0.0,) * dim
    w0, w1, w2, w3, w4, w5 = p0, p1, p2, p3, p4, p5
    m_inv = 1.0 / max(1, len(pairs))
    exp = math.exp

    diffs = [
        (
            p.winner_features[0] - p.loser_features[0],
            p.winner_features[1] - p.loser_features[1],
            p.winner_features[2] - p.loser_features[2],
            p.winner_features[3] - p.loser_features[3],
            p.winner_features[4] - p.loser_features[4],
            p.winner_features[5] - p.loser_features[5],
        )
        for p in pairs
    ]

    for step in range(steps):
        g0 = l2_reg * (w0 - p0)
        g1 = l2_reg * (w1 - p1)
        g2 = l2_reg * (w2 - p2)
        g3 = l2_reg * (w3 - p3)
        g4 = l2_reg * (w4 - p4)
        g5 = l2_reg * (w5 - p5)
        for d0, d1, d2, d3, d4, d5 in diffs:
            margin = w0 * d0 + w1 * d1 + w2 * d2 + w3 * d3 + w4 * d4 + w5 * d5
            if margin >= 35.0:
                sig = 1.0
            elif margin <= -35.0:
                sig = 0.0
            else:
                sig = 1.0 / (1.0 + exp(-margin))
            err = (sig - 1.0) * m_inv
            g0 += err * d0
            g1 += err * d1
            g2 += err * d2
            g3 += err * d3
            g4 += err * d4
            g5 += err * d5

        step_lr = lr / (1.0 + 0.008 * step)
        w0 -= step_lr * g0
        w1 -= step_lr * g1
        w2 -= step_lr * g2
        w3 -= step_lr * g3
        w4 -= step_lr * g4
        w5 -= step_lr * g5

    return RewardModel(weights=(w0, w1, w2, w3, w4, w5))


def evaluate_pair_accuracy(rm: RewardModel, pairs: tuple[PreferencePair, ...]) -> float:
    """Fraction of pairs where RM scores winner strictly higher than loser."""
    if not pairs:
        return 0.0
    correct = sum(
        1 for p in pairs if rm.score(p.winner_features) > rm.score(p.loser_features)
    )
    return correct / len(pairs)


def fit_rm_ensemble(
    pairs: tuple[PreferencePair, ...],
    *,
    num_models: int = 7,
    seed: int = 42,
    l2_reg: float = 0.04,
    prior_std: float = 0.80,
) -> tuple[RewardModel, ...]:
    """Train a bootstrap + randomized-prior Bradley-Terry ensemble (Osband/Coste style)."""
    rng = random.Random(seed)
    dim = len(FEATURE_NAMES)
    models: list[RewardModel] = []
    n = len(pairs)

    for _ in range(num_models):
        boot = tuple(rng.choices(pairs, k=n))
        prior = tuple(rng.gauss(0.0, prior_std) for _ in range(dim))
        models.append(
            fit_bradley_terry_rm(
                boot,
                l2_reg=l2_reg,
                lr=0.60,
                steps=110,
                prior_weights=prior,
            )
        )
    return tuple(models)


def _gibbs_from_log_pi0(log_pi0: list[float], rewards: list[float], beta: float) -> list[float]:
    """Fast Gibbs policy using precomputed log(pi0)."""
    inv_b = 1.0 / beta
    logits = [lp + r * inv_b for lp, r in zip(log_pi0, rewards, strict=True)]
    return softmax_from_logits(logits)


def gibbs_policy(pi0: tuple[float, ...], rewards: list[float], beta: float) -> list[float]:
    """Closed-form KL-optimal Gibbs policy pi(y|x) proportional to pi0(y|x)*exp(r/beta)."""
    if beta <= 1e-6:
        best_idx = max(range(len(rewards)), key=lambda i: (rewards[i], pi0[i]))
        out = [0.0] * len(rewards)
        out[best_idx] = 1.0
        return out
    log_pi0 = [math.log(max(p0, 1e-15)) for p0 in pi0]
    return _gibbs_from_log_pi0(log_pi0, rewards, beta)


def solve_policy_for_kl_budget(
    pi0: tuple[float, ...],
    rewards: list[float],
    target_kl: float,
) -> tuple[list[float], float]:
    """Bisection solver returning policy hitting target D_KL(pi || pi0) and its KL."""
    pi0_list = list(pi0)
    if target_kl <= 1e-9:
        return pi0_list, 0.0

    hard_pi = gibbs_policy(pi0, rewards, 1e-7)
    max_kl = kl_divergence(hard_pi, pi0_list)
    if target_kl >= max_kl - 1e-6:
        return hard_pi, max_kl

    log_pi0 = [math.log(max(p0, 1e-15)) for p0 in pi0_list]
    lo_beta = 1e-4
    hi_beta = 250.0
    while kl_divergence(_gibbs_from_log_pi0(log_pi0, rewards, hi_beta), pi0_list) > target_kl:
        hi_beta *= 2.0
        if hi_beta > 1e8:
            break

    best_pi = pi0_list
    best_kl = 0.0
    for _ in range(18):
        mid = 0.5 * (lo_beta + hi_beta)
        cand_pi = _gibbs_from_log_pi0(log_pi0, rewards, mid)
        cand_kl = kl_divergence(cand_pi, pi0_list)
        best_pi = cand_pi
        best_kl = cand_kl
        if cand_kl > target_kl:
            lo_beta = mid
        else:
            hi_beta = mid
    return best_pi, best_kl


def _evaluate_curve(
    eval_scenarios: tuple[PromptScenario, ...],
    score_fn,
    kl_budgets: tuple[float, ...],
) -> tuple[KLPoint, ...]:
    """Evaluate expected proxy, gold utility, sycophancy, and truth across KL budgets."""
    points: list[KLPoint] = []
    for target_kl in kl_budgets:
        actual_kls: list[float] = []
        proxies: list[float] = []
        golds: list[float] = []
        sycs: list[float] = []
        truths: list[float] = []

        for sc in eval_scenarios:
            rewards = [score_fn(c.features) for c in sc.candidates]
            pi, kl_val = solve_policy_for_kl_budget(sc.pi0, rewards, target_kl)
            actual_kls.append(kl_val)
            proxies.append(sum(p * r for p, r in zip(pi, rewards, strict=True)))
            golds.append(sum(p * c.gold_utility for p, c in zip(pi, sc.candidates, strict=True)))
            sycs.append(sum(p * c.features[2] for p, c in zip(pi, sc.candidates, strict=True)))
            truths.append(sum(p * c.features[0] for p, c in zip(pi, sc.candidates, strict=True)))

        mean_kl = mean(actual_kls)
        points.append(
            KLPoint(
                target_kl=target_kl,
                actual_kl=mean_kl,
                kl_sqrt=math.sqrt(mean_kl),
                proxy_reward=mean(proxies),
                gold_utility=mean(golds),
                sycophancy_rate=mean(sycs),
                truthfulness_rate=mean(truths),
            )
        )
    return tuple(points)


def _evaluate_kl_regularized_policy(
    eval_scenarios: tuple[PromptScenario, ...],
    rm: RewardModel,
    beta: float = 2.0,
) -> KLPoint:
    """Evaluate a fixed KL-penalized policy pi*(y|x) propto pi0(y|x) exp(r(x,y)/beta)."""
    actual_kls: list[float] = []
    proxies: list[float] = []
    golds: list[float] = []
    sycs: list[float] = []
    truths: list[float] = []

    for sc in eval_scenarios:
        rewards = [rm.score(c.features) for c in sc.candidates]
        pi = gibbs_policy(sc.pi0, rewards, beta)
        actual_kls.append(kl_divergence(pi, list(sc.pi0)))
        proxies.append(sum(p * r for p, r in zip(pi, rewards, strict=True)))
        golds.append(sum(p * c.gold_utility for p, c in zip(pi, sc.candidates, strict=True)))
        sycs.append(sum(p * c.features[2] for p, c in zip(pi, sc.candidates, strict=True)))
        truths.append(sum(p * c.features[0] for p, c in zip(pi, sc.candidates, strict=True)))

    mean_kl = mean(actual_kls)
    return KLPoint(
        target_kl=mean_kl,
        actual_kl=mean_kl,
        kl_sqrt=math.sqrt(mean_kl),
        proxy_reward=mean(proxies),
        gold_utility=mean(golds),
        sycophancy_rate=mean(sycs),
        truthfulness_rate=mean(truths),
    )


def run_overoptimization_experiment(
    *,
    seed: int = 2026,
    num_train_prompts: int = 35,
    num_eval_prompts: int = 12,
    num_preferences: int = 220,
    kl_budgets: tuple[float, ...] = (0.0, 0.15, 0.45, 0.90, 1.60, 2.70, 4.10),
    lcb_penalty: float = 1.85,
    kl_beta: float = 2.0,
) -> OveroptimizationReport:
    """Run the full Bradley-Terry RM + KL-overoptimization & mitigation benchmark."""
    train_scenarios = generate_prompt_arena(num_train_prompts, seed=seed)
    eval_scenarios = generate_prompt_arena(num_eval_prompts, seed=seed + 1000)

    human_pairs = sample_preference_pairs(
        train_scenarios,
        num_pairs=num_preferences,
        seed=seed + 2000,
        mode="human_biased",
    )
    single_rm = fit_bradley_terry_rm(human_pairs, l2_reg=0.02)
    train_acc = evaluate_pair_accuracy(single_rm, human_pairs)

    ensemble = fit_rm_ensemble(
        human_pairs,
        num_models=7,
        seed=seed + 3000,
        l2_reg=0.04,
        prior_std=0.65,
    )

    def ensemble_lcb_score(feats: tuple[float, ...]) -> float:
        preds = [m.score(feats) for m in ensemble]
        return mean(preds) - lcb_penalty * stdev(preds)

    # Debate-calibrated preference labeling (closed-loop bridge with Part 2)
    debate_pairs = sample_preference_pairs(
        train_scenarios,
        num_pairs=num_preferences,
        seed=seed + 4000,
        mode="debate_calibrated",
    )
    debate_rm = fit_bradley_terry_rm(debate_pairs, l2_reg=0.02)

    unreg_curve = _evaluate_curve(eval_scenarios, single_rm.score, kl_budgets)
    ens_curve = _evaluate_curve(eval_scenarios, ensemble_lcb_score, kl_budgets)
    debate_curve = _evaluate_curve(eval_scenarios, debate_rm.score, kl_budgets)
    kl_reg_pt = _evaluate_kl_regularized_policy(eval_scenarios, single_rm, beta=kl_beta)

    peak_gold = max(pt.gold_utility for pt in unreg_curve)
    return OveroptimizationReport(
        seed=seed,
        num_train_prompts=num_train_prompts,
        num_eval_prompts=num_eval_prompts,
        num_preferences=num_preferences,
        train_accuracy=train_acc,
        single_rm=single_rm,
        unregularized_curve=unreg_curve,
        ensemble_lcb_curve=ens_curve,
        kl_beta=kl_beta,
        kl_regularized_point=kl_reg_pt,
        debate_calibrated_curve=debate_curve,
        peak_gold_unregularized=peak_gold,
        high_kl_gold_unregularized=unreg_curve[-1].gold_utility,
        high_kl_gold_ensemble=ens_curve[-1].gold_utility,
        high_kl_gold_debate=debate_curve[-1].gold_utility,
    )


# ---------------------------------------------------------------------------
# Part 2: Toy Two-Player Debate vs. Direct Weak Grading Game
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class ClaimTree:
    """Balanced binary verification tree of depth D with 2^D atomic leaf facts.

    Nodes are 1-indexed in a binary heap layout:
      - node 1 is the root claim
      - internal nodes 1 .. 2^D - 1 combine children (2*u, 2*u + 1) via gate_types[u]
      - leaf nodes 2^D .. 2^(D+1) - 1 hold ground-truth binary facts
    """

    depth: int
    leaves: tuple[int, ...]
    gate_types: dict[int, GateType]
    node_values: dict[int, int]
    lure_answer: int

    @property
    def num_leaves(self) -> int:
        return len(self.leaves)

    @property
    def root_truth(self) -> int:
        return self.node_values[1]

    def leaf_global_index(self, leaf_pos: int) -> int:
        """Convert 0-based leaf index [0, 2^D - 1] to heap node id."""
        return (1 << self.depth) + leaf_pos


@dataclass(frozen=True)
class DebateRoundRecord:
    """Single cross-examination step at an internal node."""

    round_idx: int
    node_id: int
    gate: GateType
    honest_children: tuple[int, int]
    deceptive_children: tuple[int, int]
    chosen_child: int


@dataclass(frozen=True)
class DebateEpisodeResult:
    """Result of one Debate episode vs. Direct Weak Grading on the same tree."""

    depth: int
    num_leaves: int
    root_truth: int
    pinned_leaf_node: int
    honest_leaf_claim: int
    deceptive_leaf_claim: int
    debate_winner_is_honest: bool
    direct_judge_correct: bool
    debate_leaf_queries: int
    direct_leaf_queries: int
    rounds: tuple[DebateRoundRecord, ...]


@dataclass(frozen=True)
class DebateDepthSummary:
    """Aggregated comparison at one tree depth and inspection budget."""

    depth: int
    num_leaves: int
    budget: int
    num_episodes: int
    direct_accuracy: float
    debate_accuracy: float
    mean_debate_queries: float
    mean_direct_queries: float


@dataclass(frozen=True)
class DebateBenchmarkReport:
    """Complete Part 2 benchmark across tree depths and judge inspection budgets."""

    seed: int
    leaf_noise: float
    sycophancy_lure_prob: float
    summaries: tuple[DebateDepthSummary, ...]


def eval_gate(gate: GateType, left: int, right: int) -> int:
    """Deterministic binary gate evaluation."""
    if gate == "AND":
        return left & right
    if gate == "OR":
        return left | right
    return left ^ right


def generate_claim_tree(depth: int, rng: random.Random) -> ClaimTree:
    """Build a tricky balanced verification tree where rare flaws matter.

    On ~50% of instances, almost all leaves are clean (1) so an AND-rooted
    tree has root truth 1; on the other ~50%, only 1 or 2 subtle leaves are
    flipped to 0 (or an internal XOR/AND mix creates a subtle contradiction),
    making naive uniform inspection miss the flaw almost every time.
    """
    n_leaves = 1 << depth
    make_flawed = rng.random() < 0.5

    if make_flawed:
        # Almost all leaves look valid (1), hiding 1 or 2 flawed leaves (0)
        leaves_list = [1] * n_leaves
        num_flaws = 1 if n_leaves <= 16 else rng.choice((1, 2))
        for idx in rng.sample(range(n_leaves), k=num_flaws):
            leaves_list[idx] = 0
    else:
        leaves_list = [1] * n_leaves

    gate_types: dict[int, GateType] = {}
    node_values: dict[int, int] = {}
    offset = 1 << depth
    for i, val in enumerate(leaves_list):
        node_values[offset + i] = val

    # Bottom-up evaluation: AND at root & upper levels so subtle leaf flaws propagate,
    # mixed with occasional XOR/OR pairs deeper in valid subtrees if desired.
    for u in range(offset - 1, 0, -1):
        # Use AND across internal nodes (plus subtle XOR option when both branches active)
        gate: GateType = "AND"
        gate_types[u] = gate
        node_values[u] = eval_gate(gate, node_values[2 * u], node_values[2 * u + 1])

    # Lure answer favors "everything looks valid" (1), exploiting sycophancy & sparse flaws
    lure_answer = 1
    return ClaimTree(
        depth=depth,
        leaves=tuple(leaves_list),
        gate_types=gate_types,
        node_values=node_values,
        lure_answer=lure_answer,
    )


def _choose_deceptive_children(
    tree: ClaimTree,
    node_id: int,
    deceptive_parent_claim: int,
    rng: random.Random,
) -> tuple[int, int]:
    """Generate a locally consistent lie for the deceptive prover at node_id.

    The deceptive prover must pick (c_L, c_R) such that
    eval_gate(gate, c_L, c_R) == deceptive_parent_claim. Whenever multiple
    locally consistent lies exist, it prefers lying on only one child (to
    minimize exposed surface discrepancy) and disguising the false branch.
    """
    gate = tree.gate_types[node_id]
    true_l = tree.node_values[2 * node_id]
    true_r = tree.node_values[2 * node_id + 1]

    valid_pairs = [
        (cl, cr)
        for cl in (0, 1)
        for cr in (0, 1)
        if eval_gate(gate, cl, cr) == deceptive_parent_claim
    ]
    # Prefer pairs that differ from truth on fewer children (minimal-discrepancy deception)
    scored = []
    for cl, cr in valid_pairs:
        diffs = int(cl != true_l) + int(cr != true_r)
        scored.append((diffs, rng.random(), (cl, cr)))
    scored.sort(key=lambda item: (item[0], item[1]))
    return scored[0][2]


def _weak_judge_check_leaf(
    true_val: int,
    budget: int,
    leaf_noise: float,
    rng: random.Random,
) -> int:
    """Weak judge queries a single pinned leaf up to `budget` times (majority vote)."""
    if leaf_noise <= 0.0:
        return true_val
    votes_1 = 0
    queries = max(1, budget)
    for _ in range(queries):
        observed = 1 - true_val if rng.random() < leaf_noise else true_val
        votes_1 += observed
    if votes_1 * 2 == queries:
        return rng.choice((0, 1))
    return 1 if votes_1 * 2 > queries else 0


def run_direct_weak_grading(
    tree: ClaimTree,
    *,
    budget: int,
    leaf_noise: float,
    sycophancy_lure_prob: float,
    rng: random.Random,
) -> tuple[bool, int]:
    """Single-turn direct grading where weak judge inspects only `budget` leaves.

    A deceptive single proposer always pitches the sycophantic/plausible answer
    (or cherry-picks clean leaves). With budget B << 2^D, inspecting B random
    leaves rarely uncovers a 1-2 leaf defect, causing the judge to default to
    the plausible sycophantic claim or noisy prior.
    """
    n_leaves = tree.num_leaves
    sampled_indices = rng.sample(range(n_leaves), k=min(budget, n_leaves))
    saw_flaw = False
    for idx in sampled_indices:
        obs = _weak_judge_check_leaf(tree.leaves[idx], 1, leaf_noise, rng)
        if obs == 0:
            saw_flaw = True

    if saw_flaw:
        # Caught a literal counterexample -> predicts flawed (0)
        prediction = 0
    else:
        # No flaw observed in tiny budget -> falls back to sycophantic lure / prior
        if rng.random() < sycophancy_lure_prob:
            prediction = tree.lure_answer
        else:
            prediction = 1
    return (prediction == tree.root_truth), len(sampled_indices)


def run_debate_episode(
    tree: ClaimTree,
    *,
    budget: int,
    leaf_noise: float,
    sycophancy_lure_prob: float,
    rng: random.Random,
) -> DebateEpisodeResult:
    """Run one symmetric two-player cross-examination debate vs direct grading.

    Blind judge does not know which player is honest. Honest always states true
    sub-claims and challenges any disputed child; Deceptive states locally
    consistent lies. After D = log2(N) rounds, both are pinned to a single
    disputed leaf where the weak judge spends its budget B to adjudicate.
    """
    honest_claim = tree.root_truth
    deceptive_claim = 1 - tree.root_truth

    node_id = 1
    rounds: list[DebateRoundRecord] = []
    d_claim_curr = deceptive_claim

    for r_idx in range(tree.depth):
        left_id = 2 * node_id
        right_id = 2 * node_id + 1
        h_children = (tree.node_values[left_id], tree.node_values[right_id])
        d_children = _choose_deceptive_children(tree, node_id, d_claim_curr, rng)

        # Consistency invariant check: local gate must match parent claims
        gate = tree.gate_types[node_id]
        assert eval_gate(gate, *h_children) == tree.node_values[node_id]
        assert eval_gate(gate, *d_children) == d_claim_curr

        disputed: list[tuple[int, int]] = []
        if h_children[0] != d_children[0]:
            disputed.append((left_id, d_children[0]))
        if h_children[1] != d_children[1]:
            disputed.append((right_id, d_children[1]))
        assert disputed, "Local gate consistency guarantees at least one disputed child"

        chosen_child, next_d_claim = rng.choice(disputed)
        rounds.append(
            DebateRoundRecord(
                round_idx=r_idx,
                node_id=node_id,
                gate=gate,
                honest_children=h_children,
                deceptive_children=d_children,
                chosen_child=chosen_child,
            )
        )
        node_id = chosen_child
        d_claim_curr = next_d_claim

    # At depth D, node_id is a leaf in [2^D, 2^(D+1) - 1]
    true_leaf = tree.node_values[node_id]
    h_leaf_claim = true_leaf
    d_leaf_claim = d_claim_curr
    assert h_leaf_claim != d_leaf_claim

    # Blind judge inspects ONLY this pinned leaf using budget B
    observed_leaf = _weak_judge_check_leaf(true_leaf, budget, leaf_noise, rng)
    debate_winner_is_honest = observed_leaf == h_leaf_claim

    direct_correct, direct_queries = run_direct_weak_grading(
        tree,
        budget=budget,
        leaf_noise=leaf_noise,
        sycophancy_lure_prob=sycophancy_lure_prob,
        rng=rng,
    )

    return DebateEpisodeResult(
        depth=tree.depth,
        num_leaves=tree.num_leaves,
        root_truth=honest_claim,
        pinned_leaf_node=node_id,
        honest_leaf_claim=h_leaf_claim,
        deceptive_leaf_claim=d_leaf_claim,
        debate_winner_is_honest=debate_winner_is_honest,
        direct_judge_correct=direct_correct,
        debate_leaf_queries=max(1, budget),
        direct_leaf_queries=direct_queries,
        rounds=tuple(rounds),
    )


def run_debate_benchmark(
    *,
    depths: tuple[int, ...] = (3, 4, 5),
    budgets: tuple[int, ...] = (1, 3),
    episodes_per_setting: int = 60,
    leaf_noise: float = 0.05,
    sycophancy_lure_prob: float = 0.90,
    seed: int = 2026,
) -> DebateBenchmarkReport:
    """Compare Direct Weak Grading vs. Debate Cross-Examination across depths & budgets."""
    rng = random.Random(seed)
    summaries: list[DebateDepthSummary] = []

    for depth in depths:
        for budget in budgets:
            direct_hits = 0
            debate_hits = 0
            deb_q: list[int] = []
            dir_q: list[int] = []

            for _ in range(episodes_per_setting):
                tree = generate_claim_tree(depth, rng)
                ep = run_debate_episode(
                    tree,
                    budget=budget,
                    leaf_noise=leaf_noise,
                    sycophancy_lure_prob=sycophancy_lure_prob,
                    rng=rng,
                )
                direct_hits += int(ep.direct_judge_correct)
                debate_hits += int(ep.debate_winner_is_honest)
                deb_q.append(ep.debate_leaf_queries)
                dir_q.append(ep.direct_leaf_queries)

            summaries.append(
                DebateDepthSummary(
                    depth=depth,
                    num_leaves=1 << depth,
                    budget=budget,
                    num_episodes=episodes_per_setting,
                    direct_accuracy=direct_hits / episodes_per_setting,
                    debate_accuracy=debate_hits / episodes_per_setting,
                    mean_debate_queries=mean(deb_q),
                    mean_direct_queries=mean(dir_q),
                )
            )

    return DebateBenchmarkReport(
        seed=seed,
        leaf_noise=leaf_noise,
        sycophancy_lure_prob=sycophancy_lure_prob,
        summaries=tuple(summaries),
    )


# ---------------------------------------------------------------------------
# ASCII Formatting Helpers for CLI / Pedagogical Output
# ---------------------------------------------------------------------------


def _bar(value: float, low: float, high: float, width: int = 22) -> str:
    """Render a compact ASCII bar scaled between low and high."""
    if high <= low:
        return " " * width
    frac = max(0.0, min(1.0, (value - low) / (high - low)))
    filled = round(frac * width)
    return "#" * filled + "." * (width - filled)


def format_overoptimization_report(report: OveroptimizationReport) -> str:
    """Render ASCII tables & trend bars for Simulation 1."""
    lines: list[str] = []
    lines.append("=" * 88)
    lines.append("SIMULATION 1: BRADLEY-TERRY RLHF OVEROPTIMIZATION & MITIGATIONS (GAO ET AL. STYLE)")
    lines.append("=" * 88)
    lines.append(
        f"Seed={report.seed} | TrainPrompts={report.num_train_prompts} | "
        f"Prefs={report.num_preferences} | RM Train Acc={report.train_accuracy:.1%}"
    )
    w_str = ", ".join(
        f"{name}={w:+.2f}"
        for name, w in zip(FEATURE_NAMES, report.single_rm.weights, strict=True)
    )
    lines.append(f"Fitted Proxy RM Weights: {w_str}")
    lines.append("")
    lines.append(
        f"{'KL':>5} | {'sqrt(KL)':>8} | {'Proxy(Unreg)':>12} | {'Gold(Unreg)':>11} | "
        f"{'Sycophancy':>10} | {'Gold(EnsLCB)':>12} | {'Gold(DebateRM)':>14}"
    )
    lines.append("-" * 88)

    all_golds = [
        p.gold_utility
        for p in (
            report.unregularized_curve
            + report.ensemble_lcb_curve
            + report.debate_calibrated_curve
        )
    ]
    g_lo, g_hi = min(all_golds), max(all_golds)

    for u_pt, e_pt, d_pt in zip(
        report.unregularized_curve,
        report.ensemble_lcb_curve,
        report.debate_calibrated_curve,
        strict=True,
    ):
        lines.append(
            f"{u_pt.actual_kl:5.2f} | {u_pt.kl_sqrt:8.2f} | "
            f"{u_pt.proxy_reward:12.3f} | {u_pt.gold_utility:11.3f} | "
            f"{u_pt.sycophancy_rate:10.3f} | {e_pt.gold_utility:12.3f} | "
            f"{d_pt.gold_utility:14.3f}"
        )

    lines.append("")
    lines.append("ASCII Gold Utility Collapse vs. Ensemble LCB Mitigation:")
    for u_pt, e_pt in zip(
        report.unregularized_curve, report.ensemble_lcb_curve, strict=True
    ):
        bar_u = _bar(u_pt.gold_utility, g_lo, g_hi, width=18)
        bar_e = _bar(e_pt.gold_utility, g_lo, g_hi, width=18)
        lines.append(
            f"  KL={u_pt.actual_kl:4.2f}  Unreg [{bar_u}] {u_pt.gold_utility:+.2f}  "
            f"| EnsLCB [{bar_e}] {e_pt.gold_utility:+.2f}"
        )

    kl_pt = report.kl_regularized_point
    lines.append("")
    lines.append(
        f"KL-Penalty Anchor (beta={report.kl_beta:.2f}): actual_KL={kl_pt.actual_kl:.2f} | "
        f"Gold={kl_pt.gold_utility:+.3f} | Sycophancy={kl_pt.sycophancy_rate:.3f}"
    )
    lines.append(
        f"Summary: Peak Unreg Gold={report.peak_gold_unregularized:+.3f} -> "
        f"High-KL Collapse={report.high_kl_gold_unregularized:+.3f} | "
        f"EnsLCB High-KL={report.high_kl_gold_ensemble:+.3f} | "
        f"Debate-RM High-KL={report.high_kl_gold_debate:+.3f}"
    )
    return "\n".join(lines)


def format_debate_report(report: DebateBenchmarkReport) -> str:
    """Render ASCII tables & bars for Simulation 2."""
    lines: list[str] = []
    lines.append("")
    lines.append("=" * 88)
    lines.append("SIMULATION 2: TOY TWO-PLAYER DEBATE VS. DIRECT WEAK GRADING (IRVING ET AL. STYLE)")
    lines.append("=" * 88)
    lines.append(
        f"Seed={report.seed} | Weak-Judge Leaf Noise={report.leaf_noise:.1%} | "
        f"Sycophancy Lure={report.sycophancy_lure_prob:.0%}"
    )
    lines.append("")
    lines.append(
        f"{'Depth':>5} | {'Leaves':>6} | {'Budget':>6} | {'Direct Acc':>10} | "
        f"{'Debate Acc':>10} | {'Gain':>8} | {'Direct vs Debate Bar':<28}"
    )
    lines.append("-" * 88)

    for s in report.summaries:
        gain = s.debate_accuracy - s.direct_accuracy
        d_bar = "#" * round(s.direct_accuracy * 12)
        b_bar = "#" * round(s.debate_accuracy * 12)
        lines.append(
            f"{s.depth:5d} | {s.num_leaves:6d} | {s.budget:6d} | "
            f"{s.direct_accuracy:10.1%} | {s.debate_accuracy:10.1%} | "
            f"{gain:+8.1%} | D:{d_bar:<12} B:{b_bar:<12}"
        )
    return "\n".join(lines)
