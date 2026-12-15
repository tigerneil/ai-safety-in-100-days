# Special Extension Module: AI Cybersecurity & Post-Quantum Cryptography (Modules 1–10)

> **Core Question:** *How do you secure autonomous AI agents, frontier model weights, and tool protocols against machine-speed cyber exploitation—and migrate those cryptographic roots to post-quantum security before Harvest-Now-Decrypt-Later adversaries or Cryptographically Relevant Quantum Computers shatter classical trust?*

---

## Why This Special Extension Exists

Traditional AI safety courses often stop at alignment inside a single chat session, while traditional cryptography primers ignore how autonomous tool-calling agents, multi-terabyte weight checkpoints, GPU TEEs, and multi-agent software pipelines actually fail in production. Yet by 2026–2035, **AI cybersecurity** and **post-quantum cryptography (PQC)** are two halves of the exact same integrity problem:

1. **Part I — AI Cybersecurity (`M01–M05`):** Autonomous agents connected via Model Context Protocol (MCP) servers, OAuth delegates, long-lived RAG memory, and cloud GPU fabric create brand-new confused-deputy, tool-poisoning, weight-exfiltration, and deep-learning side-channel attack surfaces. You cannot "prompt-engineer" your way out of an unauthenticated MCP server or a memory-corrupted CI pipeline—and conversely, well-architected cyber reasoning systems (CRS) can shift software defense decisively back toward defenders.
2. **Part II — Post-Quantum Cryptography & Quantum-Safe AI (`M06–M10`):** NIST finalized its first three PQC standards in August 2024 (**FIPS 203 ML-KEM**, **FIPS 204 ML-DSA**, **FIPS 205 SLH-DSA**) and locked in **NIST IR 8547 (October 2026)** deprecating all classical RSA, DH, ECDH, ECDSA, and EdDSA key sizes after 2030 and disallowing them after 2035, running alongside NSA's **CNSA 2.0** firmware and transport mandates. Frontier weights, proprietary clinical/enterprise RAG corpora, GPU attestation roots, C2PA provenance signatures, and signed safety governance logs have multi-decade confidentiality or verification horizons—meaning **Harvest-Now-Decrypt-Later (HNDL)** attacks are an operational risk *today*.

Across **10 deep technical modules (`M01–M10`)** and the pure-Python 3.12 simulation suite in [`labs/bonus_ai_cyber_pqc/`](../../labs/bonus_ai_cyber_pqc/README.md), you will bridge classical protocol security, frontier AI defense, lattice and hash-based post-quantum mathematics, and production migration engineering.

---

## Special Module Curriculum Map

### Part I: AI Cybersecurity Engineering (`M01–M05`)

| Lesson | Title | Core Focus | Primary Track |
| :--- | :--- | :--- | :--- |
| **Module 1** | [The AI Cybersecurity Threat Landscape — Autonomous Kill Chains, OWASP Agentic Top 10 & Model Targets](./lesson-01-ai-cyber-threat-landscape.md) | Securing AI vs. AI-enabled cyber ops, OWASP Agentic Top 10 (`ASI01`–`ASI10`), MITRE ATLAS, RAND SL1–SL5 | AI Cyber & PQC / Security |
| **Module 2** | [Securing MCP, Tool Protocols, Memory Stores & Multi-Agent Identity](./lesson-02-securing-mcp-tools-and-agent-protocols.md) | OWASP MCP Top 10, schema rug-pulls, OAuth token scopes, short-lived capability tokens, RAG/memory firewalls | AI Cyber & PQC / Security |
| **Module 3** | [Model-Weight Exfiltration Defense (SL1–SL5), Confidential GPU Compute (TEEs) & ML Provenance](./lesson-03-model-weight-security-and-confidential-ai.md) | RAND SL4/SL5 insider & cyber hardening, GPU TEE attestation chains, encrypted PCIe paths, SLSA MBOMs | AI Cyber & PQC / Governance |
| **Module 4** | [Autonomous Cyber Defense — Cyber Reasoning Systems, Verified Patching & Purple-Team Telemetry](./lesson-04-autonomous-cyber-defense-and-soc-engineering.md) | Big Sleep / AIxCC architectures, PoC witness triage, semantic regression guards, AI SOC triage & honeytokens | AI Cyber & PQC / Control |
| **Module 5** | [AI-Assisted Cryptanalysis, Deep-Learning Side-Channel Attacks & Constant-Time Hardening](./lesson-05-ai-cryptanalysis-and-side-channel-attacks.md) | Profiled CNN/MLP power & EM side-channels on AES/ECC/ML-KEM NTT, masking vs. constant-time verification | AI Cyber & PQC / Research |

