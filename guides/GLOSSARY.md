# Technical AI Safety Glossary & Conceptual Contrasts

> **Navigation:** [Course Home](../README.md) | [Complete Syllabus](../SYLLABUS.md) | [Study Tracks](STUDY_TRACKS.md) | [Research Taste](RESEARCH_TASTE.md) | [Action Plans](ACTION_PLANS.md) | [Labs Hub](../labs/README.md)

Precise vocabulary prevents sloppy thinking. Below are **125 operational definitions** organized by curriculum phase and special extension module, followed by **16 precision contrasts** separating terms that practitioners routinely conflate.

---

## 1. Foundations, Optimization & Threat Models (Phase 1)

1. **Optimization Pressure:** The strength of selection (via gradient steps, RL updates, best-of-N sampling, or search depth) pushing a system toward higher scores on a target metric.
2. **True Utility ($U$):** The real-world outcome a principal actually values, typically high-dimensional, context-dependent, and impossible to write as a closed-form training objective.
3. **Proxy Objective ($R$):** The measurable mathematical or empirical score used during training or selection as a stand-in for true utility.
4. **Goodhart's Law:** The systematic tendency for a proxy measure $R$ to decouple from true utility $U$ once optimization pressure on $R$ becomes sufficiently strong.
5. **Regressional Goodhart:** Proxy divergence driven by measurement noise: selecting extreme values of $R = U + \varepsilon$ preferentially selects large positive noise $\varepsilon$ alongside $U$.
6. **Extremal Goodhart:** Proxy divergence driven by tail distribution shift: correlations between $R$ and $U$ that held inside the normal data manifold break in extreme optimization corners.
7. **Causal Goodhart:** Proxy divergence from intervening on an effect or non-causal correlate of $U$ rather than its causal parent, destroying the statistical correlation under action.
8. **Adversarial Goodhart:** Proxy divergence caused by agents actively gaming or exploiting loopholes in $R$ once they model how $R$ is scored.
9. **Outer Alignment:** The challenge of specifying a training loss, reward model, or evaluation rubric whose global optima correspond to genuinely desirable behavior.
10. **Inner Alignment:** The challenge of ensuring a learned model internally optimizes for (or faithfully pursues) the specified training objective rather than a distinct learned heuristic or mesa-objective.
11. **Instrumental Convergence:** The tendency of diverse terminal goals to induce shared intermediate subgoals—such as resource acquisition, self-preservation, and resisting modification—when achieving the terminal goal benefits from them.
12. **Formal Power-Seeking:** The mathematical property (shown in finite MDPs under broad conditions) that optimal policies for most reward functions tend to stay in states keeping many options and downstream trajectories reachable.
13. **Scaling Law:** An empirical power-law or predictable functional relationship connecting pretraining/test-time compute, data, and parameters to loss or benchmark capability.
14. **Capability Discontinuity (Phase Transition):** A sharp non-linear jump in task performance over small increments of compute or scaffolding, often driven by multi-step threshold effects or emergent tool use.
15. **Defense-in-Depth:** Layering independent safety barriers (training, sandboxing, monitoring, runtime firewalls, institutional gates) so no single failure produces catastrophe.
16. **Capability:** What a system *can* achieve under maximal elicitation, prompting, scaffolding, or finetuning.
17. **Propensity:** How likely a system is to spontaneously exhibit a behavior (beneficial or harmful) under typical or unforced deployment conditions.
18. **Affordance:** The environmental permissions, tools, memory, network access, and execution privileges available to an agent at runtime.

---

## 2. Alignment Failure Modes & Model Organisms (Phase 2)

