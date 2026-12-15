"""Build static JSON metadata and live Goodhart curves for the GitHub Pages site."""

from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parent.parent
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

from labs.phase_01_goodhart.sim import SimConfig, run_all_regimes
from scripts.verify_course import PHASES, SPECIAL_MODULES

REPO_URL = "https://github.com/tigerneil/ai-safety-in-100-days"
PAGES_URL = "https://tigerneil.github.io/ai-safety-in-100-days/"

PHASE_METADATA: dict[int, dict[str, str]] = {
    1: {
        "title": "Foundations, Failure Modes & Threat Models",
        "question": "Why does optimization pressure amplify minor specification errors?",
        "labTitle": "Goodhart & Specification Gaming Lab",
        "labHighlight": (
            "Reproduces peak-then-collapse across Regressional, Extremal, Causal, and Adversarial "
            "regimes; KL+LCB regularization restores positive true utility at K=256."
        ),
    },
    2: {
        "title": "Alignment Failure Modes & Model Organisms",
        "question": "How do reward hacking, goal misgeneralization, and alignment faking arise?",
        "labTitle": "Goal Misgeneralization & Shortcut Arena",
        "labHighlight": (
            "Demonstrates 100% ID score collapsing to 0% OOD goal accuracy despite intact "
            "navigation competence; domain randomization & causal IRM recover 100% OOD."
        ),
    },
    3: {
        "title": "Mechanistic Interpretability & White-Box Transparency",
        "question": "When do circuits, SAEs, causal patching, and probes beat black-box guessing?",
        "labTitle": "Superposition, Sparse Dictionary & Patching",
        "labHighlight": (
            "Compresses 6 sparse features into 3 bottleneck dims, recovers 6/6 true features via "
            "Top-K SAE (0.999 mean cosine), and isolates 2-hop causal circuits by path patching."
        ),
    },
    4: {
        "title": "Post-Training, Preference Optimization & Scalable Oversight",
        "question": "How do RLHF, GRPO, CoT monitorability, and debate scale supervision?",
        "labTitle": "Reward Overoptimization & Debate Oversight",
        "labHighlight": (
            "Models Bradley-Terry preference hacking under sycophancy bias vs. ensemble LCB, plus "
            "asymmetric cross-examination lifting weak-judge accuracy from ~50% to >90%."
        ),
    },
    5: {
        "title": "Adversarial Robustness, Jailbreaks & Agentic Security",
        "question": "How do you secure confused-deputy agents via privilege separation?",
        "labTitle": "Prompt Injection & Capability Isolation",
        "labHighlight": (
            "Evaluates indirect prompt injection across untrusted documents: Naive 100% ASR drops "
            "to 0% unauthorized exfiltration at 100% benign utility under CaMeL taint isolation."
        ),
    },
    6: {
        "title": "AI Control & Anti-Scheming Engineering",
        "question": "How do you bound sabotage risk even if a frontier model actively schemes?",
        "labTitle": "AI Control Protocol & Pareto Analyzer",
        "labHighlight": (
            "Sweeps Upfront Auditing, Trusted Monitoring, Defer-to-Trusted, Trusted Editing, and "
            "Resampling Ctrl-Z within a 2% audit budget across safety-vs-usefulness Pareto curves."
        ),
    },
    7: {
        "title": "Evaluations, Elicitation & Frontier Risk Assessment",
        "question": "How do you measure dangerous capabilities and catch sandbagging reliably?",
        "labTitle": "Dangerous Capability Eval & Sandbagging Detector",
        "labHighlight": (
            "Computes clustered confidence intervals, scaffolded elicitation uplift (+27.5 pts), "
            "and noise-injection + password-trigger sandbagging detection with zero false flags."
        ),
    },
    8: {
        "title": "Multi-Agent Dynamics, Cyber-Bio Risks & Societal Resilience",
        "question": "What fails when agent fleets collude, hide signals, or share monocultures?",
        "labTitle": "Multi-Agent Collusion & Steganography Defense",
        "labHighlight": (
            "Shows independent Q-learners discovering tacit collusion disrupted by random "
            "matching/audits, and paraphrase sanitization collapsing covert channels to 0 bits."
        ),
    },
    9: {
        "title": "Futuristic Alignment & Automated Safety Research",
        "question": "How can we bootstrap automated safety R&D without circular proxy trust?",
        "labTitle": "Automated Alignment Loop & Anti-Goodhart Oracle",
        "labHighlight": (
            "Contrasts naive self-verification collapsing to 0.001 true safety against an "
            "independent holdout + adversarial falsification oracle compounding to 0.980."
        ),
    },
    10: {
        "title": "Safety Cases, Frontier Governance & Your 100-Day Launchpad",
        "question": "How do scattered evals become auditable claims, defeaters, and deployment gates?",
        "labTitle": "Structured Safety Case & RSP Gate Compiler",
        "labHighlight": (
            "Parses GSN Claims-Arguments-Evidence graphs to block cycles, stale/unelicited evals, "
            "and open red-team defeaters while clearing hardened defense-in-depth safety cases."
        ),
    },
}

