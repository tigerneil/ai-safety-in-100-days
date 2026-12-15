# Module 3: Model-Weight Exfiltration Defense (SL1–SL5), Confidential GPU Compute (TEEs) & ML Provenance

> **Special Module:** AI Cybersecurity & Post-Quantum Cryptography | **Lesson 3 of 10** | **Estimated Time:** 60–90 min | **Tracks:** AI Cyber & PQC, Governance | **Prerequisites:** [Module 1](./lesson-01-ai-cyber-threat-landscape.md), [Day 48](../../curriculum/phase-05-adversarial-robustness-and-agent-security/day-048.md), [Day 88](../../curriculum/phase-09-futuristic-alignment-and-automated-research/day-088.md)

## The Sharp Thesis

Behavioral safety alignments, API usage filters, and server-side AI Control monitors all vanish instantly if an adversary copies raw frontier model weights onto unmanaged hardware. Unlike safeguarding a 50 KB private signing key inside a hardware security module (HSM), defending **terabyte-scale neural weights** requires holding high-bandwidth tensors decrypted inside thousands of distributed GPUs during active training and inference while simultaneously preventing compromised OS kernels, rogue admins, network sniffers, and speculative-execution attackers from reading a single weight shard. Closing that gap demands unifying **RAND SL3–SL5 weight isolation**, **Confidential GPU Computing (TEEs)**, and **cryptographic Model Bills of Materials (MBOMs)**.

## Core Mechanics & Mental Model

### 1. Why Model-Weight Exfiltration Breaks Every SaaS Control

When a model runs solely behind a hardened API, operators enforce rate limits, monitor dangerous capability queries, patch newly discovered safety bypasses, and attach audit logging. If raw weights (e.g., `safetensors` checkpoints or distilled student weights) leak:
- **Zero-cost fine-tuning strips safety:** As [Day 49](../../curriculum/phase-05-adversarial-robustness-and-agent-security/day-049.md) documents, even 50 benign or adversarial gradient steps shatter shallow refusal policies within minutes on commodity hardware.
- **Unrestricted elicitation & scaffold attachment:** Attackers wire raw weights into autonomous cyber or bio harnesses with unlimited `Best-of-K` sampling.
- **Cryptographic urgency (`HNDL`):** Moving 140 GB–2 TB weight blobs between pretraining sites and regional inference data centers over long-haul fiber makes them prime targets for bulk optical interception—directly linking weight protection to **post-quantum key encapsulation** (Modules 6–7).

### 2. Engineering RAND Security Levels SL3 through SL5

Translating RAND's weight-security tiers into concrete cloud & bare-metal infrastructure yields clear architectural invariants:

| Layer | Target Controls for `SL3`–`SL4` | Escalated Controls for `SL5` (State-Actor Insider/Hardware Threat) |
| --- | --- | --- |
| **Access & Identity Plane** | Hardware FIDO2 phishing-resistant MFA; zero standing root; multi-party quorum approvals (`k-of-n`) for raw checkpoint exports | Hardware-isolated break-glass consoles; mandatory insider behavioral & egress anomaly quarantine |
| **Weight Rest & Transit** | Envelope encryption (`AES-256-GCM`) via KMS/HSM; split weight shards across non-colocated enclaves; strict TLS mTLS | **Hybrid PQC (`X25519MLKEM768`) transit encryption** blocking HNDL capture; strict deterministic tensor-only storage formats |
| **Runtime Compute** | Dedicated single-tenant inference nodes; disabled host `ptrace`/`ssh`/core dumps; strict egress allowlisting (`weights -> outputs only`) | **Confidential GPU TEEs** (host OS and hypervisor treated as untrusted attackers); encrypted PCIe bounce buffers |
| **Bandwidth Throttling** | Asymmetric API gating (inference nodes allowed high-rate network egress ONLY for bounded token streams, NOT raw tensor dumps) | Physical/NIC hardware rate-capping + deterministic egress inspection verifying only verified token schemas exit enclave |