### Part II: Post-Quantum Cryptography & Quantum-Safe AI (`M06–M10`)

| Lesson | Title | Core Focus | Primary Track |
| :--- | :--- | :--- | :--- |
| **Module 6** | [Quantum Threat Models for AI Systems — Shor, Grover, Mosca's Theorem & Harvest-Now-Decrypt-Later](./lesson-06-quantum-threat-models-shor-grover-hndl.md) | Shor vs. Grover asymmetry, Mosca inequality $X + Y > Z$, HNDL economics on weights, RAG corpora & hardware roots | AI Cyber & PQC / Governance |
| **Module 7** | [Lattice Cryptography & ML-KEM (NIST FIPS 203) — Module-LWE, NTT, Fujisaki–Okamoto & Failure Modes](./lesson-07-lattice-cryptography-and-ml-kem-fips-203.md) | $R_q = \mathbb{Z}_{3329}[X]/(X^{256}+1)$, centered binomial noise, FO CCA2 implicit rejection, HQC backup & nonce traps | AI Cyber & PQC / Security |
| **Module 8** | [Post-Quantum Signatures (FIPS 204 ML-DSA & FIPS 205 SLH-DSA) — Quantum-Safe Model Signing, C2PA & Firmware Roots](./lesson-08-post-quantum-signatures-ml-dsa-slh-dsa-provenance.md) | ML-DSA Fiat–Shamir vs. stateless SLH-DSA & stateful LMS/XMSS, MBOM signing, FlexHEG hardware & C2PA verification | AI Cyber & PQC / Governance |
| **Module 9** | [Post-Quantum Migration Engineering — NIST IR 8547, CNSA 2.0, X25519MLKEM768 Hybrid TLS & Crypto-Agility](./lesson-09-pqc-migration-hybrid-tls-and-crypto-agility.md) | NIST IR 8547 (2030/2035), CNSSP 15 milestones, CBOM audits, hybrid TLS MTU/latency budgets & crypto-agility | AI Cyber & PQC / Engineering |
| **Module 10** | [Special Module Capstone Lab — Pure-Python LWE/ML-KEM, Post-Quantum Merkle Provenance & HNDL/Cyber Risk Arena](./lesson-10-capstone-lab-ai-cyber-pqc-arena.md) | Running and stress-testing the 3-engine pure-Python simulation lab in `labs/bonus_ai_cyber_pqc/` | Capstone Lab |

---

## Prerequisites & Connections Back to the Core 100-Day Spine

- **Core Course Connections:** Builds directly upon [Phase 5: Adversarial Robustness & Agentic Security](../../curriculum/phase-05-adversarial-robustness-and-agent-security/README.md) (`CaMeL`, sandboxing, supply-chain security), [Phase 7: Cyber Evals](../../curriculum/phase-07-evaluations-red-teaming-and-elicitation/day-062.md), [Phase 8: Autonomous Cyber Defense](../../curriculum/phase-08-multi-agent-and-societal-resilience/day-074.md), [Phase 9: Hardware Governance & FlexHEG](../../curriculum/phase-09-futuristic-alignment-and-automated-research/day-088.md), and [Phase 10: Safety Cases](../../curriculum/phase-10-safety-cases-governance-and-capstone/day-098.md).
- **Standalone Study Route:** Practicing infrastructure, cryptography, and application-security engineers can jump directly into Modules 1–10 in any order, paired with Track 5 in [Study Tracks](../../guides/STUDY_TRACKS.md) and definitions `108–125` in the [Glossary](../../guides/GLOSSARY.md).

---

## Bonus Capstone Lab Quickstart

All three cryptographic and cyber-defense engines run in ~1 second on **pure Python 3.12 stdlib only**:

```bash
python3 -m labs.bonus_ai_cyber_pqc
pytest labs/bonus_ai_cyber_pqc -q
ruff check labs/bonus_ai_cyber_pqc
```

See [`labs/bonus_ai_cyber_pqc/README.md`](../../labs/bonus_ai_cyber_pqc/README.md) for equations, test invariants, and adversarial extension exercises.

---

[← Course Home](../../README.md) | [Complete Syllabus](../../SYLLABUS.md) | [Start Module 1 →](./lesson-01-ai-cyber-threat-landscape.md)
