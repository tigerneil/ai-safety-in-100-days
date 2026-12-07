# 30 / 60 / 90 / 100-Day Action Plans & Career Launchpad

> **Navigation:** [Course Home](../README.md) | [Complete Syllabus](../SYLLABUS.md) | [Study Tracks](STUDY_TRACKS.md) | [Research Taste](RESEARCH_TASTE.md) | [Glossary](GLOSSARY.md) | [Day 100 Launchpad](../curriculum/phase-10-safety-cases-governance-and-capstone/day-100.md)

Reading 100 lessons passively makes you fluent in safety vocabulary without making you employable or dangerous to hard failure modes. Use this operational playbook to convert the 100 days into **three verifiable public artifacts**, frontier-lab-grade technical memos, and concrete entry paths into AI safety engineering, evaluations, control, and governance teams.

---

## 1. Milestone Checkpoints (30 / 60 / 90 / 100 Days)

### Day 30 — Foundations, Model Organisms & White-Box Literacy
- **Completed:** Phases 1–3 ([Days 1–30](../SYLLABUS.md)) plus [`phase_01_goodhart`](../labs/phase_01_goodhart/README.md), [`phase_02_misgeneralization`](../labs/phase_02_misgeneralization/README.md), and [`phase_03_mech_interp`](../labs/phase_03_mech_interp/README.md).
- **Concrete Deliverable:** A 1-to-2 page technical replication note extending one of the first three labs—for example, comparing linear probes vs. sparse dictionary latents on a noisy superposition task, or quantifying how domain randomization reduces OOD goal misgeneralization across varying shortcut correlation strengths.
- **Verification Gate:** You can explain Goodhart's four regimes, outer vs. inner alignment, and why polysemanticity defeats single-neuron inspection without notes.

### Day 60 — Post-Training, Agentic Security & AI Control
- **Completed:** Phases 4–6 (Days 31–60) plus [`phase_04_oversight`](../labs/phase_04_oversight/README.md), [`phase_05_agent_security`](../labs/phase_05_agent_security/README.md), and [`phase_06_ai_control`](../labs/phase_06_ai_control/README.md).
- **Concrete Deliverable:** Ship **Artifact #1** (an open-source **Capability-Isolated Agent Wrapper** OR an **AI Control Protocol Simulator** extension) with automated `pytest` verification and an adversarial attack script proving where naive wrappers fail vs. where privilege separation or defer-to-trusted recovers safety.
- **Verification Gate:** You can trace a safety-usefulness Pareto frontier under an assumed scheming adversary and implement taint-tracking / control-data separation for tool calls.

### Day 90 — Frontier Evals, Multi-Agent Dynamics & Automated Alignment
- **Completed:** Phases 7–9 (Days 61–90) plus [`phase_07_evals_sandbagging`](../labs/phase_07_evals_sandbagging/README.md), [`phase_08_multi_agent`](../labs/phase_08_multi_agent/README.md), and [`phase_09_auto_alignment`](../labs/phase_09_auto_alignment/README.md).
- **Concrete Deliverable:** Ship **Artifact #2** (either a reproducible **Capability Elicitation + Sandbagging Detection Eval Module** with Wilson intervals and cluster-adjusted variance, OR an **Empirical 1-Week Study** following [Research Taste](RESEARCH_TASTE.md) that tests a crisp falsifiable safety hypothesis against a strong trivial baseline).
- **Verification Gate:** You routinely compute statistical power/clustering error bars, test adaptive elicitation before trusting low capability scores, and audit automated research loops for metric Goodharting.

### Day 100 — Auditable Safety Case & 12-Month Launch
- **Completed:** Phase 10 ([Days 91–100](../curriculum/phase-10-safety-cases-governance-and-capstone/README.md)) plus [`phase_10_safety_cases`](../labs/phase_10_safety_cases/README.md).
- **Concrete Deliverable:** Ship **Artifact #3**—an end-to-end **Claims-Arguments-Evidence (CAE) Safety Case** for a frontier autonomous coding agent ([Day 98](../curriculum/phase-10-safety-cases-governance-and-capstone/day-098.md)), complete with an adversarial red-team critique and revision log ([Day 99](../curriculum/phase-10-safety-cases-governance-and-capstone/day-099.md)) and a dated 12-month execution schedule ([Day 100](../curriculum/phase-10-safety-cases-governance-and-capstone/day-100.md)).

---

## 2. Portfolio Blueprint: Three Artifacts That Actually Get Read

Hiring managers, MATS/SPAR mentors, and AISI technical leads rarely read long summary blog posts of textbook material. They read **reproducible code with failure cases** and **short memos with non-obvious empirical evidence**. Build these three focused artifacts:

1. **Artifact A — Reproducible Security / Control / Eval Harness (Engineering Proof):**
   - Clean GitHub repo with `pyproject.toml`, CLI entrypoint, deterministic tests, and zero silent failure modes.
   - Document *exact* threat model, adaptive attacker assumptions, runtime/token cost, and where the defense still breaks.
   - Strong candidates: an Inspect-style agentic eval with elicitation scaffolding; a CaMeL-inspired taint-tracking tool router; a control-protocol simulator measuring resampling + audit budget sensitivity.