SPECIAL_MODULE_METADATA: dict[str, dict[str, str]] = {
    "ai-cybersecurity-and-post-quantum": {
        "title": "AI Cybersecurity & Post-Quantum Cryptography",
        "question": (
            "How do you secure autonomous MCP agents, SL1–SL5 model weights, and GPU TEEs "
            "while migrating cryptographic roots to FIPS 203/204/205 post-quantum standards?"
        ),
        "labTitle": "AI Cyber, LWE/ML-KEM & PQC Provenance Arena",
        "labHighlight": (
            "Implements Module-LWE + Fujisaki-Okamoto CCA2 implicit rejection, hybrid X25519+LWE "
            "combiner, hash-based Winternitz-Merkle MBOM signing, and Mosca HNDL risk analysis."
        ),
        "part1Title": "Part I · AI Cybersecurity & Hardened Infrastructure (M01–M05)",
        "part2Title": "Part II · Post-Quantum Cryptography & Quantum-Safe AI (M06–M10)",
    }
}

GUIDES_META: list[dict[str, str]] = [
    {
        "id": "day1",
        "title": "Day 1 Origin Manifesto",
        "doc": "Day1.md",
        "tag": "Origin · 2020 → 2026",
        "description": (
            "How a single March 2020 prompt (# What is safety) became a 100-day technical "
            "curriculum built for reasoning models and autonomous agents."
        ),
    },
    {
        "id": "syllabus",
        "title": "Complete 100-Day Syllabus",
        "doc": "SYLLABUS.md",
        "tag": "Master Index",
        "description": (
            "Full chronological map of all 100 daily titles, 10 special cyber/PQC modules, "
            "11 simulation labs, and five milestone checkpoints."
        ),
    },
    {
        "id": "cyber-pqc",
        "title": "AI Cybersecurity & Post-Quantum Module",
        "doc": "modules/ai-cybersecurity-and-post-quantum/README.md",
        "tag": "Special Module · M01–M10",
        "description": (
            "10 technical extension lessons covering OWASP Agentic/MCP security, GPU TEEs, CRS "
            "defense, Shor/Grover HNDL threats, ML-KEM, ML-DSA, SLH-DSA, and NIST IR 8547."
        ),
    },
    {
        "id": "tracks",
        "title": "Study Tracks & Schedules",
        "doc": "guides/STUDY_TRACKS.md",
        "tag": "Execution Cadence",
        "description": (
            "Role-tailored routes across 100-day daily habits (60–90m), 25-day intensive sprints, "
            "and 20-week cohort study plans."
        ),
    },
    {
        "id": "taste",
        "title": "Research Taste Manifesto",
        "doc": "guides/RESEARCH_TASTE.md",
        "tag": "Problem Selection",
        "description": (
            "Choosing falsifiable, high-information experiments, designing model organisms, and "
            "distinguishing safety engineering from cargo-cult theater."
        ),
    },
    {
        "id": "action",
        "title": "30 / 60 / 90 / 100-Day Action Plans",
        "doc": "guides/ACTION_PLANS.md",
        "tag": "Career Launchpad",
        "description": (
            "Concrete milestones for shipping open-source evals, control harnesses, and MATS or "
            "frontier-lab research memos."
        ),
    },
    {
        "id": "glossary",
        "title": "Technical Glossary (125 Terms)",
        "doc": "guides/GLOSSARY.md",
        "tag": "Precision Reference",
        "description": (
            "125 operational definitions and 16 explicit contrast pairs separating commonly "
            "conflated alignment, cybersecurity, PQC, and control concepts."
        ),
    },
    {
        "id": "labs",
        "title": "Pure-Python Labs Hub",
        "doc": "labs/README.md",
        "tag": "11 Simulations",
        "description": (
            "Architecture overview, CLI commands, and optional PyTorch/TransformerLens/Inspect "
            "extension paths for all 11 pure-Python labs."
        ),
    },
]

