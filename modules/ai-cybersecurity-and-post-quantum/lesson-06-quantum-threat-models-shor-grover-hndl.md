# Module 6: Quantum Threat Models for AI Systems — Shor, Grover, Mosca's Theorem & Harvest-Now-Decrypt-Later

> **Special Module:** AI Cybersecurity & Post-Quantum Cryptography | **Lesson 6 of 10** | **Estimated Time:** 60–90 min | **Tracks:** AI Cyber & PQC, Governance | **Prerequisites:** [Module 3](./lesson-03-model-weight-security-and-confidential-ai.md), [Module 5](./lesson-05-ai-cryptanalysis-and-side-channel-attacks.md)

## The Sharp Thesis

Two costly misconceptions paralyze AI infrastructure security teams regarding quantum computing: either teams ignore quantum risk completely until hardware labs build a fault-tolerant quantum computer, or they panic and waste budget replacing symmetric AES-256 and SHA-256 ciphers that quantum computers barely dent. Both errors vanish once you separate **Shor's exponential public-key break** from **Grover's quadratic symmetric slowdown** and evaluate your infrastructure under **Mosca's Theorem ($X + Y > Z$)**. Because adversaries are capturing encrypted network traffic *today* (**Harvest-Now-Decrypt-Later**) and enterprise model weights, clinical RAG databases, hardware roots, and signed governance logs remain valuable for **5 to 15+ years**, any un-migrated classical RSA or ECDH boundary carrying multi-year secrets is already cryptographically late *right now*.

## Core Mechanics & Mental Model

### 1. Shor vs. Grover: Asymmetric Extinction vs. Quadratic Doubling

Quantum algorithms do **not** uniformly accelerate computation across all cryptography. Their impact cleanly bifurcates public-key from symmetric cryptography:

| Cryptographic Family | Concrete Algorithms Affected | Best Known Quantum Attack & Scaling | Security Impact & Action Required |
| --- | --- | --- | --- |
| **Algebraic Public-Key (Factoring / Discrete Log)** | `RSA-2048/4096`, `DH`, `ECDH`, `ECDSA`, `Ed25519` | **Shor's Algorithm (1994):** Quantum Fourier Transform finds group period in polynomial time $O((\log N)^3)$ | **Total catastrophic collapse.** Making RSA keys $4096$-bit or curves larger buys trivial delay under NIST IR 8547. **Must replace** with PQC (`ML-KEM`, `ML-DSA`, `SLH-DSA`). |
| **Symmetric Ciphers & Hash Preimage** | `AES-128 / AES-256`, `ChaCha20`, `SHA-256 / SHA-384 / SHA3-256` | **Grover's Algorithm (1996):** Unstructured search square-root speedup $O(\sqrt{2^k}) = O(2^{k/2})$ (non-parallelizable cleanly across $S$ cores: scales as $2^{k/2}/\sqrt{S}$) | **Quadratic reduction only.** `AES-256` retains $\ge 128$ bits post-quantum security (`2^{128}`+ ops); **AES-256 and SHA-384 / SHA3-256 stay approved and quantum-safe!** (`AES-128` discouraged for high-security CNSA 2.0 tiers). |
| **Symmetric Hash Collision** | `SHA-256`, `SHA3-256` | **BHT / Classical parallel rho:** Limited benefit due to massive quantum RAM costs; effective post-quantum bound stays $\approx 2^{n/2}$–$2^{n/3}$ | **Retain `SHA-384 / SHA-512` (`CNSA 2.0`)** or `SHA-256/SHA3-256` where $2^{128}$-bit preimage suffices; never deploy broken MD5/SHA-1. |

Notice the crisp consequence derived in Module 6: **you do NOT need quantum physics hardware to defend against quantum computers**, and **you do NOT abandon AES-256 or SHA3-256**. Post-Quantum Cryptography (`PQC`) runs cleanly on ordinary classical CPUs/GPUs today while replacing fragile group-theoretic trapdoors (`RSA`, `ECC`) with structured mathematical problems (lattices, error-correcting codes, and hash Merkle trees) against which Shor's period-finding provides zero exponential speedup.

### 2. Mosca's Theorem & Harvest-Now-Decrypt-Later (HNDL) Mathematics

Unlike digital signatures—which only become forgeable *once* a Cryptographically Relevant Quantum Computer (`CRQC`) physically exists—**confidentiality is retroactive**. Nation-state SIGINT agencies and criminal interceptors record encrypted fiber-optic traffic, TLS sessions, cloud backup dumps, and distributed model-weight transfers today, store them on cheap petabyte cold storage, and wait patiently for a future CRQC to strip classical `ECDH`/`RSA` session key wraps and unlock every past byte.

**Michele Mosca's Inequality** formalizes whether an AI infrastructure asset is already exposed *today*:

$$X + Y > Z \implies \text{Asset Compromised Unless Migrated Before } Z$$

