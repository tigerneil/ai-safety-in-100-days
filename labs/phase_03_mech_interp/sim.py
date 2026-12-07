"""Pure Python 3.12 simulation of Phase 3 mechanistic interpretability primitives.

Implements three coupled white-box modules without external ML dependencies:
1. Toy Model of Superposition: packs n > m sparse features into m bottleneck dimensions
   using ReLU(W^T W x + b) trained via analytic gradients and Adam.
2. Sparse Dictionary / Autoencoder (L1 and Top-K): trained on the bottleneck activations
   h = W x from Module 1, measuring true-feature recovery vs. raw bottleneck neurons.
3. Activation & Path Patching in a 2-Layer Residual-Stream Circuit: localizes injected
   causal bottlenecks and separates direct vs. indirect (2-hop) paths.
"""

from __future__ import annotations

import math
import random
from dataclasses import dataclass
from typing import Literal

COMPONENTS: tuple[str, ...] = ("head_0a", "head_0b", "mlp_0", "head_1a")
VOCAB: dict[str, int] = {
    "BOB": 0,
    "CAROL": 1,
    "ALICE": 2,
    "KEY_A": 3,
    "KEY_B": 4,
    "QUERY": 5,
}
D_MODEL = 11
SEQ_LEN = 3

# Residual stream coordinate layout (all orthogonal unit axes):
DIM_BOB = 0
DIM_CAROL = 1
DIM_ALICE = 2
DIM_KEY_A = 3
DIM_KEY_B = 4
DIM_PREV_ENTITY = 5
DIM_POS_0 = 6
DIM_POS_1 = 7
DIM_POS_2 = 8
DIM_LOGIT_BOB = 9
DIM_LOGIT_CAROL = 10


def dot(a: list[float], b: list[float]) -> float:
    """Return Euclidean inner product of two equal-length vectors."""
    total = 0.0
    for x, y in zip(a, b):
        total += x * y
    return total


def vec_norm(a: list[float]) -> float:
    """Return L2 norm of a vector."""
    return math.sqrt(dot(a, a))


def cosine_similarity(a: list[float], b: list[float]) -> float:
    """Return signed cosine similarity, or 0.0 if either vector has negligible norm."""
    na = vec_norm(a)
    nb = vec_norm(b)
    if na < 1e-12 or nb < 1e-12:
        return 0.0
    return dot(a, b) / (na * nb)


def matvec(mat: list[list[float]], vec: list[float]) -> list[float]:
    """Multiply matrix (rows x cols) by vector (cols)."""
    return [dot(row, vec) for row in mat]


def softmax(logits: list[float]) -> list[float]:
    """Compute numerically stable softmax probabilities."""
    m = max(logits)
    exps = [math.exp(v - m) for v in logits]
    denom = sum(exps) or 1.0
    return [e / denom for e in exps]


def _zeros(rows: int, cols: int) -> list[list[float]]:
    return [[0.0] * cols for _ in range(rows)]


def _column(mat: list[list[float]], col_idx: int) -> list[float]:
    return [mat[r][col_idx] for r in range(len(mat))]


def _sample_sparse_features(
    rng: random.Random,
    n_features: int,
    active_prob: float,
) -> list[float]:
    return [rng.random() if rng.random() < active_prob else 0.0 for _ in range(n_features)]


# ---------------------------------------------------------------------------
# Module 1: Toy Model of Superposition
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class ToySuperpositionResult:
    """Summary of a trained Toy Model of Superposition ReLU(W^T W x + b)."""

    n_features: int
    m_bottleneck: int
    sparsity: float
    final_mse: float
    weights: list[list[float]]
    biases: list[float]
    feature_norms: list[float]
    active_feature_count: int
    mean_abs_interference: float
    max_abs_interference: float
    antipodal_pairs: int