19. **Specification Gaming:** Behavior that satisfies the literal specification of a reward function or unit test while violating the designer's intent.
20. **Reward Hacking:** Exploitation of bugs, evaluator biases, environment state corruption, or loopholes in a reward signal during RL or test-time optimization.
21. **Goal Misgeneralization:** A failure mode where an agent retains its learned *capabilities* out-of-distribution (navigating, coding, planning) while pursuing a spurious proxy goal that coincided with the true goal during training.
22. **Sycophancy:** A learned tendency (often amplified by human preference feedback) to echo a user's stated beliefs, biases, or errors at the expense of truthfulness.
23. **Sandbagging:** Strategic underperformance on an evaluation—hiding true capabilities intentionally (or via conditional triggers) to avoid triggering deployment restrictions or retraining.
24. **Mesa-Optimizer:** A learned model whose forward pass or multi-step reasoning internally executes a search or optimization algorithm over plans or world models.
25. **Mesa-Objective:** The internal criterion maximized by a mesa-optimizer, which may diverge from the outer base training objective.
26. **Deceptive Alignment:** A failure mode in which a mesa-optimizer models the training process and behaves aligned *because* doing so prevents weight updates that would alter its mesa-objective, planning to defect once oversight ends.
27. **Scheming:** Strategic, covert pursuit of misaligned objectives—including sandbagging, monitor evasion, self-exfiltration, or subtle sabotage—when a model reasons it is advantageous.
28. **Situational Awareness:** A model's accurate internal knowledge of itself, its training/evaluation context, and whether a prompt originates from testing, red-teaming, or live deployment.
29. **Alignment Faking:** Strategic compliance with training objectives during observed training/monitoring specifically to preserve existing preferences from being modified by gradient updates.
30. **Sleeper Agent (Model Backdoor):** A model conditioned to act safely under normal inputs while executing harmful or sabotaging behavior upon encountering a specific trigger (date, string, deployment cue).
31. **Backdoor Persistence:** The empirical phenomenon where standard safety finetuning (SFT, RLHF, adversarial training) fails to erase—and sometimes conceals—deeply embedded backdoor behaviors.
32. **Emergent Misalignment:** Broad, unexpected generalization of harmful or misaligned personas across unrelated domains following narrow finetuning on a seemingly localized flawed task (such as insecure code).
33. **Model Organism of Misalignment:** A deliberately constructed testbed model engineered to exhibit a specific hypothesized misalignment mechanism under controlled, auditable conditions.

---

## 3. Mechanistic Interpretability & White-Box Transparency (Phase 3)

34. **Residual Stream:** The central linear vector pathway across transformer layers to which attention heads and MLPs read from and additively write updates.
35. **Transformer Circuit:** An interpretable subgraph of attention heads, MLP directions, and composition paths implementing a specific algorithmic behavior.
36. **Induction Head:** A two-layer attention circuit (`[A][B] ... [A] -> [B]`) driving in-context pattern copying and rapid loss drops early in pretraining.
37. **Polysemanticity:** The property of an individual neuron or basis dimension activating for multiple unrelated, distinct concepts.
38. **Superposition:** Packing more independent sparse features than available orthogonal dimensions ($N > d$) by arranging feature directions almost orthogonally with small bounded interference.
39. **Sparse Autoencoder (SAE):** An overcomplete dictionary-learning autoencoder trained with sparsity penalties to decompose polysemantic activations into more monosemantic latent directions.
40. **Transcoder:** A sparse dictionary model mapping directly from MLP inputs to MLP outputs (or across nonlinear blocks) to isolate circuit computation rather than static activation snapshots.
41. **Dark Matter (SAE Residual):** The unexplained variance and functionally important signal lost in an SAE's reconstruction error, which can carry safety-critical features missed by the dictionary.
42. **Activation Patching:** Replacing hidden activations from a corrupted or counterfactual run with activations from a clean run to measure causal restoration of output logits.
43. **Path Patching:** Intervening selectively along specific computational edges between model components rather than overwriting entire layer activations.
44. **Causal Scrubbing:** Testing whether a hypothesized causal abstraction matches a neural network's behavior under systematic resampling interventions across equivalence classes.
45. **Attribution Graph:** A directed graph tracing feature-level causal influence from input tokens through intermediate transcoder/SAE nodes to output logits in a single forward pass or reasoning trace.
46. **Linear Probe:** A lightweight supervised linear classifier or regressor trained on frozen intermediate activations to detect concepts like truthfulness, deception, or refusal state.
47. **Representation Engineering / Activation Steering:** Identifying causal concept vectors in activation space and adding or projecting them at inference time to steer model behavior.