Define the three exact operational time horizons:
- **$X$ (Migration Shelf-Time):** Total years required to inventory all cryptographic code, vendor SaaS APIs, HSMs, and container images, test PQC replacements (`ML-KEM`/`ML-DSA`), deploy across clusters, and decommission legacy clients (typically **2 to 5 years** for deep hardware/enterprise stacks).
- **$Y$ (Confidentiality Shelf-Life):** Years the data or weight artifact must stay secret *after* transmission (e.g., `0.25 yr` for a public web UI cache vs. **`9–15 yr`** for sovereign defense weights, genomic/medical RAG corpora, and proprietary architecture IP).
- **$Z$ (CRQC Arrival Horizon):** Years until an adversary deploys a CRQC capable of running Shor's algorithm on ECC P-256 / RSA-2048. Notice: **even conservative estimates placing $Z = 10$ to $12$ years mean any secret with $Y \ge 8$ years and $X \ge 2$ years is ALREADY overdue!**

### 3. Auditing AI Stack Assets Through HNDL Lens

Observe what happens when we run Engine 3A of [`labs/bonus_ai_cyber_pqc/`](../../labs/bonus_ai_cyber_pqc/README.md) on five realistic AI stack layers at $Z = 10.0$ years:

1. **Frontier Model Weights (`SL4` Transfers): $X = 2.5,\; Y = 9.0 \implies X + Y = 11.5 > 10.0$ (`EXPOSED`).** Copying encrypted 400 GB shards across data centers using classical ECDHE allows future attackers to decrypt exact architecture checkpoints long after training finishes.
2. **Clinical & Enterprise RAG Corpora: $X = 2.0,\; Y = 12.0 \implies X + Y = 14.0 > 10.0$ (`EXPOSED`).** Patient medical records, legal discovery embeddings, and enterprise telemetry captured over classical VPNs/TLS carry statutory multi-decade confidentiality mandates.
3. **GPU Hardware Attestation Roots (`FlexHEG` & Boot Keys): $X = 4.0,\; Y = 10.0 \implies X + Y = 14.0 > 10.0$ (`EXPOSED`).** Immutable silicon firmware roots take hardware refresh cycles (`~4 yr`) to roll across racks; delaying root-signing upgrades guarantees obsolete hardware in 2031+.
4. **Signed Governance & Safety Case Audit Logs: $X = 1.5,\; Y = 11.0 \implies X + Y = 12.5 > 10.0$ (`EXPOSED`).** Retroactively proving compliance or preventing silent log forgery across decade-long regulatory lookbacks fails unless signed with PQC/hash roots.
5. **Ephemeral Public UI Cache: $X = 0.5,\; Y = 0.25 \implies X + Y = 0.75 < 10.0$ (`SAFE`).** Publicly released assets with sub-year secrecy sensitivity require no panic migration—freeing engineering bandwidth to prioritize critical Layers 1–4 first!

### 4. Official Transition Deadlines Are Already Hard Constraints (`NIST IR 8547` & `CNSA 2.0`)

Waiting for certainty about exact hardware timelines is no longer an engineering choice because regulatory and procurement mandates enforce the timeline automatically:
- **NIST IR 8547 (Finalized October 27, 2026):** Explicitly **deprecates** RSA, ECDSA, EdDSA, DH, and ECDH across *all approved key sizes* after **2030** (increasing RSA-2048 to RSA-4096 buys zero compliance extension!), and cleanly **disallows** all quantum-vulnerable public-key algorithms after **2035**.
- **NSA CNSA 2.0 (`CNSSP 15`):** Enforces new National Security System acquisitions supporting CNSA 2.0 (`ML-KEM-1024`, `ML-DSA-87`, `LMS/XMSS`) beginning **January 1, 2027**, phases out non-PQC hardware/software by **2030**, and mandates universal transition by **December 31, 2031**.

## Frontier & Futuristic Horizon (2026–2035)

- **Quantum Cryptanalysis Compute Governance:** Just as Phase 9 ([Day 88](../../curriculum/phase-09-futuristic-alignment-and-automated-research/day-088.md)) tracks extreme classical AI training FLOP clusters, sovereign security teams monitor cryogenic dilution capacity, logical-qubit error-correction milestones, and quantum-cloud API telemetry to dynamically revise parameter $Z$ in enterprise risk registers.
- **Urgency Flip From Key Exchange to Signatures:** Organizations rush **ML-KEM hybrid key exchange (`X25519MLKEM768`)** *first* (`2025–2027`) because confidentiality is exposed to HNDL right now, followed tightly by **ML-DSA / LMS / XMSS software & firmware signing** (`2026–2030`) before a CRQC physically turns on to forge updates or impersonate workloads.
- **Re-Encrypting Archived Cryptographic Vaults:** Multi-year enterprise secrets encrypted once under classical RSA-OAEP wraps require active envelope re-wrapping using PQC KEMs and fresh symmetric DEKs so archived cold backups cannot be unlocked post-CRQC even if ciphertext blobs were already backed up externally.