Notice the crucial structural insight around **egress bandwidth math**: exfiltrating a **140 GB FP8** checkpoint over an open `10 Gbps` NIC finishes in ~112 seconds if a compromised host gets arbitrary outbound TCP. Conversely, enforcing strict protocol-aware egress proxies that only permit compact signed token streams (`< 50 KB/s` per user stream) alongside disabled debug endpoints stretches raw weight extraction via inference outputs or side channels toward infeasibility.

### 3. Confidential GPU Computing (Hardware TEEs) Inside AI Clusters

Modern accelerators (NVIDIA Hopper/Blackwell Confidential Computing paired with AMD SEV-SNP or Intel TDX host CPUs) close the classic cloud hypervisor hole: *what if a compromised host admin or cloud provider kernel tries reading GPU VRAM or snooping the PCIe bus?*

```text
Remote Attester / Verifier
   │ (Verifies signed hardware measurement + FW version via PQC/HSM root)
   ▼
┌──────────────────────────────────────────────────────────┐
│ Host CPU Confidential VM (AMD SEV-SNP / Intel TDX)       │
│  ├─ Untrusted Hypervisor CANNOT read encrypted guest RAM │
│  └─ Attested Driver + KEX negotiates PCIe Bounce Keys    │
└─────────────────────────┬────────────────────────────────┘
                          │ AES-GCM Encrypted PCIe DMA / NVLink
┌─────────────────────────▼────────────────────────────────┐
│ Confidential GPU TEE (On-Die Root of Trust)              │
│  ├─ Weights decrypted strictly inside on-die GPU memory  │
│  ├─ Weights cleared cleanly upon context teardown        │
│  └─ Outputs signed/attested before crossing enclave wall │
└──────────────────────────────────────────────────────────┘
```

Under Confidential GPU execution, **the Model Key Server refuses to release decryption keys (`DEKs`) unless the client presents a fresh hardware attestation quote** proving exact firmware patch levels, microcode digests, verified container images, and active firewall isolation—connecting weight protection directly to **Hardware-Enabled Governance (`FlexHEG`)** on [Day 88](../../curriculum/phase-09-futuristic-alignment-and-automated-research/day-088.md).

### 4. End-to-End ML Supply-Chain Provenance (SLSA & MBOMs)

Security runs in both directions: defending weights from leaking *out* AND defending training/serving containers from poisoned dependencies sneaking *in*. Adopting **SLSA (Supply-chain Levels for Software Artifacts)** for ML requires three signed cryptographic manifests bundled before deployment:
1. **SBOM (Software Bill of Materials):** Exact pinned digests of CUDA kernels, PyTorch/vLLM wheels, tokenizers, and container layers.
2. **DBOM (Data Bill of Materials):** Merkle roots over pretraining and fine-tuning corpora validating no poisoned shards or unlicensed splits bypassed intake curation.
3. **MBOM (Model Bill of Materials):** Signed provenance linking final `safetensors` hashes cleanly to training run receipts, hardware attestation quotes, red-team eval reports, and MCP tool permissions (simulated directly in Engine 2 of `labs/bonus_ai_cyber_pqc/`!).

**Crucial binary format hygiene:** Never deserialize legacy Python `pickle` or `.pt` model files across untrusted or shared registries (`SL1` failure mode!); `pickle` executes arbitrary bytecode during `torch.load()`. Standardize strictly on flat tensor-metadata containers (`safetensors`) validated by cryptographic signatures prior to memory mapping.

## Frontier & Futuristic Horizon (2026–2035)

Between 2026 and 2035, confidential compute and hardware-rooted AI provenance mature into mandatory regulatory and enterprise baselines:

- **Confidential Multi-Node Training Fabrics:** Expanding TEE protection from single inference GPUs across **thousands of NVLink/InfiniBand HBM links** via line-rate inline symmetric hardware encryption (`AES-256-GCM`) with zero-copy overhead.
- **Oblivious Inference & Verifiable Receipts:** Regulated healthcare, defense, and sovereign workloads demand cryptographic proof *both* that user queries never touched persistent provider logs *and* that outputs genuinely came from the safety-evaluated model digest rather than a cheaper silent shadow substitute.
- **CNSA 2.0 Hardware Firmware Roots:** Silicon vendors and labs migrate hardware attestation signing keys off classical ECDSA-P384 onto **LMS/XMSS (NIST SP 800-208)** and **ML-DSA / SLH-DSA** inside immutable GPU ROM boot stages so device attestation chains stay tamper-proof through 2040+.

