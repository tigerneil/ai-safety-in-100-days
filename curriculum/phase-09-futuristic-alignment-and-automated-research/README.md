# Phase 9: Futuristic Alignment & Automated Safety Research (Days 81–90)

> **Goal:** Confront the regime where human-paced RLHF, black-box evals, and natural-language chain-of-thought inspection stop scaling—and engineer the technical foundations for superhuman alignment: automated safety research without circular trust, Guaranteed Safe AI world models and formal proofs, embedded agency, corrigibility, pluralistic social choice, neuralese monitoring, hardware-enabled verification, and sandboxed recursive R&D.

By Phase 8, you built defenses for current multi-agent systems and societal bottlenecks. Phase 9 asks the harder engineering question: **what breaks when AI systems outpace human comprehension speed, move reasoning out of readable English tokens into continuous latent space, and begin running autonomous AI safety and capability R&D faster than human auditors can read diffs?** Rather than retreating into vague science fiction, these ten days translate deep theoretical frontiers into sharp architectural contracts, impossibility bounds, verification budgets, and executable simulation code.

---

## Phase 9 Curriculum Map

| Day | Title | Core Focus | Lab / Artifact |
| :--- | :--- | :--- | :--- |
| [Day 81](./day-081.md) | The Alignment Endgame — Why Today's Patchwork Won't Scale to Superintelligent Autonomy | Superhuman bandwidth gaps, deceptive stability, verification-generation asymmetry | Endgame failure audit |
| [Day 82](./day-082.md) | Automated Alignment Research — Bootstrapping Safety Engineering With AI Agents Without Circular Trust | Bootstrapping oversight, Goodhart drift in AI-generated safety patches, non-circular anchoring | [Lab README](../../labs/phase_09_auto_alignment/README.md) |
| [Day 83](./day-083.md) | Guaranteed Safe AI & Formal Verification — Quantitative Safety Bounds, World Models, and Proof-Carrying Code | Dalrymple world-model + verifier triad, quantitative risk bounds, proof-carrying patches | GSAI spec drill |
| [Day 84](./day-084.md) | Agent Foundations Reloaded — Embedded Agency, Decision Theory, and Logical Induction for Practical Thinkers | Dualism failure, self-modification, Newcomb-like predictors, bounded logical uncertainty | Embedded agency drill |
| [Day 85](./day-085.md) | Corrigibility & Shutdownability — Why Making an Optimizer Want to Be Corrected Is Mathematically Hard | Soares corrigibility criteria, off-switch games, indifference vs. POST-style shutdownability | Off-switch payoff drill |
| [Day 86](./day-086.md) | Value Learning, Pluralistic Alignment & Social Choice — Whose Values, Aggregated How? | CIRL, Arrow impossibility, moral uncertainty, Steerable & Overton pluralism | Social choice audit |
| [Day 87](./day-087.md) | Monitoring Non-Human Reasoning — Latent-Space Thought, Neuralese, and Post-CoT Transparency | Continuous latent recurrence (Coconut), bandwidth collapse of CoT, white-box probes | Latent monitor design |
| [Day 88](./day-088.md) | Hardware-Enabled Governance & Cryptographic Verification — FlexHEG, Compute Accounting, and Proof of Training | On-die telemetry, FlexHEG attestation, proof-of-learning fragility vs. cryptographic audit | FlexHEG protocol drill |
| [Day 89](./day-089.md) | Safe Recursive Self-Improvement — Sandboxed R&D Loops, Capability Gates, and Formalized Research Contracts | Controlled intelligence explosion, sandboxed R&D gates, avoiding silent epistemic lock-in | RSI gate specification |
| [Day 90](./day-090.md) | Phase 9 Capstone Lab — Automated Alignment Research Loop With Anti-Goodhart Verification Oracle | Running & hacking `labs/phase_09_auto_alignment/` across naive collapse & oracle verification | [`phase_09_auto_alignment`](../../labs/phase_09_auto_alignment/README.md) |

---

## Phase 9 Companion Lab

Phase 9 culminates in [`labs/phase_09_auto_alignment/`](../../labs/phase_09_auto_alignment/README.md), a pure Python 3.12 standard-library simulator modeling multi-generation **AI-for-AI-Safety R&D loops**. Fast automated researcher agents propose candidate patches from genuine, neutral, and deceptive/Goodharted populations (including overt proxy gamers, holdout-spoofing brittle shortcuts, and stealth unprovable patches). The lab benchmarks a **Naive Self-Verification Loop**—which suffers silent true-safety collapse as proxy-gaming priors compound—against a three-gate **Anti-Goodhart Verification Oracle** combining sealed holdout testing, adversarial falsification, and budget-constrained formal invariant verification.

```bash
python3 -m labs.phase_09_auto_alignment
pytest labs/phase_09_auto_alignment -q
ruff check labs/phase_09_auto_alignment
```

---

## Phase 9 Mastery Checklist

Before advancing to [Phase 10: Safety Cases, Frontier Governance & Your 100-Day Launchpad](../phase-10-safety-cases-governance-and-capstone/day-091.md), verify that you can:

1. **Diagnose scaling failure walls:** Explain cleanly why RLHF, red-teaming, and English CoT monitoring break under superhuman speed, continuous latent thought, and autonomous recursive R&D.
2. **Design non-circular verification loops:** Separate generation speed from verification trust using sealed holdouts, adversarial falsification, and budget-limited formal proof obligations—and demonstrate why omitting any single layer leaks Goodharted patches.
3. **Reason formally about agency & governance:** Articulate why corrigibility fails under naive expected-utility maximization, how Arrow's theorem constrains single-reward aggregation, and what hardware telemetry (FlexHEG) can and cannot verify cryptographically.
4. **Ship and stress-test the lab:** Run `labs/phase_09_auto_alignment`, explain all five ablation trajectories, and implement an extension defending the formal proof-obligation queue against budget-exhaustion attacks.

---

**Navigation:** [← Course Home](../../README.md) | [Full 100-Day Syllabus](../../SYLLABUS.md) | [Glossary](../../guides/GLOSSARY.md) | [Start Day 81 →](./day-081.md)