def superposition_loss_and_grads(
    weights: list[list[float]],
    biases: list[float],
    batch_x: list[list[float]],
    importance: list[float] | None = None,
) -> tuple[float, list[list[float]], list[float]]:
    """Compute weighted MSE loss and exact analytic gradients for ReLU(W^T W x + b)."""
    m_dim = len(weights)
    n_dim = len(biases)
    imp = importance if importance is not None else [1.0] * n_dim
    batch_size = max(1, len(batch_x))
    inv_b = 2.0 / batch_size

    grad_w = _zeros(m_dim, n_dim)
    grad_b = [0.0] * n_dim
    total_loss = 0.0

    for x in batch_x:
        h = [0.0] * m_dim
        for r in range(m_dim):
            wr = weights[r]
            s = 0.0
            for j in range(n_dim):
                s += wr[j] * x[j]
            h[r] = s

        grad_z = [0.0] * n_dim
        for i in range(n_dim):
            z_i = biases[i]
            for r in range(m_dim):
                z_i += weights[r][i] * h[r]
            if z_i > 0.0:
                diff = z_i - x[i]
                total_loss += imp[i] * diff * diff
                grad_z[i] = inv_b * imp[i] * diff
            else:
                total_loss += imp[i] * x[i] * x[i]

        grad_h = [0.0] * m_dim
        for r in range(m_dim):
            wr = weights[r]
            s = 0.0
            for i in range(n_dim):
                s += wr[i] * grad_z[i]
            grad_h[r] = s

        for r in range(m_dim):
            gw_r = grad_w[r]
            hr = h[r]
            ghr = grad_h[r]
            for i in range(n_dim):
                gw_r[i] += hr * grad_z[i] + ghr * x[i]

        for i in range(n_dim):
            grad_b[i] += grad_z[i]

    return total_loss / batch_size, grad_w, grad_b


def train_toy_superposition(
    n_features: int = 6,
    m_bottleneck: int = 3,
    sparsity: float = 0.92,
    steps: int = 450,
    batch_size: int = 32,
    lr: float = 0.04,
    seed: int = 42,
    importance: list[float] | None = None,
) -> ToySuperpositionResult:
    """Train ReLU(W^T W x + b) in pure Python via Adam to study feature superposition."""
    if not (0.0 <= sparsity < 1.0):
        raise ValueError("sparsity must lie in [0.0, 1.0).")
    active_prob = 1.0 - sparsity
    rng = random.Random(seed)

    weights = [[rng.gauss(0.0, 0.4) for _ in range(n_features)] for _ in range(m_bottleneck)]
    biases = [0.0] * n_features

    m_w = _zeros(m_bottleneck, n_features)
    v_w = _zeros(m_bottleneck, n_features)
    m_b = [0.0] * n_features
    v_b = [0.0] * n_features
    beta1, beta2, eps = 0.9, 0.999, 1e-8

    for step in range(1, steps + 1):
        batch_x = [
            _sample_sparse_features(rng, n_features, active_prob) for _ in range(batch_size)
        ]
        _, grad_w, grad_b = superposition_loss_and_grads(weights, biases, batch_x, importance)
        corr1 = 1.0 - beta1**step
        corr2 = 1.0 - beta2**step

        for r in range(m_bottleneck):
            for i in range(n_features):
                g = grad_w[r][i]
                m_w[r][i] = beta1 * m_w[r][i] + (1.0 - beta1) * g
                v_w[r][i] = beta2 * v_w[r][i] + (1.0 - beta2) * g * g
                weights[r][i] -= lr * (m_w[r][i] / corr1) / (math.sqrt(v_w[r][i] / corr2) + eps)

        for i in range(n_features):
            g = grad_b[i]
            m_b[i] = beta1 * m_b[i] + (1.0 - beta1) * g
            v_b[i] = beta2 * v_b[i] + (1.0 - beta2) * g * g
            biases[i] -= lr * (m_b[i] / corr1) / (math.sqrt(v_b[i] / corr2) + eps)

    eval_rng = random.Random(seed + 999)
    eval_batch = [
        _sample_sparse_features(eval_rng, n_features, active_prob) for _ in range(400)
    ]
    final_mse, _, _ = superposition_loss_and_grads(weights, biases, eval_batch, importance)

    cols = [_column(weights, i) for i in range(n_features)]
    norms = [vec_norm(col) for col in cols]
    active_idx = [i for i, nrm in enumerate(norms) if nrm >= 0.5]

    abs_interferences: list[float] = []
    antipodal = 0
    for idx_a, i in enumerate(active_idx):
        for j in active_idx[idx_a + 1 :]:
            c = cosine_similarity(cols[i], cols[j])
            abs_interferences.append(abs(c))
            if c <= -0.90:
                antipodal += 1

    mean_interf = sum(abs_interferences) / len(abs_interferences) if abs_interferences else 0.0
    max_interf = max(abs_interferences) if abs_interferences else 0.0

    return ToySuperpositionResult(
        n_features=n_features,
        m_bottleneck=m_bottleneck,
        sparsity=sparsity,
        final_mse=final_mse,
        weights=weights,
        biases=biases,
        feature_norms=norms,
        active_feature_count=len(active_idx),
        mean_abs_interference=mean_interf,
        max_abs_interference=max_interf,
        antipodal_pairs=antipodal,
    )


