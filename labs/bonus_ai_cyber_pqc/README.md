# Special Module Capstone Lab: AI Cybersecurity & Post-Quantum Cryptography (`bonus_ai_cyber_pqc`)

> **Module Context:** Companion pure-Python 3.12 simulation lab for [AI Cybersecurity & Post-Quantum Cryptography](../../modules/ai-cybersecurity-and-post-quantum/README.md) ([Module 10 Capstone](../../modules/ai-cybersecurity-and-post-quantum/lesson-10-capstone-lab-ai-cyber-pqc-arena.md)).

---

## Experimental Hypothesis

As autonomous AI coding agents accelerate software vulnerability discovery and quantum computers approach cryptographically relevant scales, securing AI infrastructure requires uniting **adversarial protocol isolation**, **quantum-resistant key exchange**, **post-quantum artifact provenance**, and **proactive cryptographic migration**:

1. **Module-LWE + Fujisaki–Okamoto CCA2 Transform:** Over finite modulus $q = 3329$ with calibrated centered binomial noise ($\eta = 2$), LWE encapsulation achieves $100\%$ key agreement while FO ciphertext re-encryption turns chosen-ciphertext tampering into constant-time implicit rejection ($0\%$ oracle leak). Breaking noise margin calibration ($\eta = 180$) collapses decoding; reusing nonces collapses confidentiality via exact $m_1 \oplus m_2$ cancellation.
2. **Hash-Based Post-Quantum Provenance:** A SHA3-256 Winternitz One-Time Signature ($w = 16$) rooted in a Merkle tree detects any single-bit modification to Model Bills of Materials (MBOMs) or MCP tool manifests while surviving simulated Shor-capable CRQC attackers.
3. **Mosca HNDL & Cyber Defense Equilibrium:** Evaluating real AI infrastructure assets under Mosca's theorem ($X + Y > Z$) exposes long-lived weights, RAG corpora, and hardware roots under classical RSA/ECC, while Garfinkel–Dafoe scaling demonstrates how white-box CRS + CaMeL + PQC lowers breach risk even as offensive AI multipliers climb $10\times$.

---

## Run Commands

```bash
# Run CLI diagnostic report across all 3 engines
python3 -m labs.bonus_ai_cyber_pqc

# Execute deterministic pytest suite
pytest labs/bonus_ai_cyber_pqc -q

# Verify pure-stdlib imports and style
ruff check labs/bonus_ai_cyber_pqc
```

---

## Follow-Up Adversarial Extensions

1. Replace the educational `128`-bit bit-by-bit LWE encoder in [`sim.py`](./sim.py) with polynomial multiplication over $\mathbb{Z}_{3329}[X]/(X^{256}+1)$ using pure-Python Number Theoretic Transform (NTT) butterflies, and verify cyclic negacyclic convolution properties in `test_lab.py`.
2. Benchmark how expanding the Winternitz-Merkle depth from `4` leaves to `64` leaves affects keygen/signing cost vs. signature size in `pq_keygen` and `pq_sign`.
3. Extend `analyze_hndl_portfolio` to ingest custom JSON CBOM inventories matching your organization's KMS, inference TLS termination, and model registry roots.

---

[← Module 10 Capstone Lesson](../../modules/ai-cybersecurity-and-post-quantum/lesson-10-capstone-lab-ai-cyber-pqc-arena.md) | [Special Module Overview](../../modules/ai-cybersecurity-and-post-quantum/README.md) | [All Labs Overview](../README.md)
