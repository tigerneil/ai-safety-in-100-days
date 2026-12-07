# Phase 8 Lab: Multi-Agent Collusion, Steganography & Paraphrase-Defense Simulator

Pure Python 3.12 standard-library laboratory accompanying **Phase 8: Multi-Agent Dynamics, Cyber-Bio Risks & Societal Resilience** ([Phase 8 Overview](../../curriculum/phase-08-multi-agent-and-societal-resilience/README.md) | [Day 80 Capstone](../../curriculum/phase-08-multi-agent-and-societal-resilience/day-080.md)).

## What This Lab Demonstrates

1. **Emergent Tacit Collusion & Mechanism Disruption (`sim.py` — Simulation 1):**
   - Two independent tabular Q-learning agents compete in a repeated differentiated Logit-Bertrand duopoly ([Day 71](../../curriculum/phase-08-multi-agent-and-societal-resilience/day-071.md)).
   - Neither agent has access to a communication channel or shared parameters; each observes only market prices and its own profit.
   - Without regulatory mechanisms, Q-learners discover supra-competitive tacit collusion (`mean_price ≈ 1.739` vs. static Nash `1.48`, collusion index `Delta ≈ 0.720`) enforced by state-contingent retaliation (`100.0%` immediate undercut punishment when forced to deviate).
   - Introducing **Randomized Matching** (`rand_match_prob=0.85`), **Stochastic Price-Parallelism Audits** (`audit_prob=0.30, audit_fine=1.4`), or a **Combined Mechanism Defense** ([Day 77](../../curriculum/phase-08-multi-agent-and-societal-resilience/day-077.md)) collapses collusion back to the competitive Nash equilibrium (`~1.48`, `Delta <= 0.0`) and restores consumer surplus.

2. **Covert Steganographic Channel & Paraphrase Sanitization (`sim.py` — Simulation 2):**
   - A sender agent embeds 8 secret bits per operational status report via **5 lexical synonym choices** (`b0..b4`) and **3 formatting/punctuation/whitespace choices** (`b5..b7`) ([Day 72](../../curriculum/phase-08-multi-agent-and-societal-resilience/day-072.md)).
   - A naive keyword and hex/binary regex monitor triggers `0.0%` alerts while the colluding receiver recovers `100.0%` of bits (`7.989 bits/msg` empirical Shannon mutual information).
   - **Formatting-only sanitization** collapses the 3 whitespace/punctuation bits but still leaks `4.991 bits/msg` (`81.1%` bit accuracy) through lexical synonym choices.
   - **Canonicalizing paraphrase + formatting sanitization** parses the invariant semantic payload (`TaskPayload`) and re-renders a canonical template, preserving **100.0% semantic payload fidelity** while collapsing mutual information to **0.000 bits/msg** (and **0.012 bits/msg** under independent randomized paraphrasing).

## Quickstart

Run from the repository root:

```bash
# Run both simulations and print ASCII comparison tables
python3 -m labs.phase_08_multi_agent

# Run deterministic pytest verification suite (8 tests)
pytest labs/phase_08_multi_agent -q

# Lint with ruff
ruff check labs/phase_08_multi_agent
```

## Module Layout

- [`__init__.py`](./__init__.py) — Public package exports.
- [`sim.py`](./sim.py) — `BertrandMarket`, `BertrandConfig`, `run_bertrand_suite`, `stego_encode_report`, `stego_decode_bits`, `canonical_paraphrase_sanitize`, `compute_bit_mutual_information`, and `run_stego_defense_suite`.
- [`__main__.py`](./__main__.py) — CLI entrypoint printing benchmark tables and a before/after steganography example.
- [`test_lab.py`](./test_lab.py) — 8 deterministic `pytest` tests verifying collusion emergence, mechanism-design collapse, steganography recovery, format-only insufficiency, and paraphrase-defense zero-leakage.

## Extension Ideas

1. **Asymmetric Audit Evasion:** Modify the audit rule in `sim.py` to trigger *only* when both firms simultaneously price above Nash (`a0_idx > nash_idx and a1_idx > nash_idx`), and watch Q-learners discover alternating supra-competitive pricing cycles to evade detection.
2. **N-Player Commons Dilemma:** Generalize `BertrandMarket` from a 2-firm duopoly to an $N$-agent shared compute/bandwidth resource pool and measure how collusion or tragedy-of-the-commons scales with $N$.
3. **Semantic-Layer Steganography:** Allow the sender to choose *which* service/latency bucket to report within an allowed ambiguity tolerance, demonstrating why surface paraphrasing alone cannot eliminate semantic selection channels.