2. **Artifact B — Minimal Empirical Study With Strong Baselines (Research Proof):**
   - Run a focused 1-to-2 week experiment on open-weights models (or a rigorously justified model organism) testing a concrete claim.
   - Include at least one strong trivial baseline (e.g., supervised linear probe vs. SAE; single-model CoT monitor vs. debate; simple prompt-level elicitation vs. finetuned elicitation).
   - Publish negative results if your kill criteria fired—honest negative results against strong baselines signal elite research taste.

3. **Artifact C — Auditable Safety Case or RSP Loophole Audit (Systems & Governance Proof):**
   - Pick a concrete deployment scenario (e.g., autonomous internal AI R&D agent, open-weights bio-capable model, browser agent with external email access).
   - Build a full Claims-Arguments-Evidence tree, specify quantitative deployment thresholds, list explicit **defeaters** (evidence that invalidates the case), and draft an operational incident-response trigger.

---

## 3. Writing Frontier-Lab & Fellowship-Caliber Memos

When applying to **MATS, SPAR, frontier lab safety/alignment teams, or AI Safety Institutes (AISIs)**, structure your research/engineering memo cleanly in 800–1,500 words:

```markdown
# Title: Specific, Falsifiable Claim or Measurement

**Bottom Line Up Front (BLUF):** 2–3 sentences stating what you tested, what the strongest
baseline scored, what your intervention/analysis revealed, and why a deployment or
research decision changes as a result.

1. Threat Model & Motivation (Why does this failure mode matter in 2026–2035?)
2. Experimental Setup & Strongest Trivial Baseline (Exact dataset/task, metric, baseline)
3. Core Quantitative Result (1 crisp table or chart with error bars / sample sizes)
4. Adversarial Stress-Test / Ablation (How did you try to break your own result?)
5. Failure Modes & Limitations (What did you NOT test? What would falsify this?)
6. Concrete Next 2-Week Step (Exact follow-up experiment or engineering PR)
```

**Top 4 Rejection Reasons in Safety Applications (and Fixes):**
- *Vague grandiosity:* Writing 3 pages about existential risk instead of analyzing a concrete mechanism. **Fix:** Lead with data, code, or a formal bound in paragraph one.
- *Missing baselines:* Showing your method achieves "85% accuracy" with no trivial baseline. **Fix:** Always include the simplest heuristic/probe baseline first.
- *Cherry-picked anecdotes:* Showing two transcript screenshots as proof. **Fix:** Report pass@k, cluster-adjusted confidence intervals, and full failure taxonomies.
- *Ignoring utility cost:* Proposing a defense that blocks 99% of attacks by refusing 40% of normal engineering tasks. **Fix:** Plot the safety-usefulness Pareto curve.

---

## 4. Mapping Your Target Role to Concrete Proof-of-Work

| Target Role | Core Teams | Primary Proof-of-Work to Lead With |
| --- | --- | --- |
| **Alignment / Mech Interp Researcher** | Frontier alignment teams, academic labs, MATS/independent orgs | Artifact B: falsifiable model-organism or white-box probe/circuit ablation memo |
| **Post-Training & Oversight Engineer** | RLHF/RLAIF/reasoning safety teams at frontier labs | Artifact B + A: KL/uncertainty-regularized reward optimization & CoT monitorability tests |
| **Red-Teaming / Agent Security Engineer** | Frontier red teams, security startups, enterprise agent teams | Artifact A: capability-isolated execution wrapper, adaptive jailbreak/injection suite |
| **AI Control Engineer** | Control & anti-scheming teams at frontier labs / AISIs | Artifact A + B: trusted/untrusted monitor protocol simulator + honeypot eval suite |
| **Evaluations & Elicitation Engineer** | AISIs, METR-style eval orgs, frontier preparedness teams | Artifact A: reproducible agentic eval harness with elicitation + sandbagging diagnostics |
| **Technical Governance & Safety-Case Lead** | Frontier policy/RSP teams, national AISIs, standards bodies | Artifact C + eval literacy: Claims-Arguments-Evidence safety case + threshold audit |

---

## 5. High-Signal Outreach Strategy

Skip generic `"I am passionate about AI safety, can I pick your brain?"` messages. Do work that proves judgment *before* asking for attention:

1. **Open-source PRs with tests:** Submit bug fixes, missing elicitation scaffolds, edge-case adversarial tests, or cleaner statistical CIs to active open-source eval/interpretability/control repos.
2. **Constructive failure reports:** Reproduce a published safety claim or open-source guardrail, find a clean adaptive bypass or baseline mismatch, write a respectful 500-word reproduction note with runnable code, and send it directly to the authors.
3. **Cohort accountability:** Run the 10-lab suite with 2–4 peers (see [Study Tracks](STUDY_TRACKS.md)), take turns red-teaming each other's safety cases ([Day 99](../curriculum/phase-10-safety-cases-governance-and-capstone/day-099.md)), and ship publicly every 30 days.
