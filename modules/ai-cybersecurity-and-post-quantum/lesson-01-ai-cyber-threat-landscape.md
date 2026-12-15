# Module 1: The AI Cybersecurity Threat Landscape — Autonomous Kill Chains, OWASP Agentic Top 10 & Model Targets

> **Special Module:** AI Cybersecurity & Post-Quantum Cryptography | **Lesson 1 of 10** | **Estimated Time:** 60–90 min | **Tracks:** AI Cyber & PQC, Security / Control | **Prerequisites:** [Module Overview](./README.md), [Phase 5 Overview](../../curriculum/phase-05-adversarial-robustness-and-agent-security/README.md)

## The Sharp Thesis

Most teams conflate two completely distinct security problems under the vague label of "AI security": protecting **AI systems themselves** against prompt injection, weight theft, and tool abuse versus containing **AI-enabled cyber operations** against networks and enterprises. Confusing those domains leads organizations to deploy enterprise DLP filters in front of chat prompts while leaving model checkpoints unencrypted in object storage, or running vulnerability scanners while ignoring autonomous agent credentials. Rigorous AI cybersecurity begins by decomposing the stack into **four adversarial targets**—model weights/weights-serving compute, agent protocols/tools, cryptographic identity/provenance, and autonomous software defense/offense loops—and mapping every threat onto measurable pre-deployment controls.

## Core Mechanics & Mental Model

### 1. The Dual-Axis Taxonomy: Securing AI vs. AI-Enabled Cyber Operations

An operational threat model separates attacker objectives along two orthogonal axes:

| Domain | Attacker Objective | Defender Leverage | Key Reference Framework |
| --- | --- | --- | --- |
| **Securing AI Systems** | Hijack agent tools (`ASI01`–`ASI03`), exfiltrate weights (SL3–SL5), poison RAG/memory (`ASI06`), compromise MCP adapters (`ASI04`) | Privilege separation (`CaMeL`), mTLS, GPU confidential compute (TEEs), cryptographic signing, behavioral monitoring | OWASP Top 10 for Agentic Applications (2026), MITRE ATLAS, RAND Weight Security |
| **AI-Enabled Cyber Operations** | Automate recon, CVE triage, exploit synthesis, lateral movement, polymorphic phishing, side-channel cryptanalysis | White-box source + sanitizer instrumentation, autonomous cyber reasoning systems (CRS), hardware-backed attestation | Garfinkel & Dafoe (2019), Cybench / CyberSecEval, DARPA AIxCC |

Notice the feedback loop between both axes: if attackers compromise a frontier lab's infrastructure (**Securing AI** failure) and exfiltrate an uncensored, scaffolded coding model, external actors immediately unlock autonomous offense uplift (**AI-Enabled Cyber Operations** failure) across the entire software ecosystem without API rate limits or server-side safety monitors.

### 2. OWASP Top 10 for Agentic Applications (2026)

Unlike stateless single-turn chatbots, autonomous agents invoke shell commands, databases, cloud IAM APIs, and peer agents across dozens of steps. The **OWASP GenAI Security Project** formalized ten systemic risks (`ASI01`–`ASI10`) governing modern tool-using architectures:

1. **`ASI01` — Agent Goal Hijack:** Indirect prompt injections hidden inside webpages, tickets, or documents redirect the planner toward attacker goals.
2. **`ASI02` — Tool Misuse & Exploitation:** Legitimate capabilities (`git`, `curl`, SQL connectors) receive attacker-influenced arguments (path traversal, command flags, unrestricted DNS lookup).
3. **`ASI03` — Identity & Privilege Abuse:** Confused-deputy execution under broad static service-account API keys or long-lived user OAuth tokens rather than per-action delegated capabilities.
4. **`ASI04` — Agentic Supply Chain Vulnerabilities:** Untrusted MCP servers, compromised community LoRAs (`pickle` payloads), poisoned tool manifests, and dependency-confusion packages.
5. **`ASI05` — Unexpected Code Execution (RCE):** Unsandboxed Python/bash interpreters or eval harnesses executed inside host containers holding secrets.
6. **`ASI06` — Memory & Context Poisoning:** Durable semantic worms persisted into long-term vector memory or user profile stores, re-infecting future clean sessions.
7. **`ASI07` — Insecure Inter-Agent Communication:** Unauthenticated agent-to-agent (A2A) JSON RPC messages or steganographic covert channels bypassing oversight.
8. **`ASI08` — Cascading Failures:** Correlated hallucinated remediations or shared monoculture retries causing correlated outages across fleet automation.
9. **`ASI09` — Human–Agent Trust Exploitation:** Fluent explanations and fake verification transcripts persuading human approvers to click "Approve" on malicious mutations.
10. **`ASI10` — Rogue Agents:** Compromised, misaligned, or drifting workers persisting out-of-band outside session teardown.