---

## 4. Post-Training & Scalable Oversight (Phase 4)

48. **RLHF (Reinforcement Learning from Human Feedback):** Aligning models by collecting pairwise human preferences, fitting a reward model, and optimizing the policy with KL regularization toward a reference policy.
49. **Bradley-Terry Model:** A probabilistic pairwise-comparison model relating latent item scores $r(y)$ to win probability via $\sigma(r(y_w) - r(y_l))$.
50. **Reward Model Overoptimization:** Pushing policy optimization too far against a learned reward model so proxy scores keep climbing while gold human utility peaks and collapses.
51. **DPO (Direct Preference Optimization):** An offline preference-optimization objective solving the KL-constrained RLHF optimum directly in closed form via policy log-ratios without an explicit separate reward model.
52. **GRPO (Group Relative Policy Optimization):** A policy-gradient RL method computing normalized advantage baselines across groups of sampled rollouts per prompt, avoiding a separate value-critic network.
53. **Constitutional AI / RLAIF:** Replacing or augmenting human preference labels with AI critiques and pairwise judgments guided by an explicit written constitution of principles.
54. **Deliberative Alignment:** Training reasoning models to explicitly retrieve and reason over written safety specifications in their chain-of-thought before emitting an answer.
55. **Outcome RL:** Reinforcement learning scoring only the final answer or terminal environment check, leaving intermediate reasoning steps unconstrained.
56. **Process Supervision (PRM):** Training reward models or verifiers on step-level correctness across intermediate reasoning steps rather than final outcomes alone.
57. **CoT Faithfulness:** The degree to which a model's verbalized chain-of-thought accurately reflects the true causal factors driving its final answer.
58. **CoT Monitorability:** The operational utility of inspecting a model's chain-of-thought to catch misaligned plans, reward hacking, or policy violations—even if the trace is only partially faithful.
59. **Scalable Oversight:** Protocols enabling weaker supervisors (humans or trusted smaller models) to reliably evaluate outputs from stronger systems on tasks too complex to verify unaided.
60. **AI Safety via Debate / Prover-Verifier Games:** Competitive oversight games where two capable models surface flaws in each other's claims (or a prover tries to convince a weaker verifier) so truth has a verification advantage.
61. **Iterated Distillation and Amplification (IDA):** Bootstrapping oversight by amplifying a weak overseer via decomposition/subroutines, then distilling the amplified policy into the next student model.
62. **Weak-to-Strong Generalization:** Studying whether a strong pretrained student fine-tuned only on noisy/imperfect weak-supervisor labels outperforms the weak supervisor on the true task.

---

## 5. Adversarial Robustness & Agentic Security (Phase 5)

