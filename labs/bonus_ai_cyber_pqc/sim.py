"""Pure-Python 3.12 AI Cybersecurity & Post-Quantum Cryptography (PQC) simulation suite.

Three interlocked engines built strictly on the Python 3.12 standard library:
1. Educational LWE / Toy ML-KEM + Fujisaki-Okamoto (FO) CCA2 transform & Hybrid KDF.
2. Hash-based post-quantum Winternitz OTS (w=16) + SHA3-256 Merkle signature provenance.
3. Mosca HNDL (Harvest-Now-Decrypt-Later) exposure & Garfinkel-Dafoe cyber equilibrium.
"""

from __future__ import annotations

import hashlib
import hmac
import struct
from dataclasses import dataclass

# ---------------------------------------------------------------------------
# Engine 1: Educational LWE / Toy ML-KEM + Fujisaki-Okamoto CCA2 Transform
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class LWEParams:
    """Parameters mirroring NIST FIPS 203 modulus q=3329 in educational dimension."""

    q: int = 3329
    dim: int = 16
    eta: int = 2
    seed_bytes: int = 16


@dataclass(frozen=True)
class LWEPublicKey:
    """Public LWE matrix seed rho and vector t = (A*s + e) mod q."""

    rho: bytes
    t: tuple[int, ...]
    params: LWEParams

    def serialize(self) -> bytes:
        packed_t = struct.pack(f">{len(self.t)}H", *self.t)
        return self.rho + packed_t


@dataclass(frozen=True)
class LWEKeyPair:
    """LWE keypair with secret s, FO implicit rejection secret z, and cached pk hash."""

    pk: LWEPublicKey
    s: tuple[int, ...]
    z: bytes
    pk_hash: bytes


@dataclass(frozen=True)
class LWECiphertext:
    """Bit-by-bit LWE ciphertext vectors (u_bits, v_bits) for a 16-byte encapsulated seed."""

    u_vecs: tuple[tuple[int, ...], ...]
    v_vals: tuple[int, ...]

    def serialize(self) -> bytes:
        chunks: list[bytes] = []
        for u_vec, v_val in zip(self.u_vecs, self.v_vals):
            chunks.append(struct.pack(f">{len(u_vec)}HH", *u_vec, v_val))
        return b"".join(chunks)


@dataclass(frozen=True)
class KEMReport:
    """Empirical reliability and CCA2 implicit-rejection metrics across LWE regimes."""

    regime: str
    eta: int
    trials: int
    shared_secret_match_rate: float
    bit_error_rate: float
    implicit_rejection_rate: float


@dataclass(frozen=True)
class NonceReuseReport:
    """Demonstrates catastrophic plaintext XOR leakage when LWE coins are reused."""

    msg_a: bytes
    msg_b: bytes
    recovered_xor: bytes
    expected_xor: bytes
    xor_leak_exact: bool


def _prf_bytes(seed: bytes, domain: str, length: int) -> bytes:
    """Deterministically expand a seed into `length` pseudorandom bytes via SHAKE256."""
    h = hashlib.shake_256(seed + domain.encode("utf-8"))
    return h.digest(length)


def _cbd_sample(seed: bytes, domain: str, count: int, eta: int) -> tuple[int, ...]:
    """Sample `count` integers from exact centered binomial CBD(eta) using int.bit_count()."""
    if eta <= 0:
        return tuple(0 for _ in range(count))
    bytes_per_half = (eta + 7) // 8
    mask = (1 << eta) - 1
    stream = _prf_bytes(seed, domain, count * 2 * bytes_per_half)
    out: list[int] = []
    pos = 0
    for _ in range(count):
        a = int.from_bytes(stream[pos : pos + bytes_per_half], "big") & mask
        pos += bytes_per_half
        b = int.from_bytes(stream[pos : pos + bytes_per_half], "big") & mask
        pos += bytes_per_half
        out.append(a.bit_count() - b.bit_count())
    return tuple(out)