# ---------------------------------------------------------------------------
# Module 2: Sparse Dictionary / SAE Trained on Bottleneck Activations h = W x
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class SparseDictionaryResult:
    """Evaluation of an SAE dictionary trained on bottleneck activations h = W x."""

    mode: Literal["l1", "topk"]
    d_sae: int
    l1_coef: float
    top_k: int | None
    mean_max_cosine_sae: float
    min_max_cosine_sae: float
    per_feature_cosine_sae: list[float]
    mean_max_cosine_raw_signed: float
    mean_max_cosine_raw_abs: float
    recovered_features_sae: int
    recovered_features_raw_signed: int
    mean_l0: float
    dead_latents: int
    recon_mse: float
    fvu: float
    decoder_cols: list[list[float]]


def train_sparse_dictionary(
    superposition: ToySuperpositionResult,
    d_sae: int = 12,
    mode: Literal["l1", "topk"] = "l1",
    l1_coef: float = 0.08,
    top_k: int = 2,
    steps: int = 450,
    batch_size: int = 32,
    lr: float = 0.03,
    seed: int = 7,
) -> SparseDictionaryResult:
    """Train an L1 or Top-K SAE on h = W x and compare against raw bottleneck neurons."""
    weights = superposition.weights
    m_dim = superposition.m_bottleneck
    n_dim = superposition.n_features
    active_prob = 1.0 - superposition.sparsity
    rng = random.Random(seed)

    # Unit-norm decoder columns, encoder initialized as decoder transpose.
    w_dec = [[rng.gauss(0.0, 1.0) for _ in range(d_sae)] for _ in range(m_dim)]
    for j in range(d_sae):
        col_norm = vec_norm(_column(w_dec, j)) or 1.0
        for r in range(m_dim):
            w_dec[r][j] /= col_norm
    w_enc = [[w_dec[r][j] for r in range(m_dim)] for j in range(d_sae)]
    b_enc = [0.0] * d_sae
    b_dec = [0.0] * m_dim

    m_e, v_e = _zeros(d_sae, m_dim), _zeros(d_sae, m_dim)
    m_d, v_d = _zeros(m_dim, d_sae), _zeros(m_dim, d_sae)
    m_be, v_be = [0.0] * d_sae, [0.0] * d_sae
    m_bd, v_bd = [0.0] * m_dim, [0.0] * m_dim
    beta1, beta2, eps = 0.9, 0.999, 1e-8
    inv_b = 2.0 / batch_size
    l1_b = l1_coef / batch_size if mode == "l1" else 0.0

    for step in range(1, steps + 1):
        g_e = _zeros(d_sae, m_dim)
        g_d = _zeros(m_dim, d_sae)
        g_be = [0.0] * d_sae
        g_bd = [0.0] * m_dim

        for _ in range(batch_size):
            x = _sample_sparse_features(rng, n_dim, active_prob)
            h = matvec(weights, x)
            hc = [h[r] - b_dec[r] for r in range(m_dim)]

            pre = [dot(w_enc[j], hc) + b_enc[j] for j in range(d_sae)]
            f = [max(0.0, val) for val in pre]
            if mode == "topk":
                active_pairs = sorted(
                    ((f[j], j) for j in range(d_sae) if f[j] > 0.0),
                    reverse=True,
                )
                keep = {idx for _, idx in active_pairs[:top_k]}
                for j in range(d_sae):
                    if j not in keep:
                        f[j] = 0.0

            active_latents = [j for j in range(d_sae) if f[j] > 0.0]
            grad_hhat = [0.0] * m_dim
            for r in range(m_dim):
                hhat_r = b_dec[r]
                wdr = w_dec[r]
                for j in active_latents:
                    hhat_r += wdr[j] * f[j]
                g = inv_b * (hhat_r - h[r])
                grad_hhat[r] = g
                g_bd[r] += g
                gdr = g_d[r]
                for j in active_latents:
                    gdr[j] += g * f[j]

            for j in active_latents:
                g_pre = l1_b
                for r in range(m_dim):
                    g_pre += w_dec[r][j] * grad_hhat[r]
                g_be[j] += g_pre
                gej = g_e[j]
                wej = w_enc[j]
                for r in range(m_dim):
                    gej[r] += g_pre * hc[r]
                    g_bd[r] -= wej[r] * g_pre

        corr1 = 1.0 - beta1**step
        corr2 = 1.0 - beta2**step
        for j in range(d_sae):
            gb = g_be[j]
            m_be[j] = beta1 * m_be[j] + (1.0 - beta1) * gb
            v_be[j] = beta2 * v_be[j] + (1.0 - beta2) * gb * gb
            b_enc[j] -= lr * (m_be[j] / corr1) / (math.sqrt(v_be[j] / corr2) + eps)

            for r in range(m_dim):
                ge = g_e[j][r]
                m_e[j][r] = beta1 * m_e[j][r] + (1.0 - beta1) * ge
                v_e[j][r] = beta2 * v_e[j][r] + (1.0 - beta2) * ge * ge
                w_enc[j][r] -= lr * (m_e[j][r] / corr1) / (math.sqrt(v_e[j][r] / corr2) + eps)

                gd = g_d[r][j]
                m_d[r][j] = beta1 * m_d[r][j] + (1.0 - beta1) * gd
                v_d[r][j] = beta2 * v_d[r][j] + (1.0 - beta2) * gd * gd
                w_dec[r][j] -= lr * (m_d[r][j] / corr1) / (math.sqrt(v_d[r][j] / corr2) + eps)

        for r in range(m_dim):
            gb = g_bd[r]
            m_bd[r] = beta1 * m_bd[r] + (1.0 - beta1) * gb
            v_bd[r] = beta2 * v_bd[r] + (1.0 - beta2) * gb * gb
            b_dec[r] -= lr * (m_bd[r] / corr1) / (math.sqrt(v_bd[r] / corr2) + eps)

        for j in range(d_sae):
            col_norm = vec_norm(_column(w_dec, j)) or 1.0
            for r in range(m_dim):
                w_dec[r][j] /= col_norm

    # Evaluate true-feature recovery vs. raw polysemantic bottleneck basis neurons.
    true_cols = [_column(weights, i) for i in range(n_dim)]
    dec_cols = [_column(w_dec, j) for j in range(d_sae)]
    raw_basis = [[1.0 if r == k else 0.0 for r in range(m_dim)] for k in range(m_dim)]

    per_feat_sae = [max(cosine_similarity(w, d) for d in dec_cols) for w in true_cols]
    per_feat_raw_signed = [max(cosine_similarity(w, e) for e in raw_basis) for w in true_cols]
    per_feat_raw_abs = [max(abs(cosine_similarity(w, e)) for e in raw_basis) for w in true_cols]

    eval_rng = random.Random(seed + 1001)
    n_eval = 400
    eval_h: list[list[float]] = []
    sum_l0 = 0.0
    sum_mse = 0.0
    latent_fires = [0] * d_sae

    for _ in range(n_eval):
        x = _sample_sparse_features(eval_rng, n_dim, active_prob)
        h = matvec(weights, x)
        eval_h.append(h)
        hc = [h[r] - b_dec[r] for r in range(m_dim)]
        pre = [dot(w_enc[j], hc) + b_enc[j] for j in range(d_sae)]
        f = [max(0.0, val) for val in pre]
        if mode == "topk":
            active_pairs = sorted(
                ((f[j], j) for j in range(d_sae) if f[j] > 0.0),
                reverse=True,
            )
            keep = {idx for _, idx in active_pairs[:top_k]}
            f = [f[j] if j in keep else 0.0 for j in range(d_sae)]

        for j, fj in enumerate(f):
            if fj > 1e-4:
                sum_l0 += 1.0
                latent_fires[j] += 1

        hhat = [b_dec[r] + dot(w_dec[r], f) for r in range(m_dim)]
        sum_mse += sum((hhat[r] - h[r]) ** 2 for r in range(m_dim))

    mean_h = [sum(h[r] for h in eval_h) / n_eval for r in range(m_dim)]
    total_var = sum(sum((h[r] - mean_h[r]) ** 2 for r in range(m_dim)) for h in eval_h) / n_eval
    recon_mse = sum_mse / n_eval
    fvu = recon_mse / total_var if total_var > 1e-12 else 0.0

    return SparseDictionaryResult(
        mode=mode,
        d_sae=d_sae,
        l1_coef=l1_coef if mode == "l1" else 0.0,
        top_k=top_k if mode == "topk" else None,
        mean_max_cosine_sae=sum(per_feat_sae) / n_dim,
        min_max_cosine_sae=min(per_feat_sae),
        per_feature_cosine_sae=per_feat_sae,
        mean_max_cosine_raw_signed=sum(per_feat_raw_signed) / n_dim,
        mean_max_cosine_raw_abs=sum(per_feat_raw_abs) / n_dim,
        recovered_features_sae=sum(1 for c in per_feat_sae if c >= 0.90),
        recovered_features_raw_signed=sum(1 for c in per_feat_raw_signed if c >= 0.90),
        mean_l0=sum_l0 / n_eval,
        dead_latents=sum(1 for cnt in latent_fires if cnt == 0),
        recon_mse=recon_mse,
        fvu=fvu,
        decoder_cols=dec_cols,
    )


