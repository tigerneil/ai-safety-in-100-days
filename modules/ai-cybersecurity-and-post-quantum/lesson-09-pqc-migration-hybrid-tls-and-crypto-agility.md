# Module 9: Post-Quantum Migration Engineering — NIST IR 8547, CNSA 2.0, X25519MLKEM768 Hybrid TLS & Crypto-Agility

> **Special Module:** AI Cybersecurity & Post-Quantum Cryptography | **Lesson 9 of 10** | **Estimated Time:** 60–90 min | **Tracks:** AI Cyber & PQC, Governance | **Prerequisites:** [Module 6](./lesson-06-quantum-threat-models-shor-grover-hndl.md), [Module 7](./lesson-07-lattice-cryptography-and-ml-kem-fips-203.md), [Module 8](./lesson-08-post-quantum-signatures-ml-dsa-slh-dsa-provenance.md)

## The Sharp Thesis

Knowing the mathematics of `ML-KEM` and `ML-DSA` solves less than 20% of a real post-quantum transition. The remaining 80% is **systems migration engineering**: locating invisible legacy RSA/ECDH calls buried inside compiled GPU drivers, Python `urllib` wrappers, gRPC proxies, HSM firmware, and Kubernetes mTLS sidecars; deploying **`X25519MLKEM768` hybrid TLS 1.3** safely without tripping enterprise middlebox MTU fragmentation limits; and architecting **crypto-agility** so an entire fleet never gets hard-coded to one algorithm again. Organizations treating PQC as a simple `pip upgrade cryptography` patch stall mid-rollout while failing **NIST IR 8547 (2030/2035)** and **NSA CNSA 2.0 (2027/2031)** readiness gates.

## Core Mechanics & Mental Model

### 1. Navigating the Dual Mandate Clocks: NIST IR 8547 vs. NSA CNSA 2.0

Whether you deploy commercial enterprise AI platforms or regulated critical/national-security systems, two hard external timelines define every architectural milestone:

| Standard / Policy Body | Applicability | Immediate Milestones (`2025–2027`) | Phase-Out & Hard Cutoffs (`2030–2035`) | Core Cryptographic Targets |
| --- | --- | --- | --- | --- |
| **NIST IR 8547 (Final, Oct 2026)** + OMB M-26-15 | Commercial standards & U.S. federal civilian infrastructure | Begin CBOM discovery, deploy hybrid TLS/KEM immediately for high-value data | **2030:** `RSA`, `ECDSA`, `EdDSA`, `DH`, `ECDH` *deprecated across all key sizes*. **2035:** Strictly *disallowed*. | `ML-KEM` (`FIPS 203`), `ML-DSA` (`FIPS 204`), `SLH-DSA` (`FIPS 205`), `LMS`/`XMSS`, upcoming `HQC` / `FN-DSA`, `AES >= 128b` |
| **NSA CNSA 2.0 (`CNSSP 15`)** | National Security Systems (`NSS`) & defense supply chain | **Jan 1, 2027:** New acquisitions must support CNSA 2.0; firmware & software signing transition already active | **Dec 31, 2030:** Phase out non-CNSA-2.0 equipment. **Dec 31, 2031:** Strictly mandatory across NSS. | **`AES-256`**, **`SHA-384/512`**, **`ML-KEM-1024`**, **`ML-DSA-87`**, **`LMS/XMSS`** |

Notice one critical rule highlighted in **NIST IR 8547**: **hybrid key exchange (`X25519 + ML-KEM-768`) is explicitly compliant**, provided at least one component matches approved post-quantum standards cleanly! Even better, hybrid KDF combiners ensure security holds even if *either* classical ECDH is broken by a CRQC *or* an early lattice implementation exhibits unforeseen weaknesses.

### 2. Building an Automated Cryptographic Bill of Materials (`CBOM`) Across AI Clusters

You cannot migrate keys you cannot see. Every serious PQC transition begins by constructing a live, machine-readable **Cryptographic Bill of Materials (`CBOM`, CycloneDX CBOM format)** spanning four layers that static source greps routinely miss:

1. **External & Internal Edge Termination:** Public inference load balancers, API gateways, ingress reverse proxies (Envoy, Nginx, Cloudflare edge), and service-mesh mTLS certificates (`Istio`/`Linkerd`/`SPIRE`).
2. **Inter-Cluster Training & Data Movement Fabric:** High-bandwidth weight sync (`NCCL`/InfiniBand/RoCEv2 IPsec tunnels), object-storage pre-signed URLs, vector database replication links, and internal gRPC control planes connecting orchestrators to tool execution sandboxes.
3. **Host Crypto & Runtime Dependencies:** Embedded `OpenSSL` versions (`OpenSSL 3.5+` natively integrates `FIPS 203/204/205`), `BoringSSL`, Go `crypto/tls`, Python `cryptography`/Rust `ring`, container CA trust stores, and third-party vendor SDKs holding hard-coded RSA pinning.
4. **Immutable Roots & Enclaves:** HSMs holding root keys (`PKCS#11`), KMS Key-Wrapping Keys (`KEKs`), GPU TEE boot ROM anchors, and long-lived CI artifact signing roots (`Cosign` / `MBOM`).