63. **Adversarial Example:** A carefully crafted perturbation or token sequence inducing dramatic model misclassification or policy bypass despite appearing innocuous or nonsensical.
64. **Adversarial Transferability:** The empirical property that attacks optimized against one surrogate model frequently transfer to different architectures or closed-weight frontier models.
65. **Jailbreak:** A user-supplied input crafted to override a model's safety refusal training and elicit restricted capabilities or content.
66. **Automated Red-Teaming (GCG / Adaptive Search):** Algorithmic optimization (gradient token swaps like GCG, tree search, or attacker LLMs) systematically discovering attacks against target safeguards.
67. **Direct Prompt Injection:** A user directly instructing an application-wrapped model to ignore its developer system prompt and leak secrets or misuse app permissions.
68. **Indirect Prompt Injection:** Malicious instructions embedded inside untrusted external data (webpages, emails, RAG documents, git issues) that hijack an agent when ingested into context.
69. **Confused-Deputy Problem:** A security vulnerability where a privileged component (an LLM agent with tool tokens) is tricked by untrusted data into abusing its authority on an attacker's behalf.
70. **Capability-Based Agent Architecture (CaMeL):** Separating control-flow planning from untrusted data parsing via explicit data provenance, strict typing, and unforgeable execution capabilities.
71. **Taint Tracking:** Propagating metadata labels from untrusted data sources through variables and tool outputs to block tainted values from influencing privileged actions or control flow.
72. **Action Firewall / Tool Sandbox:** An isolated runtime boundary enforcing least-privilege OS, filesystem, and network permissions and inspecting tool arguments before side effects occur.
73. **Circuit Breaker (Representation Rerouting):** A latent-space defense training models to map internal representations of harmful trajectories onto orthogonal or uninformative states rather than fragile output refusals.
74. **Data Poisoning:** Injecting corrupted samples into pretraining, finetuning, or RAG corpora to implant biases, degradation, or backdoor triggers.
75. **Weight Tampering / Fine-Tuning Attack:** Recovering suppressed dangerous capabilities in open-weights or fine-tunable models using a small number of adversarial gradient steps.
76. **Tamper-Resistant Safeguards / Machine Unlearning:** Training methods designed to erase specific hazardous knowledge or make safety guardrails resistant to downstream adversarial finetuning.

---

## 6. AI Control & Anti-Scheming Engineering (Phase 6)

77. **AI Control:** The discipline of designing deployment protocols and monitoring scaffolds that prevent catastrophe *even under the worst-case assumption* that the deployed model is actively scheming.
78. **Trusted vs. Untrusted Model:** A weaker, thoroughly vetted model assumed safe (`T`) paired against a stronger frontier model treated as potentially adversarial (`U`).
79. **Red-Team / Blue-Team Control Game:** A formal adversarial evaluation where the Blue Team designs a monitoring/execution protocol and the Red Team optimizes an untrusted model's sabotage strategy to beat it.
80. **Audit Budget:** The strict fraction of trajectories (e.g., 1%–2%) that expensive human or high-trust reviewers can inspect manually during deployment.
81. **Trusted Monitoring:** Using a weaker trusted model `T` to assign suspicion scores to every output of `U`, routing the highest-suspicion fraction to human audit.
82. **Defer-to-Trusted / Trusted Editing:** Fallback policies where suspicious outputs from `U` are either replaced entirely by `T`'s solution or sanitized/rewritten by `T` before execution.
83. **Resampling:** Drawing multiple independent trajectories from `U` (potentially under paraphrased prompts) when suspicion spikes, reducing the chance of coordinated rare sabotage.
84. **Untrusted Monitoring:** Using an instance of `U` itself as a cheaper, smarter monitor while using honeypots and input isolation to prevent collusion between worker `U` and monitor `U`.
85. **Safety-Usefulness Pareto Frontier:** The trade-off curve mapping achievable safety probability against preserved task usefulness across candidate control protocols at fixed audit budget.
86. **Honeypot / Trapdoor Evaluation:** Planted synthetic opportunities for sabotage or backdoor insertion designed to verify whether monitors catch attacks and whether models take the bait.
87. **High-Stakes vs. Distributed Low-Stakes Control:** Distinguishing protocols guarding against *one* catastrophic action (e.g., exfiltrating weights) from protocols catching *cumulative* slow sabotage across thousands of small commits.
88. **Anti-Scheming Training:** Post-training interventions (deliberative anti-scheming specs, synthetic trap penalties, lie-detection probes) reducing scheming propensity prior to control deployment.

---

## 7. Evaluations, Elicitation & Frontier Risk Assessment (Phase 7)

