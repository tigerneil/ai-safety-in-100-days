# Module 10: Special Module Capstone Lab — Pure-Python LWE/ML-KEM, Post-Quantum Merkle Provenance & HNDL/Cyber Risk Arena

> **Special Module:** AI Cybersecurity & Post-Quantum Cryptography | **Lesson 10 of 10** | **Estimated Time:** 60–90 min | **Tracks:** AI Cyber & PQC, All Tracks | **Prerequisites:** [Modules 1–9](./README.md), [`labs/bonus_ai_cyber_pqc/README.md`](../../labs/bonus_ai_cyber_pqc/README.md)

## The Sharp Thesis

Cryptographic agility and AI cybersecurity become fragile abstraction slogans unless every engineer can trace the failure boundaries in runnable code. On Module 10, you execute, inspect, and stress-test [`labs/bonus_ai_cyber_pqc/`](../../labs/bonus_ai_cyber_pqc/README.md)—a zero-dependency Python 3.12 simulation suite uniting **Module-LWE encapsulation & Fujisaki–Okamoto CCA2 implicit rejection (`Engine 1`)**, **hash-based Winternitz–Merkle model & MCP provenance signing (`Engine 2`)**, and **Mosca HNDL exposure + Garfinkel–Dafoe cyber defense equilibrium scoring (`Engine 3`)** in under 1.2 seconds total runtime.

## Core Mechanics & Mental Model

### 1. Lab Architecture Overview

All three engines share one consistent engineering philosophy: **transparent standard-library algorithms (`hashlib.sha3_256`, `sha3_512`, `shake_256`, `hmac.compare_digest`, `int.bit_count()`) with zero external binary black boxes**:

| Engine | Target Principle | Key Verified Failure Mode | Key Verified Mitigation |
| --- | --- | --- | --- |
| **Engine 1 (`KEM`)** | `q=3329`, `dim=16`, $\text{CBD}_\eta$ noise, FO CCA2 & Hybrid KDF (`X25519+LWE`) | Active tamper without FO check leaks bits; `eta=180` collapses decoding (`9.96%` BER); coin reuse leaks exact `m1 XOR m2` | FO re-encryption check rejects `100.0%` tampered ciphertexts cleanly into `J(z \|\| ct)`; calibrated `eta=2` holds `100.0%` match |
| **Engine 2 (`Provenance`)** | Winternitz OTS (`w=16`, `67` chains) + 4-leaf `SHA3-256` Merkle Root on `MBOM + MCP` | Classical ECDSA/RSA signatures collapse under CRQC Shor attacker; 1-char tamper or bad auth path breaks unverified blobs | Exact SHA3-256 Merkle verification (`1,137 B` sig) blocks tampered weights, swapped MCP tools & broken paths while resisting CRQCs |
| **Engine 3 (`HNDL & Cyber`)** | Mosca $X + Y > Z$ ($Z=10$ yr) + Garfinkel–Dafoe $P_{\text{breach}}(O, D)$ | Classical RSA/ECC exposes **`4` critical AI assets** to HNDL; unpatched trailing edge suffers **`97.92%`** breach probability at $10\times$ offense | Hybrid PQC migration cuts critical HNDL assets **`4 -> 0`**; Autonomous `CRS + CaMeL + PQC` cuts peak breach risk by **`71.3%`** |

### 2. Observed CLI Output Walkthrough (`python3 -m labs.bonus_ai_cyber_pqc`)

Running `python3 -m labs.bonus_ai_cyber_pqc` executes all three engines sequentially and produces deterministic quantitative tables:

```text
[ENGINE 1] Educational Module-LWE / FO-KEM (q=3329, dim=16)
Regime                       |  eta |  SS Match |   BitErr | FO Reject
honest_calibrated            |    2 |    100.0% |    0.00% |      0.0%
tampered_cca2_attack         |    2 |      0.0% |    0.00% |    100.0%
over_noisy_uncalibrated      |  180 |      0.0% |    9.96% |    100.0%
Hybrid X25519+LWE KDF Match: True (FO valid=True) | Nonce-Reuse Exact XOR Leak: True

[ENGINE 2] Winternitz-Merkle SHA3-256 Model & MCP Manifest Provenance
Signature Size (bytes)         : 1137
Valid MBOM + MCP Verified      : True
Tampered Weights Rejected      : True
Tampered MCP Tool Rejected     : True
Corrupted Merkle Path Rejected : True
Under Simulated CRQC Attacker  : Classical RSA/ECDSA forged=True | Hash-PQC forged=False
```

And across the portfolio & cyber-defense scaling sweeps:

```text
[ENGINE 3A] Mosca HNDL Exposure (X + Y > Z, Z=10.0 yrs)
Frontier Model Weights (SL4)       |  11.50 |     1.50 |    EXPOSED | SAFE
Clinical & Enterprise RAG Corpus   |  14.00 |     4.00 |    EXPOSED | SAFE
GPU Hardware Attestation Root      |  14.00 |     4.00 |    EXPOSED | SAFE
Signed Governance & Safety Logs    |  12.50 |     2.50 |    EXPOSED | SAFE
Ephemeral Public UI Cache          |   0.75 |     0.00 |       SAFE | SAFE
Critical HNDL-Exposed Assets   : Before=4 -> After Migration=0

[ENGINE 3B] Garfinkel-Dafoe AI Cyber Equilibrium (P_breach)
         1.0x | Trailing-Edge: 54.20% | Autonomous CRS+CaMeL+PQC: 11.41% | Reduction: 79.0%
        10.0x | Trailing-Edge: 97.92% | Autonomous CRS+CaMeL+PQC: 28.08% | Reduction: 71.3%
```

### 3. Why Every Detail Inside `sim.py` Matters operationally

Look closely at three pedagogical traps engineered deliberately inside [`labs/bonus_ai_cyber_pqc/sim.py`](../../labs/bonus_ai_cyber_pqc/sim.py):
1. **`_pke_decrypt` vs. `lwe_decaps`:** Even when `tampered_cca2_attack` alters `v_list[0]` slightly by `+17 mod 3329` (well inside the `832` decoding margin so raw `_pke_decrypt` would return the untouched bits of `msg`!), the **Fujisaki–Okamoto re-encryption check (`_pke_encrypt(pk, m_prime, coin_prime)`) reconstructs a different `v_list[0]`**, detects the mismatch in constant time via `hmac.compare_digest`, and returns `SHA3-256(kp.z || ct_hash)` (`100.0% FO Reject`). Without that re-encryption check, subtle modifications near decision boundaries let attackers recover secret vector `s`!
2. **`_cbd_sample` via exact `int.bit_count()`:** Sampling exact centered binomial noise $\text{CBD}_\eta$ across both $\eta = 2$ and $\eta = 180$ confirms empirically why widening error noise collapses reliable decoding at $\lfloor q/4 \rfloor$, underscoring why FIPS 203 restricts `(eta1, eta2)` strictly per security level.
3. **`demonstrate_nonce_reuse_leak()`:** Even strong calibrated LWE ($\eta = 2$, $q = 3329$) collapses cleanly with **zero lattice cryptanalysis** (`xor_leak_exact = True`) if two messages share the exact same encryption coin—mirroring real hardware RNG bugs.

### 4. Connecting Cyber + PQC Cleanly Into Your Phase 10 Safety Case

Remember [Day 98](../../curriculum/phase-10-safety-cases-governance-and-capstone/day-098.md): an enterprise frontier model deployment **safety case (`Claims-Arguments-Evidence`)** must justify why weights, MCP adapters, autonomous patch pipelines, and attestation logs stay tamper-free across the system's operational lifetime. Integrating Modules 1–10 adds concrete, testable `Defeater` checks into your safety case:
- `Defeater Check D1 (HNDL)`: Every asset with $Y > 2$ years uses hybrid `X25519MLKEM768` or `ML-KEM-1024`.
- `Defeater Check D2 (MCP / MBOM)`: External tool schemas and model checkpoints pin `SHA3-256` / `ML-DSA-87` digests validated prior to execution.
- `Defeater Check D3 (Side-Channel)`: Sensitive cryptographic decapsulation routines pass `dudect` constant-time assembly checks.

## Frontier & Futuristic Horizon (2026–2035)

Between 2026 and 2035, open-source cryptographic education and automated agent security converge into reproducible, testable security infrastructure:
- **Zero-Dependency Cryptographic Regression Harnesses in CI:** Just as [`test_lab.py`](../../labs/bonus_ai_cyber_pqc/test_lab.py) runs 12 deterministic invariants covering tamper rejection, nonce-reuse checks, and hybrid combiners in 1.1 seconds, frontier AI orgs integrate automated adversarial cryptographic test suites directly alongside ML training evals so silent provider downgrades or malformed key-rotation configs never ship.
- **Graduating From Educational LWE Into Production Libraries:** After breaking and mastering every line of `labs/bonus_ai_cyber_pqc/sim.py`, transition directly to audited native C/Rust production libraries (`liboqs`, `OpenSSL 3.5+`, `pqcrypto` Rust crates, `BoringSSL`) rather than deploying un-hardened pure-Python crypto into production workloads!

## Actionable Drill (45 Minutes)