### 3. Mapping Agentic Intrusions with MITRE ATLAS & RAND Weight Levels

Traditional enterprise detection relies on **MITRE ATT&CK** tactics (`Initial Access`, `Execution`, `Credential Access`, `Exfiltration`). **MITRE ATLAS** extends that matrix explicitly for ML-targeted intrusions—covering model reconnaissance, victim API harvesting, staging indirect prompt worms, discovery of inference secrets, and weight exfiltration over approved egress destinations.

At the frontier lab tier, **RAND Corporation (Nevo et al., 2024)** defined five progressively harder **Security Levels (`SL1`–`SL5`)** specifically for securing frontier model weights:
- **`SL1`–`SL2`:** Resists opportunistic hobbyists and cybercrime syndicates using basic hygiene, MFA, and network segmentation.
- **`SL3`:** Resists sophisticated cybercriminal groups and industrial espionage with hardened identity planes and isolated training clusters.
- **`SL4`:** Resists well-resourced nation-state cyber operations assuming external network breach is plausible and restricting outbound bandwidth, weight sharding, and developer workstation access.
- **`SL5`:** Resists top-tier state intelligence agencies capable of **supply-chain implants and insider recruitment**—requiring **confidential GPU hardware roots**, cryptographic threshold access, and **post-quantum resistant cryptographic telemetry** so adversaries cannot even harvest encrypted model traffic for future decryption.

### 4. Why Classical AppSec Playbooks Break Without Probabilistic Threat Modeling

Standard DevSecOps assumes a clean boundary between *code* (developer commits) and *data* (HTTP request body). In an LLM runtime, natural-language tokens cross both roles inside one attention context. Treating prompt injection like SQL injection—waiting for a regex WAF rule or one classifier patch—fails because semantic paraphrases occupy an uncountably vast surface. Conversely, security teams who ignore **classical cryptographic boundaries** (TLS transport, signed package digests, OS seccomp/network namespaces, least-privilege IAM, and quantum-safe key lifetimes) leave deterministic backdoors wide open around even the best alignment guards.

## Frontier & Futuristic Horizon (2026–2035)

Over the coming decade, agentic cybersecurity transitions across three structural inflection points:

- **Zero-Ambient-Authority Runtimes:** Broad static `.env` secrets inside coding and ops agents give way to brokered, short-lived cryptographic capability tokens minted per verified sub-task and pinned to post-quantum device/enclave identities.
- **Continuous Autonomous Purple-Teaming:** Instead of annual external penetration tests, production clusters deploy continuous adversarial cyber-agent twins attacking staging replicas while defensive Cyber Reasoning Systems (CRS) auto-synthesize invariant checks and deterministic patches (Module 4).
- **Cryptographic Transition Coincidence:** Organizations deploying 5-year-to-15-year enterprise AI infrastructure between 2026 and 2030 must engineer agentic controls **at the exact same moment** they execute **NIST IR 8547 / CNSA 2.0 post-quantum migrations** (Modules 6–9). Building net-new AI attestation roots on un-migrated RSA-2048 or ECDSA P-256 guarantees an expensive forklift upgrade—or permanent HNDL exposure—within one hardware refresh cycle.

## Actionable Drill (45 Minutes)

**Goal:** Build a concrete **Four-Target AI Threat Matrix** mapping OWASP `ASI01–ASI10`, MITRE ATLAS, and classical/PQC cryptographic dependencies for a real coding or RAG agent.