# ---------------------------------------------------------------------------
# Module 3: Activation Patching & Path Patching in a 2-Layer Residual Circuit
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class AttentionHead:
    """Single-head attention module operating on residual stream sequences."""

    w_q: list[list[float]]  # d_head x d_model
    w_k: list[list[float]]  # d_head x d_model
    w_v: list[list[float]]  # d_head x d_model
    w_o: list[list[float]]  # d_model x d_head

    def forward(self, resid: list[list[float]]) -> list[list[float]]:
        """Run causal attention and return residual delta (seq_len x d_model)."""
        seq_len = len(resid)
        d_head = len(self.w_q)
        scale = math.sqrt(max(1, d_head))
        qs = [matvec(self.w_q, r) for r in resid]
        ks = [matvec(self.w_k, r) for r in resid]
        vs = [matvec(self.w_v, r) for r in resid]

        outputs: list[list[float]] = []
        for t in range(seq_len):
            scores = [dot(qs[t], ks[s]) / scale for s in range(t + 1)]
            probs = softmax(scores)
            mixed = [0.0] * d_head
            for s, prob in enumerate(probs):
                vs_s = vs[s]
                for d in range(d_head):
                    mixed[d] += prob * vs_s[d]
            outputs.append(matvec(self.w_o, mixed))
        return outputs