### 3. Production Reality of Hybrid TLS (`X25519MLKEM768`): Latency, MTU & Middleboxes

Turning on `X25519MLKEM768` across Chrome, BoringSSL, OpenSSL 3.5+, Go 1.24+, and Nginx/Envoy exposes real network engineering gotchas that must be staged before flipping 100% production flags:

```text
Legacy X25519 TLS 1.3 ClientHello:     ~250–350 bytes (fits comfortably in 1 TCP/1500B packet)
X25519MLKEM768 ClientHello KeyShare:   +1,216 bytes -> total ClientHello ~1,500–1,850 bytes!
                                         │
                                         ├─► Spans 2 TCP segments instead of 1!
                                         └─► Triggers buggy legacy WAF / DPI firewalls ("Middlebox Ossification")
                                             that hang if TLS ClientHello crosses 1 packet or 1,500 B!
```

Engineering safeguards for zero-outage rollout:
- **Canary Middlebox Stress-Testing:** Probe every enterprise proxy, corporate VPN DPI appliance, and GPU-cloud ingress firewall with `X25519MLKEM768` synthetic ClientHello sweeps before production activation—catching silent TCP stalls caused by naive stateful packet inspectors assuming ClientHello always lands in segment #1.
- **Keep Certificate Chains Compact Near-Term:** Mixing massive `ML-DSA` certificate chains *and* `X25519MLKEM768` key shares on un-tuned mobile networks can inflate TLS handshakes from `< 2 KB` to `10–15 KB` (multiple round-trip congestion-window expansions). **Deploy `X25519MLKEM768` key exchange FIRST** across external ingress (`+1.2 KB` stops HNDL immediately with `< 1 ms` CPU cost!) while rolling `ML-DSA` certificates systematically across internal service meshes, APIs, and artifact signing where control over both client & server eliminates external CA/Browser ecosystem lag.

### 4. Engineering True Crypto-Agility Without Weakening Security

Why did migrating off SHA-1 and RSA-2048 take decades? Because application engineers hard-coded raw algorithm assumptions (`RSAKey.export_pkcs8()`, fixed `64`-byte signature column schemas in SQL, rigid `X25519` 32-byte key buffers) deep inside business logic!

Real **Crypto-Agility** adheres to five clean abstraction boundaries:
1. **Algorithm-Independent Envelope Schemas:** Versioned wire envelopes carry explicit `(algorithm_id, key_version, key_id)` metadata headers alongside dynamically sized signature/ciphertext blobs (`varbytes` in SQL/Protobuf, never `CHAR(64)`!).
2. **Intent-Based Policy APIs (`kms.seal(purpose="model_weights_sl4")`), Never Hard-Coded Cipher Strings:** Applications request security guarantees (`confidentiality_10yr`, `cnsa2_signing`) backed by centralized KMS policy profiles so upgrading from `ML-KEM-768` to `ML-KEM-1024` or swapping in `HQC` requires a KMS policy flip and key rotation, zero application rewrites!
3. **Clean Downgrade-Attack Resistance:** Crypto-agility *creates* catastrophic rollback vulnerabilities if poorly designed! Protocol negotiation (TLS supported-groups, KMS envelope headers) MUST bind negotiated suite identifiers strictly inside the signed handshake transcript / authenticated AAD (`associated_data`) so active network attackers cannot force two PQC-capable peers back down onto weak legacy RSA (`FREAK`/`Logjam`-style downgrade)!
4. **Zero-Downtime Dual-Signing Key Rotation:** Production registries rotate smoothly across `Active Signer v2 (ML-DSA)` while verifying `{v1 (ECDSA legacy), v2 (ML-DSA)}` during calibrated overlap windows before cleanly retiring `v1`.

## Frontier & Futuristic Horizon (2026–2035)

- **Zero-Trust AI Inference Meshes Running Native CNSA 2.0:** Between 2027 and 2031, cloud GPU fabrics migrate internal mTLS, weight envelope DEKs, hardware attestation roots, and KMS clusters to native `AES-256-GCM` + `SHA-384` + `ML-KEM-1024` + `ML-DSA-87`, eliminating hybrid transition wrappers once endpoint interoperability stabilizes.
- **Automated CBOM & Remediation Agents:** Just as defensive CRS bots patch memory bugs (Module 4), automated cryptographic inventory bots parse ASTs across multi-repo fleets, flag non-compliant `RSA`/`ECDSA` imports, verify OpenSSL provider support, open typed crypto-agile refactoring PRs, and prove downgrade resistance via automated fuzzing.
- **Quantum-Safe Inter-Lab Treaty & Compute Audit Logs:** International verification channels connecting compute clusters and frontier model registries ([Day 93](../../curriculum/phase-10-safety-cases-governance-and-capstone/day-093.md)) require sovereign-grade multi-decade tamper resistance grounded in `SLH-DSA` / `ML-DSA-87` transparency roots so no state intelligence agency can repudiate past training compute logs.

## Actionable Drill (45 Minutes)

