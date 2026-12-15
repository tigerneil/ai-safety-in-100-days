# Module 8: Post-Quantum Signatures (FIPS 204 ML-DSA & FIPS 205 SLH-DSA) — Quantum-Safe Model Signing, C2PA & Firmware Roots

> **Special Module:** AI Cybersecurity & Post-Quantum Cryptography | **Lesson 8 of 10** | **Estimated Time:** 60–90 min | **Tracks:** AI Cyber & PQC, Governance | **Prerequisites:** [Module 7](./lesson-07-lattice-cryptography-and-ml-kem-fips-203.md), [Module 3](./lesson-03-model-weight-security-and-confidential-ai.md)

## The Sharp Thesis

Unlike key exchange—where Harvest-Now-Decrypt-Later already exposes today's confidential secrets—digital signatures do not retro-break once verified *prior* to CRQC availability. Yet signatures sit at the **longest-lived, hardest-to-replace root of AI systems**: immutable GPU ROM keys (`FlexHEG`), software release roots, Model Bills of Materials (`MBOMs`), MCP manifest lockfiles, and C2PA provenance certificates expected to verify cleanly 10–15 years into the future. Replacing 64-byte ECDSA signatures with **FIPS 204 ML-DSA** (`2,420–4,627 B`), **FIPS 205 SLH-DSA** (`7,856–49,856 B`), or **NIST SP 800-208 stateful `LMS`/`XMSS`** is not a tiny library import tweak—it forces deliberate engineering tradeoffs across packet budgets, stateless vs. stateful signing counters, and conservative mathematical fallback guarantees.

## Core Mechanics & Mental Model

### 1. Comparing FIPS 204 (`ML-DSA`), FIPS 205 (`SLH-DSA`) & Stateful Hash Schemes (`LMS`/`XMSS`)

NIST standardized two complementary stateless signature families in August 2024 alongside existing stateful hash schemes (plus upcoming `FN-DSA` from Falcon for ultra-compact lattice signatures):

| Algorithm (Standard) | Mathematical Basis | Public Key | Signature Size | Signing Speed | Primary AI / Infra Use Case |
| --- | --- | --- | --- | --- | --- |
| **ECDSA P-256** (Legacy Baseline) | Elliptic-curve ECDLP (Shor-broken!) | `64 B` (`33 B` comp) | `64 B` | Very fast | **Deprecated after 2030, disallowed 2035** (`NIST IR 8547`) |
| **ML-DSA-44** (`FIPS 204`, Cat 2) | Module-LWE + Module-SIS (Lattice) | `1,312 B` | `2,420 B` | Sub-ms (`< 0.5 ms`) | Tight internal microservice tokens (requires `192+` bit RBG nuance noted in IR 8547) |
| **ML-DSA-65** (`FIPS 204`, Cat 3) | Module-LWE + Module-SIS (Lattice) | `1,952 B` | `3,309 B` | Fast (`~0.5–1 ms`) | **General default**: TLS auth, C2PA media manifests, MCP artifact signing |
| **ML-DSA-87** (`FIPS 204`, Cat 5) | Module-LWE + Module-SIS (Lattice) | `2,592 B` | `4,627 B` | Fast (`~1 ms`) | **NSA CNSA 2.0 mandatory**: sovereign telemetry, high-assurance API identity |
| **SLH-DSA-SHA2-128s** (`FIPS 205`, Cat 1) | Hash-only Merkle/Hypertree (`SPHINCS+`) | `32 B` | `7,856 B` | Slow (`~50–400 ms`) | Ultra-conservative root CAs, long-lived model release roots (tiny pubkey!) |
| **SLH-DSA-SHA2-256s / 256f** (`FIPS 205`, Cat 5) | Hash-only Merkle/Hypertree | `64 B` | `29,792 B` (`s`) / `49,856 B` (`f`) | Slow (`s`) / Mod (`f`) | Root certification fallback immune even to unforeseen algebraic lattice breakthroughs |
| **LMS / XMSS** (`NIST SP 800-208`) | **Stateful** Hash Merkle + WOTS+ | `~56–68 B` | `~2.5–4 KB` | Fast (`~ms`) | **Firmware & boot ROM verification** (`CNSA 2.0` approved; strict single-use state counter!) |

