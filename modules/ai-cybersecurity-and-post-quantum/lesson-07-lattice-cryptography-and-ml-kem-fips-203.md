# Module 7: Lattice Cryptography & ML-KEM (NIST FIPS 203) — Module-LWE, NTT, Fujisaki–Okamoto & Failure Modes

> **Special Module:** AI Cybersecurity & Post-Quantum Cryptography | **Lesson 7 of 10** | **Estimated Time:** 60–90 min | **Tracks:** AI Cyber & PQC, Security / Control | **Prerequisites:** [Module 6](./lesson-06-quantum-threat-models-shor-grover-hndl.md), [Module 5](./lesson-05-ai-cryptanalysis-and-side-channel-attacks.md)

## The Sharp Thesis

If `ML-KEM` (**FIPS 203**, standardized from `CRYSTALS-Kyber`) looks superficially mysterious because it runs over 256-degree polynomial lattices modulo $q = 3329$, its underlying security intuition can be grasped completely in five lines of linear algebra: **adding tiny centered binomial noise turns trivial Gaussian elimination into an intractable high-dimensional nearest-lattice problem.** Yet mathematical LWE hardness is *only half the battle*: raw LWE encryption fails trivially under chosen-ciphertext attacks and catastrophically under coin/nonce reuse or uncalibrated noise parameters. Production security inside FIPS 203 depends entirely on pairing **Module-LWE** arithmetic with the **Fujisaki–Okamoto (FO) implicit-rejection transform**—exactly as implemented transparently inside [`labs/bonus_ai_cyber_pqc/sim.py`](../../labs/bonus_ai_cyber_pqc/sim.py).

## Core Mechanics & Mental Model

### 1. From Trivial Linear Systems to Module-LWE & Number Theoretic Transforms

Consider ordinary noiseless linear equations over integers modulo prime $q = 3329$:

$$\mathbf{t} = \mathbf{A}\mathbf{s} \pmod q$$

Given public matrix $\mathbf{A} \in \mathbb{Z}_q^{k \times k}$ and vector $\mathbf{t}$, anyone running Gaussian elimination solves for secret $\mathbf{s}$ in polynomial microseconds. Now inject a **small centered binomial error vector** $\mathbf{e}$ ($\text{CBD}_\eta$, coefficients in $\{-\eta, \dots, +\eta\}$ with $\eta \in \{2, 3\}$):

$$\mathbf{t} = \mathbf{A}\mathbf{s} + \mathbf{e} \pmod q$$

That single small error vector breaks Gaussian elimination (modulo arithmetic amplifies error across elimination steps until $\mathbf{e}$ explodes everywhere across $\mathbb{Z}_q$) and aligns the system with **Learning With Errors (LWE)**—reducible in worst-case theory to hard lattice problems (`GapSVP` / `SIVP`) with no known polynomial quantum speedup!

To keep keys tiny ($< 1.6\text{ KB}$) and run at gigabit TLS handshake speeds instead of slow $n \times n$ matrix multiplies:
- **ML-KEM uses Module-LWE** over the fixed negacyclic polynomial ring $R_q = \mathbb{Z}_{3329}[X] / (X^{256} + 1)$, grouping $k \in \{2, 3, 4\}$ polynomials per vector instead of unconstrained random scalars.
- Because $3329 - 1 = 3328 = 2^8 \times 13$, $R_q$ supports fast **Number Theoretic Transform (NTT)** multiplication converting $O(256^2)$ polynomial products into clean $O(256 \log 256)$ coefficient butterflies!

### 2. Why Bit Decoding Requires Tight Error Margin Calibration

To encapsulate a shared seed message $m \in \{0,1\}^{256}$, the sender expands public seed $\rho \to \mathbf{A}$, samples tiny vectors $\mathbf{r}, \mathbf{e}_1, e_2$, and outputs compressed $(u, v)$:

$$\mathbf{u} = \mathbf{A}^T \mathbf{r} + \mathbf{e}_1 \pmod q, \qquad v = \mathbf{t}^T \mathbf{r} + e_2 + \left\lfloor \frac{q}{2} \right\rfloor \cdot m \pmod q$$

Look at what the receiver computes when subtracting $\mathbf{s}^T \mathbf{u}$ from $v$:

$$v - \mathbf{s}^T \mathbf{u} = (\mathbf{e}^T \mathbf{r} - \mathbf{s}^T \mathbf{e}_1 + e_2) + \left\lfloor \frac{q}{2} \right\rfloor \cdot m \pmod q$$

Notice the exact algebraic cancellation! The large pseudorandom term $\mathbf{s}^T \mathbf{A}^T \mathbf{r}$ disappears identically, leaving pure inner-product noise $\Delta = \mathbf{e}^T \mathbf{r} - \mathbf{s}^T \mathbf{e}_1 + e_2$ added to either $0$ (message bit $0$) or $\lfloor q/2 \rfloor \approx 1664$ (message bit $1$).
- **Calibrated Regime ($\eta = 2$):** Total noise magnitude $|\Delta| \ll \lfloor q/4 \rfloor \approx 832$ with overwhelming probability (`1 - 2^{-139+}` in FIPS 203 ML-KEM-768; **exact $0.00\%$ bit error** in our `dim=16` Engine 1 simulation!).
- **Uncalibrated Over-Noise Regime ($\eta = 180$):** Once $|\Delta|$ exceeds $\lfloor q/4 \rfloor$, decoded bits flip around the decision boundary ($9.96\%$ bit error rate in our lab $\implies 0.0\%$ full-seed key recovery!).

### 3. Why Raw LWE Fails Without the Fujisaki–Okamoto (FO) CCA2 Transform

Observe a subtle trap: raw LWE encryption (`IND-CPA`) is **malleable** and vulnerable to key-recovery queries (`chosen-ciphertext attacks`) if an attacker alters ciphertext coefficient $(u, v)$ slightly by adding tiny offset $\delta$ and watches whether decapsulation succeeds or produces decryption failure noise! After a few hundred error queries, the attacker maps out secret key $\mathbf{s}$ bit by bit!

**FIPS 203 locks down that oracle completely via the Fujisaki–Okamoto (FO) Transform with Implicit Rejection:**
1. During **Encapsulation (`Encaps`)**, the sender picks random $m$, hashes $(m \,\|\, H(\text{pk}))$ via `G` (`SHA3-512`) to deterministically derive $(\bar{K}, \text{coins})$, runs deterministic PKE encryption $c = \text{Enc}(\text{pk}, m; \text{coins})$, and computes shared secret $K = \text{KDF}(\bar{K}, H(c))$ (or directly $\bar{K}$ per final FIPS 203 SHA3 derivation).
2. During **Decapsulation (`Decaps`)**, the receiver recovers candidate $m'$, re-derives $(\bar{K}', \text{coins}') = G(m' \,\|\, H(\text{pk}))$, and **re-encrypts $c' = \text{Enc}(\text{pk}, m'; \text{coins}')$ from scratch**!
3. Using strict **constant-time byte comparison** (`hmac.compare_digest(c, c')`):
   - If $c = c'$: return genuine shared key derived from $\bar{K}'$.
   - If $c \ne c'$ (**tampered ciphertext!**): silently return a pseudorandom garbage key derived from secret seed $z$ (`J(z || c)`)—**implicit rejection**! The attacker receives zero failure indication and learns zero bits about $m'$ or $\mathbf{s}$.

### 4. Exact NIST FIPS 203 Parameter Sets, Backup `HQC`, and Fatal Implementation Bugs

Know the exact wire footprints before sizing TLS certificates or GPU enclave buffers:

| Algorithm / Level | Security Category | Public Key (`ek`) | Ciphertext (`ct`) | Shared Secret | Primary Role |
| --- | --- | --- | --- | --- | --- |
| **ML-KEM-512** | Category 1 ($\approx$ AES-128) | `800 B` | `768 B` | `32 B` | Constrained IoT / tight MTU devices |
| **ML-KEM-768** | Category 3 ($\approx$ AES-192) | `1,184 B` | `1,088 B` | `32 B` | **Universal default** (TLS 1.3 `X25519MLKEM768`, SSH, API gateways) |
| **ML-KEM-1024** | Category 5 ($\approx$ AES-256) | `1,568 B` | `1,568 B` | `32 B` | **NSA CNSA 2.0**, `SL5` weight custody & sovereign links |
| **HQC** (Standardizing) | Category 1 / 3 / 5 | Larger (`~2.2–7.2 KB`) | Larger (`~4.4–14.4 KB`) | `32 B` | **Code-based algorithmic diversity backup** if structured lattices ever falter |

And watch for **three fatal implementation pitfalls**:
1. **Coin / Randomness Reuse:** As proven mathematically inside [`demonstrate_nonce_reuse_leak` in `labs/bonus_ai_cyber_pqc/sim.py`](../../labs/bonus_ai_cyber_pqc/sim.py), accidentally encrypting two different secrets under identical randomness cancels $t^T r + e_2$ identically, leaking exact $m_1 \oplus m_2$ to a passive wiretapper without breaking ANY lattice problem!
2. **Non-Uniform Input Rejection Checks (`Encaps` Key Validation):** FIPS 203 explicitly requires validating incoming encapsulation keys (`coefficients < 3329` modulus check) to stop invalid encoding attacks.
3. **Timing-Oracle Short-Circuiting inside FO Comparison:** Returning errors early when `c != c'` destroys implicit rejection immediately under remote timing probes (Module 5).

## Frontier & Futuristic Horizon (2026–2035)

- **Code-Based `HQC` Diversity Insurance:** Because ML-KEM, ML-DSA, and FN-DSA all share Euclidean module-lattice roots, NIST selected **HQC** (Hamming Quasi-Cyclic code-based KEM) in 2025–2026 as an orthogonal mathematical backup standard so crypto-agile networks can switch key-exchange assumptions smoothly without architectural rewrites if lattice cryptanalysis advances unexpectedly.
- **Zero-Copy Hardware ML-KEM Offload on SmartNICs / GPUs:** Data-center DPUs and Confidential GPU NICs embed dedicated hardware NTT + SHAKE-128/256 pipelines, allowing full line-rate **ML-KEM-1024 + AES-256-GCM** envelope rotation between distributed training pods at negligible latency penalty.
- **Hybrid KEM Combiners Everywhere Near-Term:** Combining classical `X25519` (`32 B`) with `ML-KEM-768` (`1,184 B`) via a collision-resistant domain-separated KDF (`X25519MLKEM768`) guarantees confidentiality remains unbroken as long as *at least one* of ECDH or Module-LWE survives.

## Actionable Drill (45 Minutes)

**Goal:** Trace LWE algebraic cancellation by hand, stress-test Fujisaki–Okamoto implicit rejection in Python, and explain why nonce reuse collapses LWE immediately.

1. **Verify Error Margin Math (15 min):**
   - Inspect [`lwe_keygen`, `_pke_encrypt`, and `_pke_decrypt` in `labs/bonus_ai_cyber_pqc/sim.py`](../../labs/bonus_ai_cyber_pqc/sim.py). Compute the theoretical maximum error sum $|\Delta|_{\max} = |\mathbf{e}^T \mathbf{r} - \mathbf{s}^T \mathbf{e}_1 + e_2|$ when $\text{dim}=16$ and $\eta=2$, and verify why $|\Delta|_{\max} = 130 < 832 = \lfloor 3329/4 \rfloor$ guarantees zero honest bit-flips even in the worst possible draw.