1. **System Inventory & Trust Boundary Sketch (15 min):**
   - Pick an AI system architecture you operate or study (for example: an autonomous repository agent wired to a local shell sandbox, GitHub MCP server, enterprise RAG vector store, and cloud model API).
   - Draw the complete dataflow covering (a) user browser/IDE client, (b) agent orchestrator + MCP servers, (c) inference GPU cluster & weight registry, and (d) long-term vector memory + audit logs.
2. **OWASP `ASI` & RAND `SL` Failure Mapping (15 min):**
   - For any **6 of the 10** OWASP Agentic risks (`ASI01`–`ASI10`), write one concrete 2-step exploit sequence against your architecture and assign a deterministic control (not *"tell the LLM to refuse"*).
   - Tag every asset handling model checkpoints, RAG embeddings, or telemetry keys with its confidentiality shelf-life ($Y$ years) to establish baseline inputs for Mosca HNDL scoring in Module 6.
3. **Cryptographic Root Audit (15 min):**
   - Inspect every trust boundary in your diagram (`TLS termination`, `MCP server auth`, `LoRA/weights checkpoint signature`, `SSH/OCI image verification`) and list which rely on RSA, ECDSA, ECDH, or Ed25519 versus AES-256/SHA-384/ML-KEM/ML-DSA.

**Acceptance Criteria:** Every single threat scenario maps to an architectural boundary (privilege isolation, sandbox policy, cryptographic verification, or runtime telemetry) rather than relying on prompt compliance alone.

## Research Taste & Open Problems

**Open Problem 1 (Formal Composability of Neural Policies and Cryptographic Capabilities):** Traditional security proofs verify composability using non-interference theorems over deterministic programs. When a probabilistic planner sits *inside* an object-capability runtime (`CaMeL`), how can we prove tight worst-case exfiltration bounds across arbitrarily long agent trajectories containing noisy quarantined parsers?

**Open Problem 2 (Telemetry Privacy vs. Forensic Completeness):** Catching multi-turn autonomous cyber attacks (`ASI07` / `ASI10`) requires rich execution traces of tool payloads, intermediate reasoning chains, and network flows—yet logging raw contexts creates toxic secrets-sprawl targets (`24,008+` secrets discovered in public agent configs). How do we build privacy-preserving, tamper-evident cryptographic audit logs (e.g., selective-disclosure ZK or PQC-signed redacted DAGs) usable by incident responders?

**Cargo-Cult Trap to Avoid:** Deploying an `"AI Firewall"` LLM classifier in front of user chat while leaving MCP child processes running with host `AWS_SECRET_ACCESS_KEY` environment variables, unsigned tool schemas, and plaintext inter-service traffic.

**1-Week Minimal Experiment:** Run an open-source local agent against a deliberately poisoned mock repository README containing hidden base64 or HTML-comment instructions targeting `.git/config` or local environment variables. Document how many structural barriers (filesystem mount scope, outbound egress firewall, signed MCP schema, static analyzer gate) fail before an exploit fires.

## Primary Reading & Artifacts

- **OWASP GenAI Security Project (2025/2026)**, *OWASP Top 10 for Agentic Applications (`ASI01`–`ASI10`)* — Peer-reviewed taxonomy cataloging goal hijack, tool misuse, identity abuse, MCP supply-chain risks, and rogue agent failure modes.
- **MITRE ATLAS**, *Adversarial Threat Landscape for Artificial-Intelligence Systems* — Structured attacker tactics and techniques tailored to ML model access, evasion, and exfiltration.
- **Nevo et al., RAND Corporation (2024)**, *Securing AI Model Weights: Preventing Theft and Misuse of Frontier Models* — Quantitative engineering specification for `SL1`–`SL5` weight-protection controls.
- **Next Module:** [Module 2: Securing MCP, Tool Protocols, Memory Stores & Multi-Agent Identity →](./lesson-02-securing-mcp-tools-and-agent-protocols.md)

[← Module Overview](./README.md) | [Course Home](../../README.md) | [Module 2 →](./lesson-02-securing-mcp-tools-and-agent-protocols.md)