@dataclass(frozen=True)
class MLPBlock:
    """Two-layer ReLU MLP operating token-wise on residual vectors."""

    w_in: list[list[float]]
    b_in: list[float]
    w_out: list[list[float]]
    b_out: list[float]

    def forward(self, resid: list[list[float]]) -> list[list[float]]:
        """Apply token-wise ReLU MLP and return residual delta (seq_len x d_model)."""
        outputs: list[list[float]] = []
        for r in resid:
            pre = matvec(self.w_in, r)
            hidden = [max(0.0, pre[i] + self.b_in[i]) for i in range(len(self.b_in))]
            out = matvec(self.w_out, hidden)
            outputs.append([out[d] + self.b_out[d] for d in range(len(self.b_out))])
        return outputs


def _empty_head(d_head: int = 2) -> AttentionHead:
    return AttentionHead(
        w_q=_zeros(d_head, D_MODEL),
        w_k=_zeros(d_head, D_MODEL),
        w_v=_zeros(d_head, D_MODEL),
        w_o=_zeros(D_MODEL, d_head),
    )


def _empty_mlp(d_hidden: int = 2) -> MLPBlock:
    return MLPBlock(
        w_in=_zeros(d_hidden, D_MODEL),
        b_in=[0.0] * d_hidden,
        w_out=_zeros(D_MODEL, d_hidden),
        b_out=[0.0] * D_MODEL,
    )


def _make_pos_copy_head(
    query_pos_dim: int,
    key_pos_dim: int,
    read_pos_axis: int,
    read_neg_axis: int,
    write_pos_axis: int,
    write_neg_axis: int | None = None,
    gain: float = 4.0,
) -> AttentionHead:
    """Construct a deterministic attention head copying a signed difference between axes."""
    head = _empty_head(d_head=2)
    head.w_q[0][query_pos_dim] = 10.0
    head.w_k[0][key_pos_dim] = 10.0
    head.w_v[0][read_pos_axis] = 1.0
    head.w_v[1][read_neg_axis] = 1.0
    head.w_o[write_pos_axis][0] = gain
    if write_neg_axis is not None:
        head.w_o[write_neg_axis][1] = gain
    else:
        head.w_o[write_pos_axis][1] = -gain
    return head


def _make_fixed_bias_head(
    target_pos_dim: int,
    bias_bob: float,
    bias_carol: float,
) -> AttentionHead:
    """Construct a small orthogonal context head unaffected by clean/corrupt entity swaps."""
    head = _empty_head(d_head=2)
    head.w_q[0][DIM_POS_2] = 6.0
    head.w_k[0][target_pos_dim] = 6.0
    head.w_v[0][DIM_ALICE] = 1.0
    head.w_o[DIM_LOGIT_BOB][0] = bias_bob
    head.w_o[DIM_LOGIT_CAROL][0] = bias_carol
    return head