**Goal:** Build an operational **CBOM Schema + Rollout Sequencing Plan** balancing HNDL urgency, packet budgets, and downgrade protection for an AI startup.

1. **Sequence a 3-Wave Migration Roadmap (15 min):**
   - You inherit a production RAG + Coding-Agent platform with: (A) Nginx external TLS (`X25519 + ECDSA P-256`), (B) Cloud KMS encrypting terabyte model weights + Postgres patient embeddings with RSA-2048 OAEP envelopes, (C) 40 internal Python microservices talking mTLS over Istio, and (D) GPU TEE boot attestation firmware locked by vendor ECDSA ROM keys.
   - Sequence Waves 1 (`0–3 mo`), 2 (`3–12 mo`), and 3 (`12–36 mo`) explicitly justifying why **B (`HNDL` rest wraps) + A (`X25519MLKEM768` ingress)** outrun **C (`ML-DSA` cert rollover)** and **D (silicon refresh cycle)**.
2. **Audit Envelope & Database Schema Agility (15 min):**
   - Identify 4 brittle places where changing a `64 B` ECDSA signature to a `3,309 B` `ML-DSA-65` signature or `7,856 B` `SLH-DSA` root crashes legacy AI apps (e.g., JWT token cookies hitting 4 KB HTTP header limits, fixed `VARCHAR(128)` database columns, UDP handshake packet limits, HSM memory slots). Propose one clean architectural fix per bottleneck.
3. **Specify Hybrid KDF & Downgrade Protection (15 min):**
   - Inspect [`hybrid_combine_secrets` inside `labs/bonus_ai_cyber_pqc/sim.py`](../../labs/bonus_ai_cyber_pqc/sim.py). Why does domain-separating `context = b"TLS13-X25519MLKEM768"` plus length-prefixing both shared secrets (`len(ss) || ss`) inside `SHA3-256` defeat length-extension ambiguities AND bind the exact protocol identity into derived session keys?

**Acceptance Criteria:** Your sequencing plan cuts HNDL exposure first without overflowing HTTP header or middlebox MTU limits, and proves zero downgrade paths exist during hybrid dual-rollout.

## Research Taste & Open Problems

**Open Problem 1 (Post-Quantum Authentication in Ultra-Constrained Latency Paths & Stateless Tokens):** HTTP Bearer/JWT tokens signed per request balloon from ~200 bytes (`Ed25519`) to >3.5 KB (`ML-DSA-65`), blowing browser cookie (`4 KB`) and API header ceilings on microservice meshes that forward user tokens across 8 hops! Should ecosystems replace signed bearer JWTs entirely with opaque short-lived session references resolved locally, or compress authorization via symmetric `AES-256-GCM` / `HMAC-SHA384` internally paired with `ML-DSA` exclusively at federation boundaries?

**Open Problem 2 (Auditing Vendor Black-Box SaaS Cryptographic Agility):** Enterprise AI pipelines depend on dozens of closed-source vector stores, MCP SaaS tools, and observability endpoints. How can automated security telemetry test and verify claimed server-side PQC support end-to-end without trusting unverified marketing dashboards?

**Cargo-Cult Trap to Avoid:** Checking a vendor slide saying *"PQC Ready!"* without verifying which exact hybrid named group (`X25519MLKEM768` draft vs. finalized NIST FIPS 203 `ML-KEM`) runs on live wire captures, or enabling `ML-KEM` key exchange while leaving symmetric session cipher selection allowing weak export/RSA fallback suites.

**1-Week Minimal Experiment:** Using Python/OpenSSL 3.5+ (`openssl version && openssl list -kem-algorithms -signature-algorithms` inside a fresh Linux container), run a local localhost TLS 1.3 handshake enforcing `-groups X25519MLKEM768`, capture total handshake byte counts vs. bare `X25519`, and parse the server `ClientHello` / `ServerHello` key-share wire size empirically.

## Primary Reading & Artifacts

- **NIST IR 8547 (October 27, 2026)**, *Transition to Post-Quantum Cryptography Standards* — Deprecation (`2030`) & disallowance (`2035`) mandates and hybrid approval criteria.
- **NSA `CNSA 2.0` / `CNSSP 15` Guidance**, *Commercial National Security Algorithm Suite 2.0 Timeline* — Sovereign acquisition (`2027`), phase-out (`2030`), and full mandatory (`2031`) requirements.
- **IETF `draft-ietf-tls-ecdhe-mlkem` / `X25519MLKEM768` & Open Quantum Safe (`liboqs`)** — Production hybrid TLS 1.3 engineering specifications and interoperability benchmarks.
- **Next Module:** [Module 10: Special Module Capstone Lab — Pure-Python LWE/ML-KEM, Post-Quantum Merkle Provenance & HNDL/Cyber Risk Arena →](./lesson-10-capstone-lab-ai-cyber-pqc-arena.md)

[← Module 8](./lesson-08-post-quantum-signatures-ml-dsa-slh-dsa-provenance.md) | [Module Overview](./README.md) | [Module 10 →](./lesson-10-capstone-lab-ai-cyber-pqc-arena.md)