## Actionable Drill (45 Minutes)

**Goal:** Design a complete **`SL4` Weight-Release & Attestation Policy** plus a **Model Bill of Materials (`MBOM`)** gate for an inference cluster.

1. **Map Confidential Compute Attestation Claims (15 min):**
   - List the **5 exact measurements** the Model KMS must check inside a GPU/CPU TEE attestation quote before releasing the weight decryption key (`DEK`), explaining what attack slips through if each measurement is omitted (e.g., stale GPU firmware CVE, debug kernel flags enabled, wrong container hash).
2. **Design Egress Bandwidth & Debugging Lockdowns (15 min):**
   - Suppose an adversary gains unprivileged shell access inside an inference worker container via a library bug (`ASI05`). List 4 host/network controls ensuring they still cannot exfiltrate weights over HTTP, DNS, shared `/tmp`, or CUDA memory dumps.
3. **Audit a Model Bill of Materials (`MBOM`) Schema (15 min):**
   - Draft a compact canonical JSON MBOM containing `model_id`, `weights_sha3_256`, `sbom_digest`, `dbom_root`, `tee_measurement`, and `allowed_mcp_tools`. Contrast verifying that digest under legacy `pickle` + RSA-2048 vs. `safetensors` + post-quantum **ML-DSA / Merkle SHA3-256** (anticipating Module 8).

**Acceptance Criteria:** Your design prevents both *plaintext weight reads by compromised cloud admins* and *unsigned checkpoint swaps inside CI/CD*, without relying on security-through-obscurity.

## Research Taste & Open Problems

**Open Problem 1 (Side Channels Across Shared Multi-Tenant GPU Enclaves):** Even inside hardware TEEs, shared LLC caches, memory controller timing, NVLink congestion, and power telemetry leak subtle side-channel signals. When are deterministic latency/bandwidth budgets enough to share GPUs vs. requiring physically isolated single-tenant hardware (`SL5`)?

**Open Problem 2 (Fast Verification of Multi-Terabyte Checkpoint Hashing):** Computing Merkle trees or cryptographic hashes over 2 TB checkpoints on startup delays inference autoscaling latency. What tree-structured incremental streaming verifiers (`BLAKE3` / chunked SHA3 Merkle verification on page-fault demand) guarantee zero tampering without delaying cold boots?

**Cargo-Cult Trap to Avoid:** Encrypting S3 buckets with default cloud KMS while giving 40 developer laptops persistent AWS IAM download permissions, leaving weights unencrypted inside plain host RAM/VRAM, and loading community LoRAs via `torch.load(..., weights_only=False)`.

**1-Week Minimal Experiment:** Build a pure-Python streaming chunked SHA3-256 Merkle verifier for simulated 64 MB weight chunks (`1 MB` leaves). Verify a 1-byte bit flip in chunk 37 triggers instant verification failure while streaming valid chunks sequentially in sub-10 ms overhead.

## Primary Reading & Artifacts

- **Nevo et al., RAND Corporation (2024)**, *Securing AI Model Weights: Preventing Theft and Misuse of Frontier Models* — Quantitative engineering benchmark across `SL1`–`SL5` weight security tiers.
- **NVIDIA & Confidential Computing Consortium (2024–2026)**, *Confidential Computing on Hopper/Blackwell Architecture Whitepapers* — Hardware root-of-trust, encrypted PCIe bounce buffers, and remote GPU attestation flows.
- **OpenSSF / SLSA Framework & NIST SP 800-208**, *Supply-chain Levels for Software Artifacts* and *Recommendation for Stateful Hash-Based Signature Schemes*.
- **Companion Lab:** Engine 2 (`labs/bonus_ai_cyber_pqc/sim.py`) simulates SHA3-256 post-quantum signing and bit-level tamper rejection on canonical JSON MBOM artifacts.

[← Module 2](./lesson-02-securing-mcp-tools-and-agent-protocols.md) | [Module Overview](./README.md) | [Module 4 →](./lesson-04-autonomous-cyber-defense-and-soc-engineering.md)