Notice the crisp engineering distinction illustrated hands-on inside Engine 2 of [`labs/bonus_ai_cyber_pqc/`](../../labs/bonus_ai_cyber_pqc/README.md): hash-based signatures require **zero algebraic trapdoor assumptions** (`RSA` factoring, `ECDSA` group curves, or Euclidean lattices). As long as `SHA-256`, `SHA-512`, or `SHA3-256` remains second-preimage and collision resistant, an adversary cannot forge a signature!

### 2. How Fiat–Shamir with Aborts (`ML-DSA`) vs. Merkle OTS (`SLH-DSA` / `LMS`) Actually Work

- **How `ML-DSA` Works (Lattice Geometry):** Like classical Schnorr/EdDSA, the signer picks secret small-norm vectors $(\mathbf{s}_1, \mathbf{s}_2)$ with $\mathbf{t} = \mathbf{A}\mathbf{s}_1 + \mathbf{s}_2$, samples fresh masking randomness $\mathbf{y}$, commits to high-order bits $\mathbf{w}_1 = \text{HighBits}(\mathbf{A}\mathbf{y})$, hashes the commitment plus message into sparse challenge $c = H(\mu \,\|\, \mathbf{w}_1)$, and outputs response $\mathbf{z} = \mathbf{y} + c\mathbf{s}_1$ **only if $\mathbf{z}$ leaks nothing about $\mathbf{s}_1$**. If $\|\mathbf{z}\|_\infty$ exceeds safety margin $\gamma_1 - \beta$, signing **aborts cleanly and retries** with fresh randomness (`~3.85–5.1` average attempts in FIPS 204). Hedged signing adds randomness per signature to resist fault/DLSCA attacks cleanly.
- **How Hash-Based Merkle Signatures Work (`WOTS+` + Merkle Tree — Built in Lab Engine 2!):** A **Winternitz One-Time Signature (`WOTS+`)** turns a one-way hash chain into a signature: start from random secret chain seeds $\text{sk}_i$, hash each $\text{sk}_i$ $15$ times ($w = 16$) to form public key leaves, and sign a 256-bit digest by revealing intermediate hash step $d_i$ along each chain plus a small checksum preventing an attacker from trivially advancing every digit! Because reusing one WOTS leaf leaks enough chain values to forge other messages, schemes wrap $2^h$ WOTS leaves beneath a single binary **Merkle Tree root** (`root_pk`):
  - **Stateful (`LMS`/`XMSS`):** The signer strictly tracks an integer index counter (`leaf_idx = 0, 1, 2, ...`) inside hardened HSM/OTP memory and refuses ever to reuse a leaf twice—yielding tiny public keys (`< 68 B`) and ~2.5 KB signatures ideal for **low-frequency immutable firmware & GPU BIOS ROM signing** where HSM index locking is strict.
  - **Stateless (`SLH-DSA`):** Combines a few-time signature layer (`FORS`) with an astronomically deep multi-level hypertree chosen randomly per message digest—eliminating fatal state-counter disasters cleanly at the cost of larger `7.8–49.8 KB` signatures and slower CPU signing.

### 3. Securing Four Critical AI Provenance Surfaces With PQC Signatures

Applying post-quantum signatures strategically avoids trying to shove 30 KB signatures inside latency-critical per-packet checks while fortifying long-lived trust roots:

1. **AI Model Checkpoints, LoRAs & MBOMs (`ML-DSA-65/87` + `SLH-DSA` Root):** Open-weights publishers (`safetensors` hubs, enterprise registries) bind container digests, SBOMs, DBOM corpus Merkle roots, safety eval certificates ([Day 98](../../curriculum/phase-10-safety-cases-governance-and-capstone/day-098.md)), and checkpoint chunk hashes inside one canonical manifest signed via `ML-DSA-87` (chained up to an offline `SLH-DSA` org root CA). Even on terabyte weights, the `ML-DSA-87` verification overhead is $< 1\text{ ms}$ + `4,627 B` once per artifact pull!
2. **MCP Tool Manifests & Agent Policy Policies (Connecting Module 2):** Signing external MCP plugin digests and policy rules with `ML-DSA-65` blocks silent remote schema swaps and ensures organization-wide allowlists stay verifiable even under compromised CDN caches.
3. **C2PA Media & Agent Output Provenance ([Day 76](../../curriculum/phase-08-multi-agent-and-societal-resilience/day-076.md)):** As verified capture attestation certificates (camera sensors, forensic synthetic-media watermarks) remain archived in historical archives or journalism registries for 10+ years, replacing `ECDSA` C2PA certs with `ML-DSA-65` prevents retroactive spoofing once CRQCs appear.
4. **Confidential GPU TEE & FlexHEG Hardware Attestation (`LMS`/`XMSS` + `ML-DSA-87`):** Silicon manufacturers follow NSA `CNSA 2.0` **today** for firmware and immutable hardware boot verification using `LMS`/`XMSS` (or `ML-DSA-87`) because GPU boards manufactured in 2027 remain racked across clusters past the 2031 transition window!

## Frontier & Futuristic Horizon (2026–2035)

- **`FN-DSA` (`Falcon` Derivative) for Space-Constrained Provenance:** Expected NIST standardization of **FN-DSA** delivers crisp compact lattice signatures (~`666 B` at Category 1 vs. `2,420 B` for ML-DSA-44), attractive for compact network headers, IoT sensors, and hardware attestation tokens where 4 KB signatures hurt framing limits—though constant-time floating-point implementation complexity keeps ML-DSA primary elsewhere.
- **Zero-Footprint Sigstore / Rekor Transparency Logs (`PQ-Sigstore`):** Public model registries migrate short-lived keyless OIDC signing pipelines (Fulcio/Rekor transparency logs) over to `ML-DSA-65` certificates verified against transparency inclusion proofs, closing legacy signature gaps across automated CI pipelines.
- **Composite Certificates & Dual-Signature Rollout:** X.509 certificate chains adopt composite/catalyst transitions (`ECDSA P-384` + `ML-DSA-87` or standalone PQC test hierarchies) allowing legacy auditors to validate existing signatures while upgraded agents verify post-quantum roots immediately.

## Actionable Drill (45 Minutes)

**Goal:** Hands-on audit of Winternitz–Merkle hash-based provenance mechanics using `labs/bonus_ai_cyber_pqc/` and protocol size budgeting for TLS / C2PA chains.

1. **Dissect Winternitz Checksums & One-Time Constraints (15 min):**
   - Inspect [`_digest_to_wots_digits`, `pq_keygen`, `pq_sign`, and `pq_verify` in `labs/bonus_ai_cyber_pqc/sim.py`](../../labs/bonus_ai_cyber_pqc/sim.py).
   - Explain carefully *why* `_digest_to_wots_digits` appends the 3 checksum nibbles (`checksum = sum(15 - d)`): if those 3 checksum chains were removed, show precisely how an adversary observing a valid signature on `digest_A` can forge a valid signature on any `digest_B` whose nibbles are component-wise $\ge$ `digest_A` simply by advancing hash chains forward!
   - Also explain *why* signing two *different* MBOM manifests using the *exact same* `leaf_idx = 0` breaks one-time WOTS+ security immediately (revealing multiple intermediate preimages along the chains).
2. **Execute & Verify Engine 2 Tamper Detection (15 min):**
   - Run `python3 -c "from labs.bonus_ai_cyber_pqc import run_provenance_experiment; print(run_provenance_experiment())"`.
   - Confirm exact output: valid MBOM + MCP manifest passes, 1-hex-char weight tampering fails, 1-tool-name MCP swap fails, and corrupted Merkle auth sibling fails cleanly—requiring `1,137` bytes for our toy 4-leaf manifest signature.