**Goal:** Execute all 12 tests in `labs/bonus_ai_cyber_pqc`, inspect intermediate failures directly via Python, and write one adversarial perturbation experiment.

1. **Run & Verify the Complete Suite (10 min):**
   ```bash
   python3 -m labs.bonus_ai_cyber_pqc
   pytest labs/bonus_ai_cyber_pqc -q
   ruff check labs/bonus_ai_cyber_pqc
   ```
   Confirm `12 passed`, `ruff` clean (`All checks passed!`), and verify your CLI numbers match the walkthrough table above.
2. **Trace the Nonce-Reuse & Over-Noise Phase Transition (20 min):**
   - Run an inline one-liner sweeping `eta` values `[2, 20, 60, 120, 180]` across `LWEParams(q=3329, dim=16, eta=...)` and `lwe_keygen`/`lwe_encaps`/`lwe_decaps` to observe the exact knee where single-bit error rates explode from `0.00%` through `< 1%` up to collapse across 128-bit seeds!
   - Inspect `hybrid_combine_secrets(b"CLASSICAL_BROKEN", pqc_ss)` vs. `hybrid_combine_secrets(classic_ss, pqc_ss)` and confirm in output why even complete Shor recovery of `X25519` still leaves session keys cryptographically uncorrelated from the real key.
3. **Break & Fix Checksum / CRQC Assumptions (15 min):**
   - Query `analyze_hndl_portfolio(crqc_horizon_z=6.0, migrated=False)` vs. `migrated=True`. Identify which previously `"1.5 yr gap"` asset suddenly doubles to a `5.5 yr` exposure gap when CRQC arrival tightens to 6 years.

**Acceptance Criteria:** You can explain every output metric produced by `labs/bonus_ai_cyber_pqc`, verify FO implicit-rejection determinism cleanly, and articulate the boundary separating *educational pure-Python labs* from *audited constant-time production C/Rust implementations*.

## Research Taste & Open Problems

**Open Problem 1 (End-to-End Composed Security Proof Linking `CaMeL`, TEEs & Hybrid PQC):** What is the cleanest formal specification language that verifies agent control-flow non-interference (CaMeL) **jointly** with downgrade-resistant PQC enclave attestation (`X25519MLKEM768` + `ML-DSA-87`), proving that a compromised network hop cannot launder tainted data past enclave boundaries?

**Open Problem 2 (Realistic Threat-Calibrated `CRQC` & Offense-Multiplier Forecasting):** Both Mosca (`Z`) and Garfinkel–Dafoe (`O^theta`) depend on forward forecasts of quantum fault tolerance and autonomous exploit tooling. How should engineering teams calibrate quantitative update triggers ([Day 92](../../curriculum/phase-10-safety-cases-governance-and-capstone/day-092.md)) so security budgets scale proactively before surprise capability jumps?

**Cargo-Cult Trap to Avoid:** Shipping educational pure-Python cryptographic toy code (including our unmasked, variable-time Python `sim.py`!) directly into production authentication or key management instead of audited constant-time `FIPS 203 / 204 / 205` native modules.

**1-Week Minimal Experiment:** Fork `labs/bonus_ai_cyber_pqc/sim.py` into a scratch module and implement true 256-degree negacyclic polynomial NTT multiplication over $\mathbb{Z}_{3329}[X]/(X^{256}+1)$ alongside `pytest` unit checks comparing NTT fast multiplication against naive $O(n^2)$ schoolbook convolution modulo $X^{256}+1$.

## Primary Reading & Artifacts

- **Special Extension Lab:** [`labs/bonus_ai_cyber_pqc/`](../../labs/bonus_ai_cyber_pqc/README.md) (`sim.py`, `__main__.py`, `test_lab.py`).
- **NIST Post-Quantum Core Suite:** `FIPS 203` (`ML-KEM`), `FIPS 204` (`ML-DSA`), `FIPS 205` (`SLH-DSA`), and `NIST IR 8547` (October 2026 Final).
- **OWASP & RAND AI Security Suite:** *OWASP Top 10 for Agentic Applications (2026)*, *OWASP MCP Top 10*, *MITRE ATLAS*, and RAND *Securing AI Model Weights (`SL1–SL5`)*.
- **Continue Into Core Spine:** Apply these cyber and post-quantum assurance principles directly inside [Phase 5 Agent Security Lab](../../labs/phase_05_agent_security/README.md) and [Day 98: Frontier Safety Case Capstone](../../curriculum/phase-10-safety-cases-governance-and-capstone/day-098.md).

[← Module 9](./lesson-09-pqc-migration-hybrid-tls-and-crypto-agility.md) | [Module Overview](./README.md) | [Lab README →](../../labs/bonus_ai_cyber_pqc/README.md)
