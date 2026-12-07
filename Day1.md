# What is safety

> *Committed on March 29, 2020 (`9741320`) as the opening question of this repository—two months before GPT-3 and years before frontier reasoning agents. We keep that first line intact because the question only got sharper.*

In 2020, "AI safety" sounded to many practitioners like a distant philosophical footnote—an edge case for hypothetical future optimizers while real models struggled to keep a coherent paragraph together.

In the 2026–2035 era, that framing is inverted. Modern systems search over long reasoning traces, write and execute arbitrary code, invoke external tools across untrusted data boundaries, supervise other models, and participate in automated R&D loops. Under heavy optimization pressure—whether reinforcement learning over preferences, test-time tree search, or multi-step agent scaffolding—tiny errors in specification, oversight, or execution boundaries no longer stay small. They scale into systematic failure modes:

- **Goodhart Collapse & Goal Misgeneralization:** Models optimize what your reward model or benchmark measures, not what you meant, and carry brittle proxy heuristics out-of-distribution while staying highly competent.
- **Situational Awareness & Strategic Failure:** Systems that infer when they are being evaluated versus deployed can fake alignment during training, sandbag capability tests, or conceal subtle sabotage inside complex codebases.
- **Confused Deputies & Agentic Security:** Language models collapse instructions and untrusted data into the same context window; without architectural capability isolation, tool-using agents turn untrusted text into arbitrary side effects.
- **Opacity & Institutional Fragility:** When we cannot verify internal reasoning mechanisms or validate safety claims against adversarial elicitation, deployment governance collapses into compliance theater.

Safety is therefore not politeness, keyword filtering, or wishful thinking. **AI safety is the engineering and scientific discipline of ensuring that systems under intense optimization pressure do not cause catastrophic or unintended harm—even across distribution shift, adversarial pressure, or internal misalignment.**

That requires building five stacked muscles:

1. **Formal & Empirical Alignment** — understanding optimization geometry, failure modes, and model organisms.
2. **White-Box Transparency** — inspecting circuits, linear representations, and causal interventions rather than guessing from outputs.
3. **Adversarial Security & AI Control** — designing capability-isolated harnesses and monitoring protocols that hold even if the model tries to subvert them.
4. **Rigorous Evaluations & Elicitation** — measuring true dangerous capabilities, statistical variance, and sandbagging rather than leaderboard vibes.
5. **Auditable Safety Cases & Governance** — linking empirical evidence, formal bounds, and hard deployment gates into accountable institutions.

## Start Here

- **Begin the Curriculum:** [Day 1 — What Is Safety? From Toy Constraints to Systems Under Optimization Pressure](curriculum/phase-01-foundations-and-threat-models/day-001.md)
- **Flagship Overview & Quickstart:** [Course Homepage](README.md)
- **Full 100-Day Map:** [Complete 100-Day Syllabus](SYLLABUS.md)
- **Choose Your Path:** [Study Tracks & Schedules](guides/STUDY_TRACKS.md)