3. **Compute TLS Certificate Chain Overhead Under PQC (15 min):**
   - A standard 3-cert TLS chain (`Leaf -> Intermediate -> Root`) carries 2 public keys + 2 signatures inside the server handshake (Root key already pinned locally).
   - Compute the total raw certificate-chain byte expansion switching from **ECDSA P-256** (`64 B + 64 B` per hop) to **ML-DSA-65** (`1,952 B` pubkey + `3,309 B` sig per hop) vs. **SLH-DSA-128s** (`32 B` pubkey + `7,856 B` sig), and explain why `SLH-DSA` works best on infrequent **Root CA / Offline Artifact Signatures** rather than busy HTTPS web leaves.

**Acceptance Criteria:** You can prove mathematically why Winternitz checksums prevent forward-chain forgery, explain stateful `LMS` counter risk vs. stateless `SLH-DSA`, and select the right NIST PQC signature scheme for checkpoints vs. TLS leaves vs. GPU boot ROMs.

## Research Taste & Open Problems

**Open Problem 1 (Fault-Attack Resilience in Stateful & Stateless Signing Hardware):** In both `ML-DSA` and `SLH-DSA`, a single glitch during internal tree signing (`SPHINCS+` few-time signature generation) or secret polynomial sampling leaks huge fractions of the signing key across just two glitched calls. Hedged signing and dual-computation verification catch simple glitches, but verifying cost-effective hardware protection at data-center HSM speeds stays active research.

**Open Problem 2 (Compact Multi-Signature & Aggregation Schemes Over Lattices):** Today, signing a safety case backed by `k = 5` independent evaluator teams requires shipping 5 separate ~3.3 KB `ML-DSA-65` signatures (`~16.5 KB`), unlike classical BLS/Schnorr signature aggregation. Practical, compact post-quantum aggregate signatures suitable for distributed safety logs and consensus remain a major open cryptography frontier.

**Cargo-Cult Trap to Avoid:** Signing frontier model checkpoints with **`LMS`/`XMSS` inside replicated stateless cloud CI workers** (`Docker` containers cloned horizontally without synchronized atomic NV storage!). Reusing the same `leaf_idx` across two stateless cloud pods breaks `LMS`/`XMSS` completely on invocation #2; distributed cloud CI pipelines MUST use **stateless `ML-DSA` or `SLH-DSA`**!

**1-Week Minimal Experiment:** Modify [`labs/bonus_ai_cyber_pqc/sim.py`](../../labs/bonus_ai_cyber_pqc/sim.py) locally in scratch tests to temporarily strip the 3 checksum digits inside `_digest_to_wots_digits`, then write a 15-line attacker function that takes a legitimate signature on `mbom_a` and forges a valid signature on an elevated `mbom_admin` whose SHA3 digest nibbles happen to dominate (or grind nonce suffix until all 64 nibbles satisfy `d_admin[i] >= d_a[i]`), proving why WOTS checksums are mathematically mandatory!

## Primary Reading & Artifacts

- **NIST FIPS 204 (August 2024)**, *Module-Lattice-Based Digital Signature Standard (`ML-DSA`)* — Full specification for `ML-DSA-44`, `ML-DSA-65`, and `ML-DSA-87`.
- **NIST FIPS 205 (August 2024)**, *Stateless Hash-Based Digital Signature Standard (`SLH-DSA`)* — Parameter sets trading off tiny keys (`32–64 B`), signing speed, and `7.8–49.8 KB` conservative hash-only security.
- **NIST SP 800-208**, *Recommendation for Stateful Hash-Based Signature Schemes (`LMS`/`XMSS`)* — Mandatory HSM counter/state discipline for immutable firmware roots.
- **Companion Lab:** Engine 2 in [`labs/bonus_ai_cyber_pqc/`](../../labs/bonus_ai_cyber_pqc/README.md) implements Winternitz `w=16` + Merkle tree verification cleanly from pure Python 3.12 SHA3-256 primitives.

[← Module 7](./lesson-07-lattice-cryptography-and-ml-kem-fips-203.md) | [Module Overview](./README.md) | [Module 9 →](./lesson-09-pqc-migration-hybrid-tls-and-crypto-agility.md)