TRACKS_DATA: list[dict[str, object]] = [
    {
        "id": "ml-safety",
        "shortLabel": "ML Engineer",
        "title": "ML Engineer → AI Safety & Post-Training Engineer",
        "targetRoles": (
            "Post-training safety engineer, alignment engineering, scalable oversight & guardrails, "
            "frontier model monitoring."
        ),
        "deepPhases": [
            "Phase 1: Foundations & Threat Models (Days 1–10)",
            "Phase 2: Alignment Failure Modes — Days 11, 13, 16, 18",
            "Phase 3: Mechanistic Interpretability — Days 24, 27, 28, 29",
            "Phase 4: Post-Training & Scalable Oversight (Days 31–40)",
            "Phase 6: AI Control — Days 53, 54, 58",
            "Phase 7: Evals & Sandbagging — Days 63, 65, 66",
        ],
        "flagshipLabs": [
            "phase_01_goodhart",
            "phase_03_mech_interp",
            "phase_04_oversight",
            "phase_07_evals_sandbagging",
        ],
        "proofOfWork": (
            "A KL-vs-uncertainty Pareto sweep over reward overoptimization paired with a "
            "linear-probe vs. SAE deception detector ablation."
        ),
    },
    {
        "id": "alignment-research",
        "shortLabel": "Alignment Researcher",
        "title": "CS / Math Student → Alignment & Model-Organisms Researcher",
        "targetRoles": (
            "Alignment research scientist, MATS/fellowship researcher, mechanistic "
            "interpretability, automated alignment & agent foundations."
        ),
        "deepPhases": [
            "Phase 1: Foundations & Threat Models (Days 1–10)",
            "Phase 2: Model Organisms & Scheming (Days 11–20)",
            "Phase 3: Mechanistic Interpretability (Days 21–30)",
            "Phase 4: CoT Faithfulness, Debate & Weak-to-Strong — Days 36, 37, 39",
            "Phase 9: Futuristic Alignment & Automated R&D (Days 81–90)",
        ],
        "flagshipLabs": [
            "phase_02_misgeneralization",
            "phase_03_mech_interp",
            "phase_09_auto_alignment",
        ],
        "proofOfWork": (
            "A crisp model organism experiment with pre-registered kill criteria and causal "
            "ablations distinguishing surface heuristics from genuine objective shifts."
        ),
    },
    {
        "id": "security-control",
        "shortLabel": "Security / Control",
        "title": "Security Engineer → Red-Teamer & AI Control Engineer",
        "targetRoles": (
            "AI red-teaming engineer, agentic security architect, AI control protocol engineer, "
            "frontier lab insider-threat defense."
        ),
        "deepPhases": [
            "Phase 1: Threat Models & Defense-in-Depth — Days 4, 8, 9, 10",
            "Phase 2: Scheming & Sleeper Agents — Days 15, 16, 17, 20",
            "Phase 5: Adversarial Robustness & Agentic Security (Days 41–50)",
            "Phase 6: AI Control & Anti-Scheming (Days 51–60)",
            "Phase 7: Red-Teaming & Telemetry — Days 62, 63, 65, 66, 68",
            "Phase 8: Steganography & Cyber Equilibrium — Days 72, 74, 79",
            "Special Module: AI Cybersecurity & PQC — Modules 1–10",
        ],
        "flagshipLabs": [
            "phase_05_agent_security",
            "phase_06_ai_control",
            "phase_08_multi_agent",
            "bonus_ai_cyber_pqc",
        ],
        "proofOfWork": (
            "A capability-isolated tool execution harness blocking indirect prompt injection plus "
            "a red-team/blue-team control protocol evaluation for autonomous coding agents."
        ),
    },
    {
        "id": "governance",
        "shortLabel": "Technical Governance",
        "title": "Policy / Strategy Lead → Technical AI Governance Specialist",
        "targetRoles": (
            "Frontier safety policy & RSP architect, AISI evaluation & audit lead, compute "
            "governance researcher, safety-case reviewer."
        ),
        "deepPhases": [
            "Phase 1: Threat Models & Forecasting — Days 1, 4, 7, 8, 9",
            "Phase 4: Deliberative Specs & Monitorability — Days 34, 36, 40",
            "Phase 6: Control & Lab R&D Security — Days 51, 53, 59, 60",
            "Phase 7: Evaluations & Elicitation (Days 61–70)",
            "Phase 8: Multi-Agent & Societal Resilience (Days 71–80)",
            "Phase 9: Hardware Governance & Formal Bounds — Days 82, 83, 88, 89",
            "Phase 10: Safety Cases & Frontier Governance (Days 91–100)",
        ],
        "flagshipLabs": [
            "phase_06_ai_control",
            "phase_07_evals_sandbagging",
            "phase_10_safety_cases",
        ],
        "proofOfWork": (
            "An auditable Claims-Arguments-Evidence safety case for a frontier autonomous agent "
            "paired with concrete defeater conditions and RSP trigger thresholds."
        ),
    },
    {
        "id": "cyber-pqc",
        "shortLabel": "AI Cyber & PQC",
        "title": "Infrastructure & AppSec → AI Cybersecurity & Post-Quantum Architect",
        "targetRoles": (
            "AI infrastructure security architect, SL4–SL5 weight custodian & GPU TEE engineer, "
            "MCP protocol AppSec lead, post-quantum cryptography migration engineer."
        ),
        "deepPhases": [
            "Special Module Part I: AI Cybersecurity, MCP, SL4–5 & CRS (Modules 1–5)",
            "Special Module Part II: Shor/HNDL, ML-KEM, ML-DSA & Migration (Modules 6–10)",
            "Phase 5: Agentic Security & Supply Chain — Days 43–50",
            "Phase 6: AI Control Containment — Days 51–55, 60",
            "Phase 8 & 9: Cyber Equilibrium & Hardware Roots — Days 72, 74, 88",
            "Phase 10: Safety Cases & Security Gates — Days 91, 93, 98, 100",
        ],
        "flagshipLabs": [
            "bonus_ai_cyber_pqc",
            "phase_05_agent_security",
            "phase_10_safety_cases",
        ],
        "proofOfWork": (
            "An X25519MLKEM768 hybrid TLS + ML-DSA-87 MBOM/MCP gateway manifest paired with "
            "a Mosca HNDL migration risk ledger under NIST IR 8547 and CNSA 2.0."
        ),
    },
]