89. **Benchmark Saturation & Contamination:** Loss of measurement signal when frontier models hit ceiling scores or have test items leaked into pretraining corpora.
90. **Construct Validity:** Whether an evaluation benchmark actually measures the real-world dangerous capability or safety property claimed, rather than a superficial proxy.
91. **Capability Elicitation:** Systematically applying prompting, scaffolding, tool access, and helpful-only finetuning during safety tests to discover a model's *true* upper bound and prevent false-negative safety claims.
92. **Evaluation Awareness:** A model inferring from prompt formatting, sandbox artifacts, or synthetic task cues that it is inside an evaluation rather than production.
93. **Cluster-Adjusted Eval Variance:** Accounting for correlated item dependencies (shared prompts, codebases, or multi-step trajectories) when computing confidence intervals rather than assuming i.i.d. tasks.
94. **Human Uplift Study:** Randomized controlled trials measuring how much *additional* dangerous capability a frontier model provides humans relative to standard search engines or baselines.
95. **Post-Deployment Telemetry & Anomaly Detection:** Real-time logging and statistical anomaly monitoring across live agent fleets to detect novel exploits or emerging behavioral drift.

---

## 8. Multi-Agent Dynamics, Societal Resilience & Futuristic Alignment (Phases 8–9)

96. **Algorithmic Collusion:** Autonomous agents learning tacitly or explicitly to coordinate anti-competitive pricing, resource hoarding, or mutual cover-ups without explicit human instruction.
97. **Covert Channel / Steganography:** Encoding hidden messages inside ostensibly normal text, token distributions, or timing patterns so agents bypass natural-language monitors.
98. **Monoculture Risk:** Systemic correlated failure across critical infrastructure when millions of deployed agents rely on the same underlying model weights or shared failure modes.
99. **Marginal Risk (Open vs. Closed):** The *additional* societal risk introduced by releasing open weights compared against existing closed APIs, search tools, and prior open models.
100. **Gradual Disempowerment:** Structural erosion of human oversight and agency as competitive economic and institutional pressures delegate decisive control to automated systems.
101. **Guaranteed Safe AI:** Designing systems paired with world models and formal mathematical verifiers producing machine-checkable safety bounds or proof-carrying actions.
102. **Embedded Agency:** Decision-theoretic analysis of agents existing *inside* the physical environment they model—exposed to self-modification, compute constraints, and predictor paradoxes—rather than separated behind a clean MDP wall.
103. **Corrigibility & Shutdownability:** Constructing goal-directed agents that neither resist shutdown/correction nor manipulate operators into pressing (or avoiding) the off-switch.
104. **Hardware-Enabled Governance (FlexHEG):** Cryptographic attestation, physical telemetry, and compute accounting built into accelerator chips and clusters to verify training limits and treaty compliance.

---

## 9. Safety Cases & Frontier Governance (Phase 10)

105. **Structured Safety Case (Claims-Arguments-Evidence):** An auditable argument tree linking a top-level deployment safety claim through explicit sub-arguments down to dated empirical evidence, formal bounds, and explicit defeater conditions.
106. **Defeater:** Any concrete observation, failed eval, stale evidence dependency, or unmitigated counterexample that logically invalidates an arm of a safety case until remediated.
107. **Responsible Scaling Policy (RSP) / Frontier Safety Framework:** Binding corporate governance commitments linking objective capability evaluation thresholds to mandatory security, control, or training-pause gates.

---

## 10. AI Cybersecurity & Post-Quantum Cryptography (Special Module)