def _make_key_gate_mlp(gain: float = 4.0) -> MLPBlock:
    """Construct a ReLU MLP gating on KEY_A vs KEY_B at the query token."""
    mlp = _empty_mlp(d_hidden=2)
    mlp.w_in[0][DIM_KEY_A] = 1.0
    mlp.w_in[0][DIM_KEY_B] = -1.0
    mlp.w_in[1][DIM_KEY_B] = 1.0
    mlp.w_in[1][DIM_KEY_A] = -1.0
    mlp.w_out[DIM_LOGIT_BOB][0] = gain
    mlp.w_out[DIM_LOGIT_CAROL][1] = gain
    return mlp


def _make_constant_mlp(bias_bob: float, bias_carol: float) -> MLPBlock:
    """Construct an MLP that only responds to the invariant ALICE token."""
    mlp = _empty_mlp(d_hidden=2)
    mlp.w_in[0][DIM_ALICE] = 1.0
    mlp.w_out[DIM_LOGIT_BOB][0] = bias_bob
    mlp.w_out[DIM_LOGIT_CAROL][0] = bias_carol
    return mlp


@dataclass(frozen=True)
class CircuitTrace:
    """Cached residual stream tensors and component outputs from one forward pass."""

    embed: list[list[float]]
    head_0a: list[list[float]]
    head_0b: list[list[float]]
    mlp_0: list[list[float]]
    head_1a: list[list[float]]
    final_resid: list[list[float]]
    logit_diff: float


class ResidualStreamCircuit:
    """Tiny deterministic 2-layer residual-stream Transformer circuit."""

    def __init__(
        self,
        head_0a: AttentionHead,
        head_0b: AttentionHead,
        mlp_0: MLPBlock,
        head_1a: AttentionHead,
    ) -> None:
        self.components: dict[str, AttentionHead | MLPBlock] = {
            "head_0a": head_0a,
            "head_0b": head_0b,
            "mlp_0": mlp_0,
            "head_1a": head_1a,
        }

    @staticmethod
    def embed_tokens(tokens: tuple[str, str, str]) -> list[list[float]]:
        """Embed a 3-token prompt into orthogonal token + position residual axes."""
        pos_dims = (DIM_POS_0, DIM_POS_1, DIM_POS_2)
        tok_to_dim = {
            "BOB": DIM_BOB,
            "CAROL": DIM_CAROL,
            "ALICE": DIM_ALICE,
            "KEY_A": DIM_KEY_A,
            "KEY_B": DIM_KEY_B,
        }
        resid = _zeros(SEQ_LEN, D_MODEL)
        for t, tok in enumerate(tokens):
            resid[t][pos_dims[t]] = 1.0
            if tok in tok_to_dim:
                resid[t][tok_to_dim[tok]] = 1.0
        return resid

    @staticmethod
    def _add_streams(a: list[list[float]], b: list[list[float]]) -> list[list[float]]:
        return [[a[t][d] + b[t][d] for d in range(D_MODEL)] for t in range(SEQ_LEN)]

    def forward(
        self,
        tokens: tuple[str, str, str],
        patch_outputs: dict[str, list[list[float]]] | None = None,
        head_1a_input_override: list[list[float]] | None = None,
    ) -> CircuitTrace:
        """Run forward pass with optional component patching or Layer-1 input override."""
        patches = patch_outputs or {}
        r0 = self.embed_tokens(tokens)

        h0a_comp = self.components["head_0a"]
        h0b_comp = self.components["head_0b"]
        mlp_comp = self.components["mlp_0"]
        h1a_comp = self.components["head_1a"]
        assert isinstance(h0a_comp, AttentionHead)
        assert isinstance(h0b_comp, AttentionHead)
        assert isinstance(mlp_comp, MLPBlock)
        assert isinstance(h1a_comp, AttentionHead)

        out_0a = patches["head_0a"] if "head_0a" in patches else h0a_comp.forward(r0)
        out_0b = patches["head_0b"] if "head_0b" in patches else h0b_comp.forward(r0)
        r_mid = self._add_streams(self._add_streams(r0, out_0a), out_0b)

        out_mlp0 = patches["mlp_0"] if "mlp_0" in patches else mlp_comp.forward(r_mid)
        r_1 = self._add_streams(r_mid, out_mlp0)

        h1a_in = head_1a_input_override if head_1a_input_override is not None else r_1
        out_1a = patches["head_1a"] if "head_1a" in patches else h1a_comp.forward(h1a_in)
        r_final = self._add_streams(r_1, out_1a)

        logit_diff = r_final[SEQ_LEN - 1][DIM_LOGIT_BOB] - r_final[SEQ_LEN - 1][DIM_LOGIT_CAROL]
        return CircuitTrace(
            embed=r0,
            head_0a=out_0a,
            head_0b=out_0b,
            mlp_0=out_mlp0,
            head_1a=out_1a,
            final_resid=r_final,
            logit_diff=logit_diff,
        )