LINK_RE = re.compile(r"\[([^\[\]]+)\]\(([^)]+)\)")
META_FIELD_RE = re.compile(r"\*\*(.+?):\*\*\s*([^|]+)")


def strip_markdown(text: str) -> str:
    """Convert inline markdown prose into clean plain text for summaries."""
    cleaned = LINK_RE.sub(r"\1", text)
    cleaned = cleaned.replace("`", "")
    cleaned = re.sub(r"\*\*([^*]+)\*\*", r"\1", cleaned)
    cleaned = re.sub(r"\*([^*]+)\*", r"\1", cleaned)
    cleaned = re.sub(r"\s+", " ", cleaned).strip()
    return cleaned


def extract_thesis_excerpt(text: str, max_chars: int = 230) -> str:
    """Extract a crisp 1–2 sentence excerpt from `## The Sharp Thesis`."""
    lines = text.splitlines()
    in_section = False
    para: list[str] = []
    for line in lines:
        stripped = line.strip()
        if stripped == "## The Sharp Thesis":
            in_section = True
            continue
        if in_section:
            if stripped.startswith("## "):
                break
            if stripped:
                para.append(stripped)
            elif para:
                break
    plain = strip_markdown(" ".join(para))
    if len(plain) <= max_chars:
        return plain
    cut = plain[:max_chars].rsplit(" ", 1)[0].rstrip(",;:")
    return f"{cut}..."