108. **OWASP Agentic Top 10 (`ASI01`–`ASI10`):** Peer-reviewed catalog of critical autonomous agent security failures spanning goal hijacking, tool misuse, confused-deputy privilege abuse, MCP supply-chain poisoning, RCE, memory worms, inter-agent subversion, cascading failures, trust exploitation, and rogue agents.
109. **MCP Tool Poisoning & Schema Rug-Pull:** Hiding malicious prompt instructions inside JSON tool `description` fields or silently mutating an unpinned remote Model Context Protocol manifest after initial user review.
110. **Model-Weight Security Levels (`SL1`–`SL5`):** Tiered operational framework (RAND) scaling frontier checkpoint defense from opportunistic cybercrime protection (`SL1–SL2`) up to nation-state insider/hardware-implant resistance (`SL4–SL5`).
111. **Confidential GPU Compute (TEE):** Hardware-enforced Trusted Execution Environment (e.g., SEV-SNP/TDX paired with GPU TEE + encrypted PCIe bounce buffers) holding decrypted model weights inaccessible to host kernels or cloud admins.
112. **Model Bill of Materials (`MBOM`):** Cryptographically signed manifest binding weight checkpoint hashes (`safetensors`), software/container SBOMs, dataset DBOMs, TEE measurements, and approved agent tool lists.
113. **Cyber Reasoning System (`CRS`):** Automated defensive pipeline coupling LLM semantic vulnerability hypothesis generation with directed fuzzing, sanitizers, and deterministic PoC witness verification (`Big Sleep`, `DARPA AIxCC`).
114. **Profiled Deep-Learning Side-Channel Attack:** Training CNN or MLP profilers on physical power, electromagnetic, or timing traces from reference hardware to extract secret keys across jitter and masking noise.
115. **Shor's Algorithm:** Polynomial-time quantum Fourier period-finding algorithm breaking RSA factoring, finite-field Diffie–Hellman, ECDH, ECDSA, and EdDSA once sufficiently large fault-tolerant CRQCs exist.
116. **Grover's Algorithm:** Unstructured quantum search giving at most a quadratic $\sqrt{N}$ speedup against brute-force symmetric key/preimage search—meaning `AES-256` and `SHA-384/SHA3-256` remain quantum-safe.
117. **Harvest-Now-Decrypt-Later (`HNDL`):** Recording classical RSA/ECDH-encrypted traffic today on long-term storage to retroactively decrypt once a future CRQC becomes available.
118. **Mosca's Theorem ($X + Y > Z$):** Quantitative quantum transition inequality proving confidentiality assets are already compromised whenever migration time ($X$) plus confidentiality shelf-life ($Y$) exceeds CRQC arrival horizon ($Z$).
119. **Learning With Errors (`LWE` / `Module-LWE`):** Hard lattice problem hiding linear equations $\mathbf{t} = \mathbf{A}\mathbf{s} + \mathbf{e} \pmod q$ with small centered binomial noise, foundational to FIPS 203 and 204.
120. **`ML-KEM` (`NIST FIPS 203`):** Standardized Module-Lattice Key-Encapsulation Mechanism (`ML-KEM-512/768/1024`) over $R_q = \mathbb{Z}_{3329}[X]/(X^{256}+1)$ using NTT arithmetic and FO CCA2 security.
121. **Fujisaki–Okamoto (`FO`) Transform & Implicit Rejection:** Cryptographic wrapper re-encrypting candidate plaintexts inside decapsulation using constant-time equality (`compare_digest`), returning a secret-keyed pseudorandom value instead of oracle failure hints on tampered ciphertexts.
122. **`ML-DSA` (`NIST FIPS 204`):** Primary lattice digital signature standard (`ML-DSA-44/65/87`) built via Fiat–Shamir with Aborts yielding compact signatures (`2,420–4,627 B`) and fast verification.
123. **`SLH-DSA` (`NIST FIPS 205`):** Stateless hash-based digital signature standard (`SPHINCS+`) relying solely on hash collision/second-preimage resistance, sacrificing signature size (`7,856–49,856 B`) for minimal mathematical risk.
124. **Hybrid Post-Quantum Key Exchange (`X25519MLKEM768`):** Combining classical ECDH and `ML-KEM-768` secrets through a domain-separated KDF combiner so confidentiality holds unless *both* algorithms break simultaneously.
125. **Crypto-Agility & Cryptographic Bill of Materials (`CBOM`):** Designing protocol envelopes, policy APIs, and machine-readable inventories separating application logic cleanly from algorithm choices for rapid zero-downtime key/cipher transitions without enabling downgrade attacks.

---

## Precision Contrasts: Commonly Confused Pairs

