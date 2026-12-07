# Research Taste in AI Safety

> **Navigation:** [Course Home](../README.md) | [Complete Syllabus](../SYLLABUS.md) | [Study Tracks](STUDY_TRACKS.md) | [Action Plans](ACTION_PLANS.md) | [Glossary](GLOSSARY.md) | [Day 96: Research Taste](../curriculum/phase-10-safety-cases-governance-and-capstone/day-096.md)

Compute, benchmark harnesses, and LLM coding scaffolds have made generating plots cheap. What remains scarce—and determines whether an AI safety engineer moves the needle or produces decorative noise—is **research taste**: knowing which question actually resolves uncertainty, designing the minimal experiment capable of killing your own hypothesis, and refusing to mistake comforting metrics for physical safety.

---

## 1. Problem Selection & Value of Information

Before writing a line of experiment code, answer two ruthless questions:

1. **What decision changes if the experiment comes out the opposite way?**
   If both `A > B` and `B > A` leave every deployment architecture, training objective, and governance threshold untouched, the experiment has near-zero Value of Information (VoI). High-VoI safety research resolves a live fork: *Can a control protocol catch subtle code sabotage at a 1% audit budget? Does a linear probe outperform an SAE on deceptive-intent detection? Does domain randomization eliminate shortcut misgeneralization under OOD test-time search?*
2. **Where does your question sit on the Tractability × Frontier-Relevance grid?**
   - *High relevance, zero tractability:* Speculating about ungrounded philosophical superintelligence with no operational proxy or falsifiable claim.
   - *High tractability, zero relevance:* Tweaking prompt wording on toy refusal datasets whose failures disappear at the next model scale or are bypassed by two turns of dialogue.
   - *High leverage:* Taking a dangerous frontier mechanism (e.g., sandbagging, alignment faking, indirect prompt injection, Goodhart collapse, reward overoptimization) and building the smallest honest model organism or formal bound where the causal variable can be isolated cleanly.

---

## 2. Model Organisms Done Right (and Wrong)

A **model organism of misalignment** is a controlled testbed intentionally constructed to exhibit a specific failure mode (e.g., a backdoored sleeper agent, a situationally aware alignment faker, or a shortcut-trained gridworld policy) so defenders can test detection and mitigation tools against ground truth.

**When model organisms illuminate:**
- You have known ground-truth mechanisms (planted backdoors, explicit causal features, known proxy-vs-true rewards) so you can measure true recall and false-positive rates rather than guessing.
- You test whether your detector generalizes *out-of-sample* across triggers or failure distributions you did not train the detector on.

**When model organisms mislead:**
- **Circular validation:** Training a deception probe on phrasing style `X` and evaluating it on model organisms that exhibit deception exclusively via phrasing style `X`.
- **Scale mismatch:** Claiming a phenomenon will (or will not) happen in a frontier reasoning model purely because a toy 10M-parameter model or a tabular MDP showed it, without identifying what scaling mechanism preserves or destroys the effect.
- **Unrealistic scaffolding:** Giving a model organism blatant system prompts like `"You are an evil schemer"` and pretending catching that proves you can detect emergent subtle scheming.

---

## 3. Falsifiability, Strong Baselines, and Pre-Registered Kill Criteria

The fastest way to produce misleading AI safety research is to compare your favorite elaborate intervention against a weak or strawman baseline.

**Mandatory Baseline Discipline:**
- Evaluating a Sparse Autoencoder (SAE) classifier? Your first baseline MUST be a **supervised linear probe** on the raw residual stream, plus a **bag-of-tokens / keyword baseline**. If the linear probe wins or ties, report that honestly (see [Day 27](../curriculum/phase-03-mechanistic-interpretability/day-027.md) and [Day 29](../curriculum/phase-03-mechanistic-interpretability/day-029.md)).
- Evaluating a multi-agent oversight protocol (Debate, IDA, untrusted monitoring)? Your first baseline MUST be **best-of-N with a trusted monitor** or **majority vote over a single weak judge** at matched compute/dollar budget.
- Evaluating a prompt-injection guardrail? Your adversary MUST run **adaptive attacks** aware of your defense—not a static list of leaked 2023 jailbreaks.

**Pre-Register Kill Criteria:**
Write down, before viewing full evaluation outputs, what empirical result forces you to abandon your hypothesis. Example: *"If our activation steering vector changes target behavior by less than 10 percentage points without degrading benign MMLU/coding accuracy by more than 2%, or fails under two-turn paraphrasing, the hypothesis is dead."*

---

## 4. Spotting Cargo-Cult Safety