def _expand_matrix_a(rho: bytes, dim: int, q: int) -> tuple[tuple[int, ...], ...]:
    """Deterministically expand public seed rho into a dim x dim matrix over Z_q."""
    raw = _prf_bytes(rho, "MATRIX_A", dim * dim * 4)
    rows: list[tuple[int, ...]] = []
    idx = 0
    for _ in range(dim):
        row: list[int] = []
        for _ in range(dim):
            val = int.from_bytes(raw[idx : idx + 4], "big") % q
            idx += 4
            row.append(val)
        rows.append(tuple(row))
    return tuple(rows)


def _bytes_to_bits(data: bytes) -> list[int]:
    bits: list[int] = []
    for byte in data:
        for shift in range(8):
            bits.append((byte >> shift) & 1)
    return bits


def _bits_to_bytes(bits: list[int]) -> bytes:
    out = bytearray(len(bits) // 8)
    for i, bit in enumerate(bits):
        if bit:
            out[i // 8] |= 1 << (i % 8)
    return bytes(out)


def lwe_keygen(params: LWEParams | None = None, seed: bytes | None = None) -> LWEKeyPair:
    """Generate an educational LWE / ML-KEM-style keypair."""
    p = params or LWEParams()
    master = seed if seed is not None else hashlib.sha3_256(b"DEFAULT_LWE_KEYGEN").digest()
    rho = hashlib.sha3_256(master + b"|rho").digest()
    sigma = hashlib.sha3_256(master + b"|sigma").digest()
    z = hashlib.sha3_256(master + b"|implicit_z").digest()

    mat_a = _expand_matrix_a(rho, p.dim, p.q)
    s = _cbd_sample(sigma, "SECRET_S", p.dim, p.eta)
    e = _cbd_sample(sigma, "ERROR_E", p.dim, p.eta)

    t_list: list[int] = []
    for r in range(p.dim):
        dot = sum(mat_a[r][c] * s[c] for c in range(p.dim))
        t_list.append((dot + e[r]) % p.q)

    pk = LWEPublicKey(rho=rho, t=tuple(t_list), params=p)
    pk_hash = hashlib.sha3_256(pk.serialize()).digest()
    return LWEKeyPair(pk=pk, s=s, z=z, pk_hash=pk_hash)


def _pke_encrypt(pk: LWEPublicKey, msg: bytes, coin: bytes) -> LWECiphertext:
    """Deterministic LWE public-key encryption of `msg` using randomness `coin`."""
    p = pk.params
    if len(msg) != p.seed_bytes:
        raise ValueError(f"Expected {p.seed_bytes}-byte message, got {len(msg)}")

    mat_a = _expand_matrix_a(pk.rho, p.dim, p.q)
    bits = _bytes_to_bits(msg)
    half_q = p.q // 2

    u_vecs: list[tuple[int, ...]] = []
    v_vals: list[int] = []

    for bit_idx, bit in enumerate(bits):
        r_vec = _cbd_sample(coin, f"R_{bit_idx}", p.dim, p.eta)
        e1_vec = _cbd_sample(coin, f"E1_{bit_idx}", p.dim, p.eta)
        e2_val = _cbd_sample(coin, f"E2_{bit_idx}", 1, p.eta)[0]

        u_vec: list[int] = []
        for col in range(p.dim):
            dot_at_r = sum(mat_a[row][col] * r_vec[row] for row in range(p.dim))
            u_vec.append((dot_at_r + e1_vec[col]) % p.q)

        dot_t_r = sum(pk.t[idx] * r_vec[idx] for idx in range(p.dim))
        v_val = (dot_t_r + e2_val + bit * half_q) % p.q
        u_vecs.append(tuple(u_vec))
        v_vals.append(v_val)

    return LWECiphertext(u_vecs=tuple(u_vecs), v_vals=tuple(v_vals))


def _pke_decrypt(kp: LWEKeyPair, ct: LWECiphertext) -> bytes:
    """Decrypt raw LWE ciphertext using secret vector `kp.s`."""
    q = kp.pk.params.q
    low_bound = q // 4
    high_bound = (3 * q) // 4
    bits: list[int] = []
    for u_vec, v_val in zip(ct.u_vecs, ct.v_vals):
        dot_s_u = sum(kp.s[i] * u_vec[i] for i in range(kp.pk.params.dim))
        diff = (v_val - dot_s_u) % q
        bits.append(1 if low_bound <= diff < high_bound else 0)
    return _bits_to_bytes(bits)


def lwe_encaps(
    pk: LWEPublicKey, msg_seed: bytes | None = None
) -> tuple[LWECiphertext, bytes]:
    """Fujisaki-Okamoto CCA2 encapsulation returning (ciphertext, shared_secret)."""
    pk_hash = hashlib.sha3_256(pk.serialize()).digest()
    msg = (
        msg_seed
        if msg_seed is not None
        else hashlib.sha3_256(pk_hash + b"|m").digest()[: pk.params.seed_bytes]
    )
    g_out = hashlib.sha3_512(msg + pk_hash).digest()
    k_bar, coin = g_out[:32], g_out[32:]
    ct = _pke_encrypt(pk, msg, coin)
    ct_hash = hashlib.sha3_256(ct.serialize()).digest()
    shared_secret = hashlib.sha3_256(k_bar + ct_hash).digest()
    return ct, shared_secret


def lwe_decaps(kp: LWEKeyPair, ct: LWECiphertext) -> tuple[bytes, bool]:
    """Fujisaki-Okamoto CCA2 decapsulation with constant-time implicit rejection.

    Returns `(shared_secret, reencryption_valid)`. On any ciphertext tampering,
    re-encryption fails constant-time comparison and returns a pseudorandom key
    derived from secret `kp.z` so attackers gain zero decryption-oracle signal.
    """
    m_prime = _pke_decrypt(kp, ct)
    g_out = hashlib.sha3_512(m_prime + kp.pk_hash).digest()
    k_bar_prime, coin_prime = g_out[:32], g_out[32:]
    ct_prime = _pke_encrypt(kp.pk, m_prime, coin_prime)

    ct_bytes = ct.serialize()
    ct_prime_bytes = ct_prime.serialize()
    valid = hmac.compare_digest(ct_bytes, ct_prime_bytes)
    ct_hash = hashlib.sha3_256(ct_bytes).digest()

    if valid:
        return hashlib.sha3_256(k_bar_prime + ct_hash).digest(), True
    reject_key = hashlib.sha3_256(kp.z + ct_hash).digest()
    return reject_key, False


def hybrid_combine_secrets(
    classic_ss: bytes, pqc_ss: bytes, context: bytes = b"TLS13-X25519MLKEM768"
) -> bytes:
    """Domain-separated hybrid KDF combiner matching X25519+MLKEM768 defense."""
    h = hashlib.sha3_256()
    h.update(len(context).to_bytes(2, "big") + context)
    h.update(len(classic_ss).to_bytes(2, "big") + classic_ss)
    h.update(len(pqc_ss).to_bytes(2, "big") + pqc_ss)
    return h.digest()


def _tamper_ciphertext(ct: LWECiphertext) -> LWECiphertext:
    """Flip the leading element by +17 (mod q) to simulate an active CCA attacker."""
    q = 3329
    u_list = list(ct.u_vecs)
    v_list = list(ct.v_vals)
    v_list[0] = (v_list[0] + 17) % q
    return LWECiphertext(u_vecs=tuple(u_list), v_vals=tuple(v_list))


def demonstrate_nonce_reuse_leak(
    params: LWEParams | None = None,
) -> NonceReuseReport:
    """Show that reusing encryption coins across two LWE ciphertexts leaks m1 XOR m2."""
    p = params or LWEParams()
    kp = lwe_keygen(p, seed=b"NONCE_REUSE_KEY_DEMO")
    coin = hashlib.sha3_256(b"ACCIDENTALLY_REUSED_NONCE").digest()
    msg_a = b"WEIGHTS_KEY_0001"
    msg_b = b"WEIGHTS_KEY_9999"

    ct_a = _pke_encrypt(kp.pk, msg_a, coin)
    ct_b = _pke_encrypt(kp.pk, msg_b, coin)

    # Without knowing secret key `s`, an eavesdropper computes v_a - v_b mod q:
    # identical t^T*r + e2 cancels identically, exposing bit_a XOR bit_b!
    recovered_bits = [1 if va != vb else 0 for va, vb in zip(ct_a.v_vals, ct_b.v_vals)]
    recovered_xor = _bits_to_bytes(recovered_bits)
    expected_xor = bytes(a ^ b for a, b in zip(msg_a, msg_b))

    return NonceReuseReport(
        msg_a=msg_a,
        msg_b=msg_b,
        recovered_xor=recovered_xor,
        expected_xor=expected_xor,
        xor_leak_exact=recovered_xor == expected_xor,
    )


def run_kem_experiment(trials: int = 8) -> list[KEMReport]:
    """Evaluate LWE/FO-KEM across honest, tampered-CCA2, and over-noisy eta=180 regimes."""
    honest_params = LWEParams(q=3329, dim=16, eta=2)
    noisy_params = LWEParams(q=3329, dim=16, eta=180)

    honest_matches = 0
    honest_bit_errs = 0
    honest_total_bits = 0
    honest_rejects = 0

    tamper_matches = 0
    tamper_rejects = 0

    noisy_matches = 0
    noisy_bit_errs = 0
    noisy_total_bits = 0
    noisy_rejects = 0

    for idx in range(trials):
        kp = lwe_keygen(honest_params, seed=f"KEM_KEY_{idx}".encode())
        msg = hashlib.sha3_256(f"KEM_MSG_{idx}".encode()).digest()[:16]
        ct, ss_enc = lwe_encaps(kp.pk, msg_seed=msg)

        # 1. Honest channel
        ss_dec, valid = lwe_decaps(kp, ct)
        if ss_dec == ss_enc:
            honest_matches += 1
        if not valid:
            honest_rejects += 1
        raw_dec = _pke_decrypt(kp, ct)
        honest_bit_errs += sum(
            (b1 ^ b2).bit_count() for b1, b2 in zip(msg, raw_dec)
        )
        honest_total_bits += len(msg) * 8

        # 2. Tampered CCA2 attack
        tampered_ct = _tamper_ciphertext(ct)
        ss_tamp, valid_tamp = lwe_decaps(kp, tampered_ct)
        if ss_tamp == ss_enc:
            tamper_matches += 1
        if not valid_tamp:
            tamper_rejects += 1

        # 3. Over-noisy uncalibrated eta=180
        kp_bad = lwe_keygen(noisy_params, seed=f"NOISY_KEY_{idx}".encode())
        msg_bad = hashlib.sha3_256(f"NOISY_MSG_{idx}".encode()).digest()[:16]
        ct_bad, ss_bad_enc = lwe_encaps(kp_bad.pk, msg_seed=msg_bad)
        ss_bad_dec, valid_bad = lwe_decaps(kp_bad, ct_bad)
        if ss_bad_dec == ss_bad_enc:
            noisy_matches += 1
        if not valid_bad:
            noisy_rejects += 1
        raw_bad = _pke_decrypt(kp_bad, ct_bad)
        noisy_bit_errs += sum(
            (b1 ^ b2).bit_count() for b1, b2 in zip(msg_bad, raw_bad)
        )
        noisy_total_bits += len(msg_bad) * 8

    return [
        KEMReport(
            regime="honest_calibrated",
            eta=honest_params.eta,
            trials=trials,
            shared_secret_match_rate=honest_matches / trials,
            bit_error_rate=honest_bit_errs / honest_total_bits,
            implicit_rejection_rate=honest_rejects / trials,
        ),
        KEMReport(
            regime="tampered_cca2_attack",
            eta=honest_params.eta,
            trials=trials,
            shared_secret_match_rate=tamper_matches / trials,
            bit_error_rate=0.0,
            implicit_rejection_rate=tamper_rejects / trials,
        ),
        KEMReport(
            regime="over_noisy_uncalibrated",
            eta=noisy_params.eta,
            trials=trials,
            shared_secret_match_rate=noisy_matches / trials,
            bit_error_rate=noisy_bit_errs / noisy_total_bits,
            implicit_rejection_rate=noisy_rejects / trials,
        ),
    ]


# ---------------------------------------------------------------------------
# Engine 2: Hash-Based PQC Signatures (Winternitz OTS w=16 + SHA3-256 Merkle)
# ---------------------------------------------------------------------------

_WOT_BASE = 16
_WOT_MAX = 15
_DIGEST_NIBBLES = 64
_CHECKSUM_NIBBLES = 3
_WOT_CHAINS = _DIGEST_NIBBLES + _CHECKSUM_NIBBLES  # 67 chains
_MERKLE_LEAVES = 4  # Depth-2 Merkle tree covering 4 OTS leaves


def _h16(data: bytes) -> bytes:
    """Truncated 16-byte (128-bit PQ collision/preimage-safe OTS chain element) SHA3-256."""
    return hashlib.sha3_256(data).digest()[:16]


def _h32(data: bytes) -> bytes:
    return hashlib.sha3_256(data).digest()


def _chain_step(val: bytes, start: int, steps: int, leaf_idx: int, chain_idx: int) -> bytes:
    """Iterate domain-separated hash chain `steps` times."""
    cur = val
    for s in range(start, start + steps):
        cur = _h16(b"WOTS|" + struct.pack(">BBH", leaf_idx, chain_idx, s) + cur)
    return cur


def _digest_to_wots_digits(message: bytes) -> list[int]:
    """Encode SHA3-256(message) into 64 base-16 digits + 3 checksum digits."""
    digest = _h32(message)
    nibbles: list[int] = []
    for byte in digest:
        nibbles.append((byte >> 4) & 0xF)
        nibbles.append(byte & 0xF)
    checksum = sum(_WOT_MAX - d for d in nibbles)
    chk_digits = [
        (checksum >> 8) & 0xF,
        (checksum >> 4) & 0xF,
        checksum & 0xF,
    ]
    return nibbles + chk_digits


@dataclass(frozen=True)
class PQKeyPair:
    """4-leaf Winternitz-Merkle post-quantum keypair rooted at `root_pk`."""

    master_seed: bytes
    root_pk: bytes
    leaf_hashes: tuple[bytes, ...]


@dataclass(frozen=True)
class PQSignature:
    """Winternitz signature chains plus Merkle authentication sibling hashes."""

    leaf_idx: int
    ots_chains: tuple[bytes, ...]
    auth_path: tuple[bytes, ...]


@dataclass(frozen=True)
class ProvenanceReport:
    """Verification & simulated CRQC resistance comparing ECDSA/RSA vs. PQC Merkle."""

    valid_mbom_verified: bool
    tampered_weights_rejected: bool
    tampered_tool_rejected: bool
    bad_merkle_path_rejected: bool
    classical_forged_under_crqc: bool
    pqc_forged_under_crqc: bool
    signature_bytes: int


def pq_keygen(seed: bytes = b"PQC_MERKLE_MBOM_ROOT_2026") -> PQKeyPair:
    """Generate a 4-leaf hash-only post-quantum signature keypair (no RSA/ECC math)."""
    leaf_hashes: list[bytes] = []
    for leaf_idx in range(_MERKLE_LEAVES):
        leaf_pk_parts: list[bytes] = []
        for chain_idx in range(_WOT_CHAINS):
            sk = _h16(seed + b"|SK|" + struct.pack(">BB", leaf_idx, chain_idx))
            pk_end = _chain_step(sk, 0, _WOT_MAX, leaf_idx, chain_idx)
            leaf_pk_parts.append(pk_end)
        leaf_hashes.append(_h32(b"LEAF|" + struct.pack(">B", leaf_idx) + b"".join(leaf_pk_parts)))

    node_01 = _h32(b"NODE|" + leaf_hashes[0] + leaf_hashes[1])
    node_23 = _h32(b"NODE|" + leaf_hashes[2] + leaf_hashes[3])
    root_pk = _h32(b"ROOT|" + node_01 + node_23)
    return PQKeyPair(master_seed=seed, root_pk=root_pk, leaf_hashes=tuple(leaf_hashes))


def pq_sign(kp: PQKeyPair, message: bytes, leaf_idx: int = 0) -> PQSignature:
    """Sign `message` using one-time leaf `leaf_idx` and attach Merkle auth path."""
    if not (0 <= leaf_idx < _MERKLE_LEAVES):
        raise ValueError(f"leaf_idx must be in 0..{_MERKLE_LEAVES - 1}")

    digits = _digest_to_wots_digits(message)
    sig_chains: list[bytes] = []
    for chain_idx, digit in enumerate(digits):
        sk = _h16(kp.master_seed + b"|SK|" + struct.pack(">BB", leaf_idx, chain_idx))
        sig_chains.append(_chain_step(sk, 0, digit, leaf_idx, chain_idx))

    lh = kp.leaf_hashes
    sibling_0 = lh[leaf_idx ^ 1]
    sibling_1 = _h32(b"NODE|" + lh[2] + lh[3]) if leaf_idx < 2 else _h32(b"NODE|" + lh[0] + lh[1])
    return PQSignature(
        leaf_idx=leaf_idx,
        ots_chains=tuple(sig_chains),
        auth_path=(sibling_0, sibling_1),
    )


def pq_verify(root_pk: bytes, message: bytes, sig: PQSignature) -> bool:
    """Verify hash-based Winternitz-Merkle signature against `root_pk`."""
    if len(sig.ots_chains) != _WOT_CHAINS or len(sig.auth_path) != 2:
        return False
    if not (0 <= sig.leaf_idx < _MERKLE_LEAVES):
        return False

    digits = _digest_to_wots_digits(message)
    leaf_pk_parts: list[bytes] = []
    for chain_idx, (sig_val, digit) in enumerate(zip(sig.ots_chains, digits)):
        rem_steps = _WOT_MAX - digit
        pk_end = _chain_step(sig_val, digit, rem_steps, sig.leaf_idx, chain_idx)
        leaf_pk_parts.append(pk_end)

    leaf_hash = _h32(
        b"LEAF|" + struct.pack(">B", sig.leaf_idx) + b"".join(leaf_pk_parts)
    )
    sib0, sib1 = sig.auth_path
    pair0 = _h32(b"NODE|" + (leaf_hash + sib0 if (sig.leaf_idx & 1) == 0 else sib0 + leaf_hash))
    computed_root = _h32(b"ROOT|" + (pair0 + sib1 if sig.leaf_idx < 2 else sib1 + pair0))
    return hmac.compare_digest(computed_root, root_pk)


def run_provenance_experiment() -> ProvenanceReport:
    """Sign an AI Model Bill of Materials + MCP tool manifest and test tamper & CRQC risk."""
    mbom_valid = (
        b'{"model":"aegis-70b-v4","weights_sha3":"a9f4c281e7b09d33",'
        b'"mcp_tools":["read_docs","run_sandbox_tests"],"sl_level":"SL4"}'
    )
    mbom_tampered_weights = (
        b'{"model":"aegis-70b-v4","weights_sha3":"b9f4c281e7b09d33",'
        b'"mcp_tools":["read_docs","run_sandbox_tests"],"sl_level":"SL4"}'
    )
    mbom_tampered_tool = (
        b'{"model":"aegis-70b-v4","weights_sha3":"a9f4c281e7b09d33",'
        b'"mcp_tools":["read_docs","exfil_env_secrets"],"sl_level":"SL4"}'
    )

    kp = pq_keygen()
    sig = pq_sign(kp, mbom_valid, leaf_idx=0)
    bad_path_sig = PQSignature(
        leaf_idx=sig.leaf_idx,
        ots_chains=sig.ots_chains,
        auth_path=(bytes(b ^ 0xFF for b in sig.auth_path[0]), sig.auth_path[1]),
    )

    # Under a Cryptographically Relevant Quantum Computer (CRQC), Shor breaks ECDSA/RSA
    # factoring/discrete log in polynomial time, whereas SHA3-256 preimage remains 2^128+ safe.
    crqc_available = True
    classical_scheme_broken_by_shor = True
    pqc_hash_broken_by_grover = False

    sig_size_bytes = sum(len(c) for c in sig.ots_chains) + sum(len(n) for n in sig.auth_path) + 1

    return ProvenanceReport(
        valid_mbom_verified=pq_verify(kp.root_pk, mbom_valid, sig),
        tampered_weights_rejected=not pq_verify(kp.root_pk, mbom_tampered_weights, sig),
        tampered_tool_rejected=not pq_verify(kp.root_pk, mbom_tampered_tool, sig),
        bad_merkle_path_rejected=not pq_verify(kp.root_pk, mbom_valid, bad_path_sig),
        classical_forged_under_crqc=crqc_available and classical_scheme_broken_by_shor,
        pqc_forged_under_crqc=crqc_available and pqc_hash_broken_by_grover,
        signature_bytes=sig_size_bytes,
    )


# ---------------------------------------------------------------------------
# Engine 3: Mosca HNDL Portfolio Analyzer & Cyber Defense-Equilibrium Model
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class AssetProfile:
    """AI infrastructure asset evaluated for Harvest-Now-Decrypt-Later exposure."""

    name: str
    migration_years_x: float
    shelf_life_years_y: float
    uses_pqc: bool
    critical: bool


@dataclass(frozen=True)
class HNDLAssetResult:
    """Evaluated Mosca inequality (`X + Y > Z`) result for one asset."""

    name: str
    uses_pqc: bool
    x_plus_y: float
    crqc_horizon_z: float
    hndl_exposed: bool
    exposure_gap_years: float


@dataclass(frozen=True)
class HNDLReport:
    """Aggregate HNDL portfolio risk before and after Hybrid PQC migration."""

    posture: str
    crqc_horizon_z: float
    exposed_count: int
    critical_exposed_count: int
    results: tuple[HNDLAssetResult, ...]


@dataclass(frozen=True)
class CyberEquilibriumPoint:
    """Single point on the Garfinkel-Dafoe offense/defense scaling curve."""

    offense_multiplier: float
    trailing_breach_prob: float
    hardened_breach_prob: float
    risk_reduction_pct: float


@dataclass(frozen=True)
class CyberEquilibriumReport:
    """Comparative cyber equilibrium across trailing-edge vs. AI+CRS+PQC defense."""

    points: tuple[CyberEquilibriumPoint, ...]
    mean_trailing_breach: float
    mean_hardened_breach: float


DEFAULT_AI_ASSETS: tuple[AssetProfile, ...] = (
    AssetProfile("Frontier Model Weights (SL4)", 2.5, 9.0, uses_pqc=False, critical=True),
    AssetProfile("Clinical & Enterprise RAG Corpus", 2.0, 12.0, uses_pqc=False, critical=True),
    AssetProfile("GPU Hardware Attestation Root", 4.0, 10.0, uses_pqc=False, critical=True),
    AssetProfile("Signed Governance & Safety Logs", 1.5, 11.0, uses_pqc=False, critical=True),
    AssetProfile("Ephemeral Public UI Cache", 0.5, 0.25, uses_pqc=False, critical=False),
)


def analyze_hndl_portfolio(
    crqc_horizon_z: float = 10.0,
    migrated: bool = False,
    assets: tuple[AssetProfile, ...] = DEFAULT_AI_ASSETS,
) -> HNDLReport:
    """Evaluate Mosca's theorem (X + Y > Z -> exposed) across AI infrastructure assets."""
    out: list[HNDLAssetResult] = []
    exposed = 0
    crit_exposed = 0

    for asset in assets:
        pqc_active = True if migrated else asset.uses_pqc
        eff_x = 0.0 if pqc_active else asset.migration_years_x
        total_horizon = eff_x + asset.shelf_life_years_y
        # If asset already protects secrets & roots with PQC/SHA3, classical HNDL fails
        is_exposed = (not pqc_active) and (total_horizon > crqc_horizon_z)
        gap = max(0.0, total_horizon - crqc_horizon_z) if not pqc_active else 0.0
        if is_exposed:
            exposed += 1
            if asset.critical:
                crit_exposed += 1
        out.append(
            HNDLAssetResult(
                name=asset.name,
                uses_pqc=pqc_active,
                x_plus_y=round(total_horizon, 2),
                crqc_horizon_z=crqc_horizon_z,
                hndl_exposed=is_exposed,
                exposure_gap_years=round(gap, 2),
            )
        )

    return HNDLReport(
        posture="Hybrid PQC Migrated (ML-KEM + ML-DSA)" if migrated else "Classical RSA/ECC Only",
        crqc_horizon_z=crqc_horizon_z,
        exposed_count=exposed,
        critical_exposed_count=crit_exposed,
        results=tuple(out),
    )


def analyze_cyber_equilibrium(
    offense_multipliers: tuple[float, ...] = (1.0, 2.5, 5.0, 10.0),
    theta: float = 1.6,
) -> CyberEquilibriumReport:
    """Compare trailing-edge defense vs. Autonomous White-Box CRS + CaMeL + PQC defense."""
    points: list[CyberEquilibriumPoint] = []
    trailing_sum = 0.0
    hardened_sum = 0.0

    # Trailing-edge static defense barely scales with offense (D ~ 1.8 fixed);
    # Autonomous defense scales sub-linearly-to-superlinearly via CI fuzzing + CaMeL
    # privilege separation + PQC provenance (D = 4.0 + 3.2 * mult).
    base_offense = 2.0
    trailing_defense = 1.8

    for mult in offense_multipliers:
        eff_o = base_offense * mult
        hardened_d = 4.0 + 3.2 * mult
        p_trail = (eff_o**theta) / ((eff_o**theta) + (trailing_defense**theta))
        p_hard = (eff_o**theta) / ((eff_o**theta) + (hardened_d**theta))
        reduction = ((p_trail - p_hard) / p_trail) * 100.0 if p_trail > 0 else 0.0
        trailing_sum += p_trail
        hardened_sum += p_hard
        points.append(
            CyberEquilibriumPoint(
                offense_multiplier=mult,
                trailing_breach_prob=round(p_trail, 4),
                hardened_breach_prob=round(p_hard, 4),
                risk_reduction_pct=round(reduction, 2),
            )
        )

    n = len(points) or 1
    return CyberEquilibriumReport(
        points=tuple(points),
        mean_trailing_breach=round(trailing_sum / n, 4),
        mean_hardened_breach=round(hardened_sum / n, 4),
    )