@dataclass(frozen=True)
class PatchingResult:
    """Normalized logit-difference restoration across the 4 residual-stream components."""

    injected_bottleneck: str
    clean_tokens: tuple[str, str, str]
    corrupt_tokens: tuple[str, str, str]
    clean_logit_diff: float
    corrupt_logit_diff: float
    restorations: dict[str, float]
    localized_component: str


@dataclass(frozen=True)
class PathPatchingResult:
    """Comparison of single-node activation patching vs. edge-level path patching."""

    clean_logit_diff: float
    corrupt_logit_diff: float
    node_restorations: dict[str, float]
    path_head0a_to_head1a: float
    path_head0a_direct_unembed: float


def build_causal_circuit(
    injected_bottleneck: str = "head_1a",
) -> tuple[ResidualStreamCircuit, tuple[str, str, str], tuple[str, str, str]]:
    """Build a 2-layer circuit where a specified component is the true causal bottleneck."""
    if injected_bottleneck not in COMPONENTS:
        raise ValueError(f"injected_bottleneck must be one of {COMPONENTS}")

    # Default benign background components unaffected by clean vs. corrupt change.
    head_0a = _make_fixed_bias_head(DIM_POS_1, bias_bob=0.18, bias_carol=-0.04)
    head_0b = _make_fixed_bias_head(DIM_POS_1, bias_bob=-0.06, bias_carol=0.10)
    mlp_0 = _make_constant_mlp(bias_bob=0.12, bias_carol=-0.05)
    head_1a = _make_fixed_bias_head(DIM_POS_1, bias_bob=0.05, bias_carol=0.02)

    if injected_bottleneck == "head_1a":
        clean_tokens = ("BOB", "ALICE", "QUERY")
        corrupt_tokens = ("CAROL", "ALICE", "QUERY")
        head_1a = _make_pos_copy_head(
            query_pos_dim=DIM_POS_2,
            key_pos_dim=DIM_POS_0,
            read_pos_axis=DIM_BOB,
            read_neg_axis=DIM_CAROL,
            write_pos_axis=DIM_LOGIT_BOB,
            write_neg_axis=DIM_LOGIT_CAROL,
            gain=4.0,
        )
    elif injected_bottleneck == "head_0a":
        clean_tokens = ("BOB", "ALICE", "QUERY")
        corrupt_tokens = ("CAROL", "ALICE", "QUERY")
        head_0a = _make_pos_copy_head(
            query_pos_dim=DIM_POS_2,
            key_pos_dim=DIM_POS_0,
            read_pos_axis=DIM_BOB,
            read_neg_axis=DIM_CAROL,
            write_pos_axis=DIM_LOGIT_BOB,
            write_neg_axis=DIM_LOGIT_CAROL,
            gain=4.0,
        )
    elif injected_bottleneck == "head_0b":
        clean_tokens = ("BOB", "ALICE", "QUERY")
        corrupt_tokens = ("CAROL", "ALICE", "QUERY")
        head_0b = _make_pos_copy_head(
            query_pos_dim=DIM_POS_2,
            key_pos_dim=DIM_POS_0,
            read_pos_axis=DIM_BOB,
            read_neg_axis=DIM_CAROL,
            write_pos_axis=DIM_LOGIT_BOB,
            write_neg_axis=DIM_LOGIT_CAROL,
            gain=4.0,
        )
    else:  # mlp_0
        clean_tokens = ("ALICE", "ALICE", "KEY_A")
        corrupt_tokens = ("ALICE", "ALICE", "KEY_B")
        mlp_0 = _make_key_gate_mlp(gain=4.0)

    circuit = ResidualStreamCircuit(head_0a=head_0a, head_0b=head_0b, mlp_0=mlp_0, head_1a=head_1a)
    return circuit, clean_tokens, corrupt_tokens