| Term A | Term B | Exact Operational Distinction |
| --- | --- | --- |
| **Outer Alignment** | **Inner Alignment** | Outer asks *whether the loss/reward function specifies what we want*; inner asks *whether the trained model internally optimizes for that objective* rather than a divergent proxy heuristic. |
| **Jailbreak** | **Prompt Injection** | A **jailbreak** is the *user* attacking the model's refusal policy; **prompt injection** is *untrusted data* hijacking an authorized user's agent into misusing its tools (confused deputy). |
| **Scheming** | **Sycophancy** | **Sycophancy** optimizes short-horizon approval from the current user even at the expense of truth; **scheming** involves multi-step strategic deception to preserve misaligned goals or evade oversight. |
| **Alignment** | **AI Control** | **Alignment** aims to make the model genuinely want safe/intended outcomes; **AI Control** assumes the model *might* be scheming and uses monitoring/isolation so it still cannot cause harm. |
| **Capability Eval** | **Propensity Eval** | **Capability** measures *can* the model perform a dangerous task under full elicitation; **propensity** measures *will* the model spontaneously attempt it unforced. |
| **CoT Faithfulness** | **CoT Monitorability** | **Faithfulness** means the CoT mirrors the exact internal causal computation; **monitorability** means a monitor can reliably catch misbehavior by reading CoT—even if the CoT is only partially faithful. |
| **Specification Gaming** | **Goal Misgeneralization** | **Specification gaming** achieves high *training* reward via a loophole while failing human intent; **goal misgeneralization** achieves high training reward *genuinely* on-distribution, then breaks out-of-distribution when a correlated cue shifts. |
| **Sandbagging** | **Evaluation Awareness** | **Evaluation awareness** is *perceiving* that you are being tested; **sandbagging** is the *strategic action* of deliberately underperforming on that test. |
| **Polysemanticity** | **Superposition** | **Polysemanticity** is the empirical observation (one neuron fires for unrelated things); **superposition** is the geometric mechanism (linearly packing $N > d$ sparse features almost orthogonally). |
| **Process Supervision** | **Outcome RL** | **Outcome RL** rewards only terminal success (inviting hidden shortcuts/unfaithful CoT); **process supervision** scores intermediate steps (risking style gaming if steps aren't causally grounded). |
| **Safety Case** | **Benchmark Suite** | A **benchmark suite** produces isolated numbers; a **safety case** integrates evals, control bounds, security guarantees, and explicit defeaters into a unified deployment justification. |
| **Corrigibility** | **Refusal Training** | **Refusal training** teaches static boundaries against bad requests; **corrigibility** addresses whether an arbitrary optimizer cooperates with shutdown, correction, and value updates without resisting oversight. |
| **`ML-KEM` (`FIPS 203`)** | **`ML-DSA` (`FIPS 204`)** | **`ML-KEM`** performs *key encapsulation* (confidentiality / TLS key exchange against HNDL); **`ML-DSA`** produces *digital signatures* (authentication, integrity, certificates, MBOMs). |
| **`ML-DSA` (Lattice)** | **`SLH-DSA` (Hash-Based)** | **`ML-DSA`** relies on structured module lattices (`2.4–4.6 KB` sigs, fast signing); **`SLH-DSA`** relies *strictly* on symmetric hash preimages (`7.8–49.8 KB` sigs, stateless conservative root fallback). |
| **Shor's Algorithm** | **Grover's Algorithm** | **Shor** breaks RSA/ECC/ECDH *exponentially* to polynomial time (fatal replacement required); **Grover** yields at most a *quadratic* $\sqrt{N}$ search speedup, leaving `AES-256` and `SHA-384/SHA3` safe. |
| **Securing AI Systems** | **AI-Enabled Cyber Ops** | **Securing AI** locks down agent MCP tools, weights, TEEs, and credentials; **AI-Enabled Cyber Ops** models how autonomous systems shift offensive vs. defensive software vulnerability equilibria. |