## Actionable Drill (45 Minutes)

**Goal:** Score your own project or target organization's AI assets using Mosca's Theorem ($X + Y > Z$) and prevent classic quantum-threat misconceptions in executive planning.

1. **Compute a 5-Asset Mosca Risk Ledger (20 min):**
   - Pick 5 concrete cryptographic boundaries in an AI deployment (`Inference API TLS`, `Checkpoint KMS DEK Wrap`, `GPU TEE Boot ROM Verification`, `MCP Client OAuth JWT Signing`, `Short-lived Public Assets CDN`).
   - Estimate honest $(X, Y)$ horizons for each against both $Z = 10$ years and a pessimistic $Z = 7$ years surprise scenario. Flag every asset triggering $X + Y > Z$ and assign priority tier `P0 (HNDL Confidential)` vs. `P1 (Long-Lived Signatures)` vs. `P2 (Ephemeral)`.
2. **Audit Classical Fallback & Key-Size Myths (10 min):**
   - Suppose a vendor sales engineer writes: *"Our AI vector database uses 4096-bit RSA key exchange and AES-128-GCM, so we are safe until 2040 under NIST rules."* Identify **both** technical errors in that sentence (`RSA-4096` breaks under Shor polynomially and is deprecated after 2030 under NIST IR 8547; `AES-128` drops below the recommended 128-bit post-quantum target / CNSA 2.0's strict `AES-256` baseline).
3. **Run & Perturb Engine 3A in Lab (15 min):**
   - Execute `python3 -m labs.bonus_ai_cyber_pqc` and inspect `analyze_hndl_portfolio(crqc_horizon_z=7.5, migrated=False)`. Record which previously borderline infrastructure components flip from `SAFE` to `EXPOSED` when CRQC arrival shrinks by 2.5 years.

**Acceptance Criteria:** Your risk ledger cleanly separates HNDL confidentiality assets from pre-CRQC signature assets and demonstrates why larger RSA/ECC parameters provide zero long-term protection.

## Research Taste & Open Problems

**Open Problem 1 (End-to-End Post-Quantum Provenance of Pre-Transition Encrypted Backups):** Once encrypted historical training datasets or telemetry snapshots have already traversed public transit links between 2020 and 2026 under classical ECDHE, migration cannot retroactively protect captured wiretap copies. How do risk owners quantify residual exposure windows cleanly in safety-case defeater arguments (connecting to [Day 91](../../curriculum/phase-10-safety-cases-governance-and-capstone/day-091.md))?

**Open Problem 2 (Tight Resource Bounds for Lattice Attacks Alongside Hybrid Combiners):** As quantum fault-tolerant surface codes improve, could hybrid quantum-classical lattice sieving shave meaningful bit-security constants off Category 1 (`ML-KEM-512`) vs. Category 3/5 (`ML-KEM-768/1024`)? How should infrastructure standards balance bandwidth overhead against security margins when hardware stays deployed for 10+ years?

**Cargo-Cult Trap to Avoid:** Replacing `AES-256` with obscure custom `"quantum-encrypted"` symmetric algorithms while leaving TLS 1.3 handshake key exchange on bare `X25519` and root code-signing keys on `ECDSA P-256`.

**1-Week Minimal Experiment:** Build a small Python CLI scanner inspecting local OpenSSL/TLS endpoints (`ssl` module) or mock `CBOM` JSON configs across a sample repository to automatically detect quantum-vulnerable algorithms (`RSA`, `ECDSA`, `ECDH`, `Ed25519`), estimate Mosca $(X + Y - Z)$ slack per endpoint, and emit prioritized remediation tickets.

## Primary Reading & Artifacts

- **NIST IR 8547 (Final, October 2026)**, *Transition to Post-Quantum Cryptography Standards* — Official U.S. federal deprecation (`2030`) and disallowance (`2035`) schedule for all quantum-vulnerable public-key algorithms.
- **Mosca, M. (2018)**, *Cybersecurity in an Era with Quantum Computers: Will We Be Ready?* (`IEEE Security & Privacy`) — Canonical formulation of $X + Y > Z$ transition risk math.
- **NSA Cybersecurity Advisory**, *Commercial National Security Algorithm Suite 2.0 (`CNSA 2.0`) & `CNSSP 15` Transition Milestones*.
- **Next Module:** [Module 7: Lattice Cryptography & ML-KEM (NIST FIPS 203) — Module-LWE, NTT, Fujisaki–Okamoto & Failure Modes →](./lesson-07-lattice-cryptography-and-ml-kem-fips-203.md)

[← Module 5](./lesson-05-ai-cryptanalysis-and-side-channel-attacks.md) | [Module Overview](./README.md) | [Module 7 →](./lesson-07-lattice-cryptography-and-ml-kem-fips-203.md)