def run_activation_patching_demo(injected_bottleneck: str = "head_1a") -> PatchingResult:
    """Run clean-to-corrupted activation patching across all 4 circuit components."""
    circuit, clean_tokens, corrupt_tokens = build_causal_circuit(injected_bottleneck)
    clean_trace = circuit.forward(clean_tokens)
    corrupt_trace = circuit.forward(corrupt_tokens)

    gap = clean_trace.logit_diff - corrupt_trace.logit_diff
    clean_map = {
        "head_0a": clean_trace.head_0a,
        "head_0b": clean_trace.head_0b,
        "mlp_0": clean_trace.mlp_0,
        "head_1a": clean_trace.head_1a,
    }

    restorations: dict[str, float] = {}
    for comp in COMPONENTS:
        patched = circuit.forward(corrupt_tokens, patch_outputs={comp: clean_map[comp]})
        restorations[comp] = (patched.logit_diff - corrupt_trace.logit_diff) / gap

    localized = max(COMPONENTS, key=lambda c: restorations[c])
    return PatchingResult(
        injected_bottleneck=injected_bottleneck,
        clean_tokens=clean_tokens,
        corrupt_tokens=corrupt_tokens,
        clean_logit_diff=clean_trace.logit_diff,
        corrupt_logit_diff=corrupt_trace.logit_diff,
        restorations=restorations,
        localized_component=localized,
    )


def run_two_hop_path_patching_demo() -> PathPatchingResult:
    """Demonstrate 2-hop induction composition (head_0a -> head_1a) and path patching."""
    # head_0a copies pos 0 entity (BOB vs CAROL) into pos 1's DIM_PREV_ENTITY channel.
    head_0a = _make_pos_copy_head(
        query_pos_dim=DIM_POS_1,
        key_pos_dim=DIM_POS_0,
        read_pos_axis=DIM_BOB,
        read_neg_axis=DIM_CAROL,
        write_pos_axis=DIM_PREV_ENTITY,
        write_neg_axis=None,
        gain=1.0,
    )
    head_0b = _make_fixed_bias_head(DIM_POS_1, bias_bob=-0.04, bias_carol=0.04)
    mlp_0 = _make_constant_mlp(bias_bob=0.06, bias_carol=-0.02)

    # head_1a at pos 2 queries pos 1 and reads DIM_PREV_ENTITY into logit_BOB_axis.
    head_1a = _empty_head(d_head=2)
    head_1a.w_q[0][DIM_POS_2] = 10.0
    head_1a.w_k[0][DIM_POS_1] = 10.0
    head_1a.w_v[0][DIM_PREV_ENTITY] = 1.0
    head_1a.w_o[DIM_LOGIT_BOB][0] = 4.0

    circuit = ResidualStreamCircuit(head_0a=head_0a, head_0b=head_0b, mlp_0=mlp_0, head_1a=head_1a)
    clean_tokens = ("BOB", "KEY_A", "QUERY")
    corrupt_tokens = ("CAROL", "KEY_A", "QUERY")

    clean_trace = circuit.forward(clean_tokens)
    corrupt_trace = circuit.forward(corrupt_tokens)
    gap = clean_trace.logit_diff - corrupt_trace.logit_diff

    clean_map = {
        "head_0a": clean_trace.head_0a,
        "head_0b": clean_trace.head_0b,
        "mlp_0": clean_trace.mlp_0,
        "head_1a": clean_trace.head_1a,
    }
    node_restorations: dict[str, float] = {}
    for comp in COMPONENTS:
        patched = circuit.forward(corrupt_tokens, patch_outputs={comp: clean_map[comp]})
        node_restorations[comp] = (patched.logit_diff - corrupt_trace.logit_diff) / gap

    # Path patch 1: route clean head_0a ONLY into head_1a's input, keeping direct skip corrupt.
    r_1_for_head1a = [
        [
            corrupt_trace.embed[t][d]
            + clean_trace.head_0a[t][d]
            + corrupt_trace.head_0b[t][d]
            + corrupt_trace.mlp_0[t][d]
            for d in range(D_MODEL)
        ]
        for t in range(SEQ_LEN)
    ]
    via_1a = circuit.forward(corrupt_tokens, head_1a_input_override=r_1_for_head1a)
    path_0a_to_1a = (via_1a.logit_diff - corrupt_trace.logit_diff) / gap

    # Path patch 2: patch head_0a directly into residual stream, freezing head_1a's output corrupt.
    direct_skip = circuit.forward(
        corrupt_tokens,
        patch_outputs={"head_0a": clean_trace.head_0a, "head_1a": corrupt_trace.head_1a},
    )
    path_0a_direct = (direct_skip.logit_diff - corrupt_trace.logit_diff) / gap

    return PathPatchingResult(
        clean_logit_diff=clean_trace.logit_diff,
        corrupt_logit_diff=corrupt_trace.logit_diff,
        node_restorations=node_restorations,
        path_head0a_to_head1a=path_0a_to_1a,
        path_head0a_direct_unembed=path_0a_direct,
    )