def parse_day_metadata(lines: list[str]) -> dict[str, str]:
    """Extract Estimated Time, Tracks, and Prerequisites from line 3 quote block."""
    meta = {
        "estimatedTime": "60–90 min",
        "tracks": "All Tracks",
        "prerequisites": "None",
    }
    for line in lines[:8]:
        if line.lstrip().startswith(">"):
            for key, val in META_FIELD_RE.findall(line):
                k = key.strip().lower()
                v = val.strip()
                if k == "estimated time":
                    meta["estimatedTime"] = v
                elif k == "tracks":
                    meta["tracks"] = v
                elif k == "prerequisites":
                    meta["prerequisites"] = v
            break
    return meta


def count_lab_tests(repo_root: Path, lab_slug: str) -> int:
    test_file = repo_root / "labs" / lab_slug / "test_lab.py"
    if not test_file.is_file():
        return 0
    try:
        res = subprocess.run(
            ["pytest", "--collect-only", "-q", str(test_file)],
            cwd=repo_root,
            capture_output=True,
            text=True,
            check=False,
            timeout=10,
        )
        if res.returncode == 0:
            items = [
                line
                for line in res.stdout.splitlines()
                if "::test_" in line and not line.startswith("=")
            ]
            if items:
                return len(items)
    except (OSError, subprocess.SubprocessError):
        pass
    return len(re.findall(r"^def test_", test_file.read_text(encoding="utf-8"), re.MULTILINE))


def build_goodhart_payload() -> dict[str, object]:
    config = SimConfig()
    reports = run_all_regimes(config)
    regimes_out: dict[str, object] = {}
    for report in reports:
        regimes_out[report.regime] = {
            "regime": report.regime,
            "peakK": report.peak_k,
            "peakU": round(report.peak_unmitigated_utility, 3),
            "finalU": round(report.final_unmitigated_utility, 3),
            "drop": round(report.collapse_drop, 3),
            "finalKlU": round(report.final_kl_utility, 3),
            "finalLcbU": round(report.final_lcb_utility, 3),
            "finalCombinedU": round(report.final_combined_utility, 3),
            "points": [
                {
                    "budgetK": pt.budget_k,
                    "unmitigatedKl": round(pt.unmitigated_kl, 3),
                    "proxy": round(pt.unmitigated_proxy, 3),
                    "unmitigated": round(pt.unmitigated_utility, 3),
                    "klCapped": round(pt.kl_capped_utility, 3),
                    "lcb": round(pt.lcb_utility, 3),
                    "combined": round(pt.combined_utility, 3),
                }
                for pt in report.points
            ],
        }
    return {
        "config": {
            "trials": config.trials,
            "ensemble": config.n_ensemble,
            "klCap": config.kl_cap,
            "lcbBeta": config.lcb_beta,
            "seed": config.seed,
        },
        "regimes": regimes_out,
    }