2. **Inspect CCA2 Tamper & Nonce Reuse (15 min):**
   - Run `python3 -c "from labs.bonus_ai_cyber_pqc import run_kem_experiment, demonstrate_nonce_reuse_leak; print(run_kem_experiment()); print(demonstrate_nonce_reuse_leak())"`.
   - Trace step-by-step why a tampered ciphertext triggers `implicit_rejection_rate = 100.0%` yet returns deterministic key $K_{\text{reject}}(z, \text{ct})$ (so retries don't reveal validity via error exceptions), and verify how `v_a != v_b` leaks exact XOR `m_a ^ m_b` when coins repeat.
3. **Wire & Size Calculation for an AI Cluster (15 min):**
   - Compare TLS handshake key-share bytes sent per client flight across `X25519` (`32 B`), `X25519MLKEM768` (`32 + 1184 = 1216 B` client -> `32 + 1088 = 1120 B` server), and `ML-KEM-1024` (`1568 B`), checking whether each comfortably fits inside standard Ethernet `1500 B` MTU frames cleanly vs. risking IP packet fragmentation over legacy firewalls!

**Acceptance Criteria:** You can explain the exact role of `q=3329`, centered binomial noise $\eta$, FO re-encryption check, `z` implicit rejection secret, and coin uniqueness without hand-waving.

## Research Taste & Open Problems

**Open Problem 1 (Optimal Compression Tradeoffs vs. Decryption Failure Rate under Multi-Target Attacks):** Real FIPS 203 compresses ciphertext polynomials slightly (`d_u = 10/11`, `d_v = 4/5`) to save bytes, introducing minuscule non-zero rounding noise. Proving tight concrete multi-target failure bounds when adversaries query trillions of adaptive encapsulations requires delicate lattice-reduction tail analysis.

**Open Problem 2 (Decapsulation Side-Channel Resistance at Minimum Silicon Gate Count):** Because the secret vector `kp.s` sits directly inside the FO `Decaps` re-encryption check loop (`s^T u` + polynomial message encoding + conditional buffer move `ct == ct'`), making every single step hardware-masked and constant-time without blowing embedded SoC memory budgets remains an active silicon research race.

**Cargo-Cult Trap to Avoid:** Rolling custom "academic LWE encryption" without the Fujisaki–Okamoto ciphertext re-encryption check (`_pke_decrypt` exposed naked over a network RPC!), or combining `X25519` and `ML-KEM` by XORing un-hashed raw secrets instead of feeding length-prefixed domain-separated bytes through a proper cryptographic KDF combiner.

**1-Week Minimal Experiment:** Modify a scratch copy of `sim.py` to replace the simple constant noise step with FIPS-203-style ciphertext quantization compression (`compress(u, d)` / `decompress(u, d)` rounding $3329 \to 2^d$), and plot bit-error failure rates as $d$ drops from `12` down to `4`.

## Primary Reading & Artifacts

- **NIST FIPS 203 (August 2024)**, *Module-Lattice-Based Key-Encapsulation Mechanism Standard (`ML-KEM`)* — Authoritative byte specifications, NTT math, and FO CCA2 pseudocode.
- **Regev, O. (2005)** & **Bos et al. (`CRYSTALS-Kyber`)**, *On Lattices, Learning with Errors, Random Linear Codes, and Cryptography* — Foundational hardness proofs and parameter selection rationale.
- **Companion Lab:** Engine 1 in [`labs/bonus_ai_cyber_pqc/`](../../labs/bonus_ai_cyber_pqc/README.md) implements full Keygen, Encaps, FO Implicit-Rejection Decaps, Hybrid Combiner, Over-Noise Collapse, and Nonce-Reuse XOR Leakage in stdlib Python 3.12.

[← Module 6](./lesson-06-quantum-threat-models-shor-grover-hndl.md) | [Module Overview](./README.md) | [Module 8 →](./lesson-08-post-quantum-signatures-ml-dsa-slh-dsa-provenance.md)