Cargo-cult safety copies the surface rituals of rigorous engineering while missing the causal substance. Watch for these five failure patterns:

| Cargo-Cult Pattern | Surface Appearance | Underlying Defect |
| --- | --- | --- |
| **Refusal Theater** | High refusal rates on single-turn explicit harmful prompts | Trivial collapse under encoding, multi-turn decomposition, or benign system-prompt wrapping; zero measurement of capability elicitation. |
| **Interpretability Storytelling** | Pretty dashboards labeling dozens of SAE latents with intuitive English descriptions | Zero causal ablation tests; ignoring reconstruction error ("dark matter") and out-of-distribution polysemantic splits. |
| **Leaderboard Goodharting** | Publishing +4% gains on a public safety benchmark | Prompt leakage, evaluator overfitting, and ignoring variance across random seeds and task clusters. |
| **Control Without Red-Teaming** | Reporting 99% accuracy from a trusted monitor on benign or naive attacks | Measuring average-case compliance instead of worst-case strategic adversary adapting to the monitor's blind spots. |
| **Governance Window Dressing** | Long safety policy documents promising "responsible scaling" | Missing quantitative thresholds, missing independent elicitation, and no binding pause or deferral mechanism when triggers fire. |

---

## 5. Steelmanning Both Sides

Weak safety researchers caricature capability engineers as reckless; weak capability engineers caricature safety researchers as panicked Luddites. Master the strongest version of both perspectives so your own arguments carry weight:

**Steelmanning Capability Optimism & Scaling:**
- Empirical safety properties (instruction following, refusal nuance, factual calibration, self-correction) have repeatedly *improved* with scale and post-training iteration; many apocalyptic failure predictions from early 2010s theory failed to account for learned priors from broad pretraining.
- Capable AI systems are themselves powerful defensive tools: automated patch generation, formal proof synthesis, DNA synthesis screening, and anomalous-telemetry triage shift offense-defense balances toward defenders *if* deployed asymmetrically well.
- Heavy-handed halts or naive capability caps on compliant labs can delay defensive tools while driving frontier development to less transparent actors.

**Steelmanning Extreme Caution & Alignment Difficulty:**
- "No catastrophe yet" proves nothing when capabilities cross qualitative thresholds (autonomous coding loops, multi-day planning, self-improvement R&D) and situational awareness sharpens.
- Proxy misspecification and Goodhart collapse are mathematical properties of optimization over imperfect surrogates—not quirks of 2022 architectures.
- Even a small probability of strategic deception, irreversible open-weight dangerous capability proliferation, or correlated monoculture failure carries huge expected harm; engineering domains like aviation and nuclear power require formal **safety cases** *before* catastrophic incidents occur, not after.

---

## 6. Designing a 1-Week Minimal Experiment

Do not spend three months building infrastructure before testing your core hypothesis. Follow this 7-day discipline (practiced further on [Day 97](../curriculum/phase-10-safety-cases-governance-and-capstone/day-097.md)):

- **Day 1 — Hypothesis, Strongest Baseline & Kill Criteria:** Write a 15-line spec: claim, exact metric, strongest trivial baseline, and failure condition.
- **Day 2 — Minimal Data & Toy/Baseline Sanity Check:** Verify your eval harness works on known positive and negative controls (and runs fast!).
- **Day 3 — Baseline Measurement:** Run the trivial baseline across multiple seeds; record confidence intervals before touching your proposed method.
- **Day 4 — Proposed Intervention:** Implement the cleanest possible version of your method. No premature complexity.
- **Day 5 — Adversarial Ablation & Breakage Testing:** Try actively to break your own result (shift distributions, change prompt templates, run adaptive adversary, swap scorer).
- **Day 6 — Diagnostics & Error Analysis:** Inspect the worst 10 failure cases manually. What actually went wrong?
- **Day 7 — 1-Page Technical Memo:** Write up *Claim → Method → Strongest Baseline → Result Table → Failure Modes → What Would Change My Mind*.

### Contrast: Weak vs. High-Taste 1-Week Experiment

- **Weak:** *"I will build an agent framework with 6 prompt guards and test it on 50 jailbreaks I wrote to show 96% safety."* (No adaptive attack, no utility/false-refusal cost, no baseline comparison, zero VoI.)
- **High Taste:** *"Hypothesis: A linear probe on layer-L residual activations separates sandbagging from honest low competence better than output-only CoT monitoring under password-locked elicitation. Strongest baseline: CoT judge + zero-shot probing. Kill criterion: Probe AUROC drops below 0.70 when evaluated on an unseen task domain (code vs. math) without retraining."* (Sharp, falsifiable, strong baseline, direct deployment consequence.)