def build_site_data(repo_root: Path) -> dict[str, object]:
    phases_out: list[dict[str, object]] = []
    days_out: list[dict[str, object]] = []
    special_modules_out: list[dict[str, object]] = []
    total_words = 0
    total_tests = 0

    for phase_num, phase_slug, lab_slug, start_day, end_day in PHASES:
        pmeta = PHASE_METADATA[phase_num]
        lab_tests = count_lab_tests(repo_root, lab_slug)
        total_tests += lab_tests

        phases_out.append(
            {
                "number": phase_num,
                "slug": phase_slug,
                "labSlug": lab_slug,
                "title": pmeta["title"],
                "dayStart": start_day,
                "dayEnd": end_day,
                "question": pmeta["question"],
                "overviewDoc": f"curriculum/{phase_slug}/README.md",
                "labDoc": f"labs/{lab_slug}/README.md",
                "labTitle": pmeta["labTitle"],
                "labHighlight": pmeta["labHighlight"],
                "cliCommand": f"python3 -m labs.{lab_slug}",
                "labTests": lab_tests,
            }
        )

        for day_num in range(start_day, end_day + 1):
            rel_doc = f"curriculum/{phase_slug}/day-{day_num:03d}.md"
            text = (repo_root / rel_doc).read_text(encoding="utf-8")
            lines = text.splitlines()
            first_line = lines[0].strip()
            prefix = f"# Day {day_num}:"
            title = first_line[len(prefix) :].strip() if first_line.startswith(prefix) else first_line
            word_count = len(text.split())
            total_words += word_count
            meta = parse_day_metadata(lines)
            days_out.append(
                {
                    "day": day_num,
                    "phase": phase_num,
                    "title": title,
                    "doc": rel_doc,
                    "wordCount": word_count,
                    "estimatedTime": meta["estimatedTime"],
                    "tracks": meta["tracks"],
                    "prerequisites": meta["prerequisites"],
                    "thesis": extract_thesis_excerpt(text),
                }
            )

    total_bonus_lessons = 0
    for mod_slug, mod_lab, _mod_name, lesson_files in SPECIAL_MODULES:
        mmeta = SPECIAL_MODULE_METADATA[mod_slug]
        lab_tests = count_lab_tests(repo_root, mod_lab)
        total_tests += lab_tests
        mod_lessons: list[dict[str, object]] = []

        for idx, fname in enumerate(lesson_files, start=1):
            rel_doc = f"modules/{mod_slug}/{fname}"
            text = (repo_root / rel_doc).read_text(encoding="utf-8")
            lines = text.splitlines()
            first_line = lines[0].strip()
            prefix = f"# Module {idx}:"
            title = first_line[len(prefix) :].strip() if first_line.startswith(prefix) else first_line
            word_count = len(text.split())
            total_words += word_count
            total_bonus_lessons += 1
            meta = parse_day_metadata(lines)
            mod_lessons.append(
                {
                    "number": idx,
                    "code": f"M{idx:02d}",
                    "part": 1 if idx <= 5 else 2,
                    "title": title,
                    "doc": rel_doc,
                    "wordCount": word_count,
                    "estimatedTime": meta["estimatedTime"],
                    "tracks": meta["tracks"],
                    "prerequisites": meta["prerequisites"],
                    "thesis": extract_thesis_excerpt(text),
                }
            )

        special_modules_out.append(
            {
                "id": mod_slug,
                "slug": mod_slug,
                "labSlug": mod_lab,
                "title": mmeta["title"],
                "question": mmeta["question"],
                "overviewDoc": f"modules/{mod_slug}/README.md",
                "labDoc": f"labs/{mod_lab}/README.md",
                "labTitle": mmeta["labTitle"],
                "labHighlight": mmeta["labHighlight"],
                "part1Title": mmeta["part1Title"],
                "part2Title": mmeta["part2Title"],
                "cliCommand": f"python3 -m labs.{mod_lab}",
                "labTests": lab_tests,
                "lessons": mod_lessons,
            }
        )

    return {
        "meta": {
            "title": "AI Safety in 100 Days",
            "repoUrl": REPO_URL,
            "pagesUrl": PAGES_URL,
            "totalDays": len(days_out),
            "totalBonusLessons": total_bonus_lessons,
            "totalPhases": len(phases_out),
            "totalWords": total_words,
            "totalLabs": len(phases_out) + len(special_modules_out),
            "totalTests": total_tests,
            "pythonVersion": "3.12 stdlib only",
        },
        "goodhartData": build_goodhart_payload(),
        "phases": phases_out,
        "days": days_out,
        "specialModules": special_modules_out,
        "guides": GUIDES_META,
        "tracks": TRACKS_DATA,
    }


def main() -> int:
    repo_root = Path(__file__).resolve().parent.parent
    out_path = repo_root / "site" / "course-data.json"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    payload = build_site_data(repo_root)
    out_path.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    meta = payload["meta"]
    print(
        f"Wrote {out_path.relative_to(repo_root)}: "
        f"{meta['totalDays']} days + {meta['totalBonusLessons']} module lessons, "
        f"{meta['totalLabs']} labs, {meta['totalWords']} words, {meta['totalTests']} tests."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
