"""Verify completeness, structure, links, and pure-stdlib compliance for the 100-day course."""

from __future__ import annotations

import ast
import re
import statistics
import sys
from dataclasses import dataclass
from pathlib import Path

PHASES: tuple[tuple[int, str, str, int, int], ...] = (
    (1, "phase-01-foundations-and-threat-models", "phase_01_goodhart", 1, 10),
    (2, "phase-02-alignment-failure-modes", "phase_02_misgeneralization", 11, 20),
    (3, "phase-03-mechanistic-interpretability", "phase_03_mech_interp", 21, 30),
    (4, "phase-04-post-training-and-scalable-oversight", "phase_04_oversight", 31, 40),
    (5, "phase-05-adversarial-robustness-and-agent-security", "phase_05_agent_security", 41, 50),
    (6, "phase-06-ai-control-and-anti-scheming", "phase_06_ai_control", 51, 60),
    (7, "phase-07-evaluations-red-teaming-and-elicitation", "phase_07_evals_sandbagging", 61, 70),
    (8, "phase-08-multi-agent-and-societal-resilience", "phase_08_multi_agent", 71, 80),
    (9, "phase-09-futuristic-alignment-and-automated-research", "phase_09_auto_alignment", 81, 90),
    (10, "phase-10-safety-cases-governance-and-capstone", "phase_10_safety_cases", 91, 100),
)

SPECIAL_MODULES: tuple[tuple[str, str, str, tuple[str, ...]], ...] = (
    (
        "ai-cybersecurity-and-post-quantum",
        "bonus_ai_cyber_pqc",
        "AI Cybersecurity & Post-Quantum Cryptography",
        (
            "lesson-01-ai-cyber-threat-landscape.md",
            "lesson-02-securing-mcp-tools-and-agent-protocols.md",
            "lesson-03-model-weight-security-and-confidential-ai.md",
            "lesson-04-autonomous-cyber-defense-and-soc-engineering.md",
            "lesson-05-ai-cryptanalysis-and-side-channel-attacks.md",
            "lesson-06-quantum-threat-models-shor-grover-hndl.md",
            "lesson-07-lattice-cryptography-and-ml-kem-fips-203.md",
            "lesson-08-post-quantum-signatures-ml-dsa-slh-dsa-provenance.md",
            "lesson-09-pqc-migration-hybrid-tls-and-crypto-agility.md",
            "lesson-10-capstone-lab-ai-cyber-pqc-arena.md",
        ),
    ),
)

REQUIRED_ROOT_FILES: tuple[str, ...] = (
    "README.md",
    "SYLLABUS.md",
    "Day1.md",
    "pyproject.toml",
    "labs/__init__.py",
    "labs/README.md",
    "guides/STUDY_TRACKS.md",
    "guides/RESEARCH_TASTE.md",
    "guides/ACTION_PLANS.md",
    "guides/GLOSSARY.md",
)

REQUIRED_LAB_FILES: tuple[str, ...] = (
    "__init__.py",
    "__main__.py",
    "sim.py",
    "test_lab.py",
    "README.md",
)

REQUIRED_DAY_HEADINGS: tuple[str, ...] = (
    "## The Sharp Thesis",
    "## Core Mechanics & Mental Model",
    "## Frontier & Futuristic Horizon (2026–2035)",
    "## Actionable Drill (45 Minutes)",
    "## Research Taste & Open Problems",
    "## Primary Reading & Artifacts",
)

MIN_DAY_WORDS = 850

FORBIDDEN_PLACEHOLDER_PATTERNS: tuple[tuple[str, re.Pattern[str]], ...] = (
    ("TBD", re.compile(r"\bTBD\b", re.IGNORECASE)),
    ("TODO", re.compile(r"\bTODO\b", re.IGNORECASE)),
    ("FIXME", re.compile(r"\bFIXME\b", re.IGNORECASE)),
    ("coming soon", re.compile(r"\bcoming\s+soon\b", re.IGNORECASE)),
    ("lorem ipsum", re.compile(r"\blorem\s+ipsum\b", re.IGNORECASE)),
    ("[insert...", re.compile(r"\[insert\b", re.IGNORECASE)),
    ("placeholder", re.compile(r"placeholder", re.IGNORECASE)),
)

ARXIV_PATTERN = re.compile(r"(?:arxiv\.org|arxiv:)", re.IGNORECASE)
FENCE_PATTERN = re.compile(r"^[ ]{0,3}(`{3,}|~{3,})")
LINK_PATTERN = re.compile(r"\[([^\[\]]*)\]\(([^)]+)\)")

IGNORED_DIRS: frozenset[str] = frozenset({
    ".git",
    ".pytest_cache",
    ".ruff_cache",
    "__pycache__",
    ".venv",
    "venv",
    ".mypy_cache",
})


@dataclass
class VerificationReport:
    missing_files: list[str]
    day_word_counts: list[int]
    module_lesson_counts: list[int]
    word_count_errors: list[str]
    title_errors: list[str]
    missing_headings: list[str]
    placeholder_hits: list[str]
    nav_errors: list[str]
    links_checked: int
    broken_links: list[str]
    bad_imports: list[str]
    arxiv_warnings: list[str]

    @property
    def total_errors(self) -> int:
        return (
            len(self.missing_files)
            + len(self.word_count_errors)
            + len(self.title_errors)
            + len(self.missing_headings)
            + len(self.placeholder_hits)
            + len(self.nav_errors)
            + len(self.broken_links)
            + len(self.bad_imports)
        )


def strip_inline_code(line: str) -> str:
    """Remove inline backtick code spans from a single markdown line."""
    out: list[str] = []
    i = 0
    n = len(line)
    while i < n:
        if line[i] == "`":
            tick_len = 1
            while i + tick_len < n and line[i + tick_len] == "`":
                tick_len += 1
            closer = "`" * tick_len
            j = line.find(closer, i + tick_len)
            if j != -1:
                # Ensure closing run is exact length
                end_j = j + tick_len
                while end_j < n and line[end_j] == "`":
                    j = line.find(closer, end_j)
                    if j == -1:
                        break
                    end_j = j + tick_len
                if j != -1:
                    i = j + tick_len
                    continue
            out.append(line[i : i + tick_len])
            i += tick_len
        else:
            out.append(line[i])
            i += 1
    return "".join(out)


def extract_markdown_links(text: str) -> list[tuple[int, str]]:
    """Return (line_number, raw_target) for markdown links outside code fences and inline code."""
    links: list[tuple[int, str]] = []
    in_fence = False
    fence_char = ""
    fence_len = 0

    for lineno, line in enumerate(text.splitlines(), start=1):
        stripped = line.rstrip("\r\n")
        fence_match = FENCE_PATTERN.match(stripped)
        if fence_match:
            marker = fence_match.group(1)
            char = marker[0]
            length = len(marker)
            if not in_fence:
                in_fence = True
                fence_char = char
                fence_len = length
                continue
            if char == fence_char and length >= fence_len:
                rest = stripped[fence_match.end() :].strip()
                if not rest:
                    in_fence = False
                    fence_char = ""
                    fence_len = 0
                    continue
        if in_fence:
            continue

        cleaned = strip_inline_code(stripped)
        for match in LINK_PATTERN.finditer(cleaned):
            raw_target = match.group(2).strip()
            links.append((lineno, raw_target))
    return links


def normalize_link_target(raw_target: str) -> str:
    """Extract URL/path target from inside markdown link parentheses."""
    if not raw_target:
        return ""
    if raw_target.startswith("<"):
        end_idx = raw_target.find(">")
        if end_idx != -1:
            return raw_target[1:end_idx].strip()
    parts = raw_target.split(maxsplit=1)
    return parts[0].strip()


def is_external_or_anchor(target: str) -> bool:
    lower = target.lower()
    return lower.startswith(("http://", "https://", "mailto:", "#"))


def day_to_phase_dir(day_num: int) -> str:
    for _, phase_dir, _, start_day, end_day in PHASES:
        if start_day <= day_num <= end_day:
            return phase_dir
    raise ValueError(f"Invalid day number: {day_num}")


def expected_day_path(repo_root: Path, day_num: int) -> Path:
    phase_dir = day_to_phase_dir(day_num)
    return (repo_root / "curriculum" / phase_dir / f"day-{day_num:03d}.md").resolve()


def collect_markdown_files(repo_root: Path) -> list[Path]:
    md_files: list[Path] = []
    for path in sorted(repo_root.rglob("*.md")):
        rel_parts = path.relative_to(repo_root).parts
        if any(part in IGNORED_DIRS for part in rel_parts):
            continue
        md_files.append(path)
    return md_files


def collect_python_files(repo_root: Path) -> list[Path]:
    py_files: list[Path] = []
    for base in ("labs", "scripts"):
        base_dir = repo_root / base
        if not base_dir.exists():
            continue
        for path in sorted(base_dir.rglob("*.py")):
            rel_parts = path.relative_to(repo_root).parts
            if any(part in IGNORED_DIRS for part in rel_parts):
                continue
            py_files.append(path)
    return py_files


def check_required_files(repo_root: Path, report: VerificationReport) -> None:
    for rel in REQUIRED_ROOT_FILES:
        if not (repo_root / rel).is_file():
            report.missing_files.append(rel)

    for _, phase_dir, lab_dir, start_day, end_day in PHASES:
        phase_readme = f"curriculum/{phase_dir}/README.md"
        if not (repo_root / phase_readme).is_file():
            report.missing_files.append(phase_readme)

        for day_num in range(start_day, end_day + 1):
            day_rel = f"curriculum/{phase_dir}/day-{day_num:03d}.md"
            if not (repo_root / day_rel).is_file():
                report.missing_files.append(day_rel)

        for lab_file in REQUIRED_LAB_FILES:
            lab_rel = f"labs/{lab_dir}/{lab_file}"
            if not (repo_root / lab_rel).is_file():
                report.missing_files.append(lab_rel)

    for mod_slug, mod_lab, _, lesson_files in SPECIAL_MODULES:
        mod_readme = f"modules/{mod_slug}/README.md"
        if not (repo_root / mod_readme).is_file():
            report.missing_files.append(mod_readme)

        for fname in lesson_files:
            lesson_rel = f"modules/{mod_slug}/{fname}"
            if not (repo_root / lesson_rel).is_file():
                report.missing_files.append(lesson_rel)

        for lab_file in REQUIRED_LAB_FILES:
            lab_rel = f"labs/{mod_lab}/{lab_file}"
            if not (repo_root / lab_rel).is_file():
                report.missing_files.append(lab_rel)


def check_day_lessons(repo_root: Path, report: VerificationReport) -> None:
    for _, phase_dir, _, start_day, end_day in PHASES:
        phase_readme = (repo_root / "curriculum" / phase_dir / "README.md").resolve()
        for day_num in range(start_day, end_day + 1):
            day_path = repo_root / "curriculum" / phase_dir / f"day-{day_num:03d}.md"
            if not day_path.is_file():
                continue

            rel_path = day_path.relative_to(repo_root).as_posix()
            text = day_path.read_text(encoding="utf-8")
            lines = text.splitlines()

            first_line = lines[0].strip() if lines else ""
            expected_prefix = f"# Day {day_num}:"
            if not first_line.startswith(expected_prefix):
                report.title_errors.append(
                    f"{rel_path}: first line must start with {expected_prefix!r} "
                    f"(got {first_line!r})"
                )

            words = len(text.split())
            report.day_word_counts.append(words)
            if words < MIN_DAY_WORDS:
                report.word_count_errors.append(
                    f"{rel_path}: {words} words < minimum {MIN_DAY_WORDS}"
                )

            h2_lines = [line.strip() for line in lines if line.strip().startswith("## ")]
            heading_positions: list[int] = []
            for req_heading in REQUIRED_DAY_HEADINGS:
                if req_heading not in h2_lines:
                    report.missing_headings.append(
                        f"{rel_path}: missing heading {req_heading!r}"
                    )
                else:
                    heading_positions.append(h2_lines.index(req_heading))
            if (
                len(heading_positions) == len(REQUIRED_DAY_HEADINGS)
                and heading_positions != sorted(heading_positions)
            ):
                report.missing_headings.append(
                    f"{rel_path}: required ## headings are out of order"
                )

            for label, pattern in FORBIDDEN_PLACEHOLDER_PATTERNS:
                for lineno, line in enumerate(lines, start=1):
                    if pattern.search(line):
                        report.placeholder_hits.append(
                            f"{rel_path}:{lineno}: forbidden placeholder ({label})"
                        )

            resolved_targets: set[Path] = set()
            has_phase_readme_link = False
            for _, raw_target in extract_markdown_links(text):
                target = normalize_link_target(raw_target)
                if not target or is_external_or_anchor(target) or target.startswith("/"):
                    continue
                target_no_frag = target.split("#", 1)[0]
                if not target_no_frag:
                    continue
                resolved = (day_path.parent / target_no_frag).resolve()
                resolved_targets.add(resolved)
                if target_no_frag in ("./README.md", "README.md") and resolved == phase_readme:
                    has_phase_readme_link = True

            if not has_phase_readme_link:
                report.nav_errors.append(
                    f"{rel_path}: missing navigation link to ./README.md"
                )
            if day_num > 1:
                prev_path = expected_day_path(repo_root, day_num - 1)
                if prev_path not in resolved_targets:
                    report.nav_errors.append(
                        f"{rel_path}: missing navigation link to Day {day_num - 1}"
                    )
            if day_num < 100:
                next_path = expected_day_path(repo_root, day_num + 1)
                if next_path not in resolved_targets:
                    report.nav_errors.append(
                        f"{rel_path}: missing navigation link to Day {day_num + 1}"
                    )


def check_all_markdown_links_and_arxiv(
    repo_root: Path, report: VerificationReport
) -> None:
    resolved_root = repo_root.resolve()
    for md_path in collect_markdown_files(repo_root):
        rel_path = md_path.relative_to(repo_root).as_posix()
        text = md_path.read_text(encoding="utf-8")

        for lineno, raw_target in extract_markdown_links(text):
            target = normalize_link_target(raw_target)
            if not target:
                report.links_checked += 1
                report.broken_links.append(f"{rel_path}:{lineno}: empty markdown link target")
                continue
            if is_external_or_anchor(target):
                continue

            target_no_frag = target.split("#", 1)[0]
            if not target_no_frag:
                continue

            report.links_checked += 1
            if target_no_frag.startswith("/"):
                report.broken_links.append(
                    f"{rel_path}:{lineno}: non-relative path link {target!r}"
                )
                continue

            resolved = (md_path.parent / target_no_frag).resolve()
            if not resolved.is_relative_to(resolved_root):
                report.broken_links.append(
                    f"{rel_path}:{lineno}: link escapes repository root ({target!r})"
                )
                continue
            if not resolved.exists():
                report.broken_links.append(
                    f"{rel_path}:{lineno}: broken relative link {target!r}"
                )

        for lineno, line in enumerate(text.splitlines(), start=1):
            if ARXIV_PATTERN.search(line):
                snippet = line.strip()
                if len(snippet) > 100:
                    snippet = snippet[:97] + "..."
                report.arxiv_warnings.append(f"{rel_path}:{lineno}: {snippet}")


def is_allowed_module(top_name: str, py_file: Path) -> bool:
    if top_name in sys.stdlib_module_names:
        return True
    if top_name in {"labs", "scripts"}:
        return True
    if top_name == "pytest":
        return py_file.name.startswith("test_")
    sibling_py = py_file.parent / f"{top_name}.py"
    sibling_pkg = py_file.parent / top_name / "__init__.py"
    return sibling_py.is_file() or sibling_pkg.is_file()


def check_python_imports(repo_root: Path, report: VerificationReport) -> None:
    for py_path in collect_python_files(repo_root):
        rel_path = py_path.relative_to(repo_root).as_posix()
        source = py_path.read_text(encoding="utf-8")
        try:
            tree = ast.parse(source, filename=str(py_path))
        except SyntaxError as exc:
            report.bad_imports.append(
                f"{rel_path}:{exc.lineno or 0}: SyntaxError: {exc.msg}"
            )
            continue

        rel_depth = len(py_path.relative_to(repo_root).parts) - 1
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    top = alias.name.split(".")[0]
                    if not is_allowed_module(top, py_path):
                        report.bad_imports.append(
                            f"{rel_path}:{node.lineno}: disallowed import {alias.name!r}"
                        )
            elif isinstance(node, ast.ImportFrom):
                if node.level > 0:
                    if node.level > rel_depth:
                        report.bad_imports.append(
                            f"{rel_path}:{node.lineno}: relative import escapes repo"
                        )
                    continue
                if node.module:
                    top = node.module.split(".")[0]
                    if not is_allowed_module(top, py_path):
                        report.bad_imports.append(
                            f"{rel_path}:{node.lineno}: disallowed import from {node.module!r}"
                        )


def check_special_modules(repo_root: Path, report: VerificationReport) -> None:
    for mod_slug, _, _, lesson_files in SPECIAL_MODULES:
        mod_dir = repo_root / "modules" / mod_slug
        mod_readme = (mod_dir / "README.md").resolve()
        for idx, fname in enumerate(lesson_files, start=1):
            lesson_path = mod_dir / fname
            if not lesson_path.is_file():
                continue

            rel_path = lesson_path.relative_to(repo_root).as_posix()
            text = lesson_path.read_text(encoding="utf-8")
            lines = text.splitlines()

            first_line = lines[0].strip() if lines else ""
            expected_prefix = f"# Module {idx}:"
            if not first_line.startswith(expected_prefix):
                report.title_errors.append(
                    f"{rel_path}: first line must start with {expected_prefix!r} "
                    f"(got {first_line!r})"
                )

            words = len(text.split())
            report.module_lesson_counts.append(words)
            if words < MIN_DAY_WORDS:
                report.word_count_errors.append(
                    f"{rel_path}: {words} words < minimum {MIN_DAY_WORDS}"
                )

            h2_lines = [line.strip() for line in lines if line.strip().startswith("## ")]
            heading_positions: list[int] = []
            for req_heading in REQUIRED_DAY_HEADINGS:
                if req_heading not in h2_lines:
                    report.missing_headings.append(
                        f"{rel_path}: missing heading {req_heading!r}"
                    )
                else:
                    heading_positions.append(h2_lines.index(req_heading))
            if (
                len(heading_positions) == len(REQUIRED_DAY_HEADINGS)
                and heading_positions != sorted(heading_positions)
            ):
                report.missing_headings.append(
                    f"{rel_path}: required ## headings are out of order"
                )

            for label, pattern in FORBIDDEN_PLACEHOLDER_PATTERNS:
                for lineno, line in enumerate(lines, start=1):
                    if pattern.search(line):
                        report.placeholder_hits.append(
                            f"{rel_path}:{lineno}: forbidden placeholder ({label})"
                        )

            resolved_targets: set[Path] = set()
            has_mod_readme_link = False
            for _, raw_target in extract_markdown_links(text):
                target = normalize_link_target(raw_target)
                if not target or is_external_or_anchor(target) or target.startswith("/"):
                    continue
                target_no_frag = target.split("#", 1)[0]
                if not target_no_frag:
                    continue
                resolved = (lesson_path.parent / target_no_frag).resolve()
                resolved_targets.add(resolved)
                if target_no_frag in ("./README.md", "README.md") and resolved == mod_readme:
                    has_mod_readme_link = True

            if not has_mod_readme_link:
                report.nav_errors.append(
                    f"{rel_path}: missing navigation link to ./README.md"
                )
            if idx > 1:
                prev_path = (mod_dir / lesson_files[idx - 2]).resolve()
                if prev_path not in resolved_targets:
                    report.nav_errors.append(
                        f"{rel_path}: missing navigation link to Module {idx - 1}"
                    )
            if idx < len(lesson_files):
                next_path = (mod_dir / lesson_files[idx]).resolve()
                if next_path not in resolved_targets:
                    report.nav_errors.append(
                        f"{rel_path}: missing navigation link to Module {idx + 1}"
                    )


def run_verification(repo_root: Path) -> VerificationReport:
    report = VerificationReport(
        missing_files=[],
        day_word_counts=[],
        module_lesson_counts=[],
        word_count_errors=[],
        title_errors=[],
        missing_headings=[],
        placeholder_hits=[],
        nav_errors=[],
        links_checked=0,
        broken_links=[],
        bad_imports=[],
        arxiv_warnings=[],
    )
    check_required_files(repo_root, report)
    check_day_lessons(repo_root, report)
    check_special_modules(repo_root, report)
    check_all_markdown_links_and_arxiv(repo_root, report)
    check_python_imports(repo_root, report)
    return report


def print_report(report: VerificationReport) -> None:
    def print_section(header: str, items: list[str]) -> None:
        if not items:
            return
        print(f"\n[{header}] ({len(items)})")
        for item in items:
            print(f"  - {item}")

    print_section("MISSING FILES", report.missing_files)
    print_section("TITLE ERRORS", report.title_errors)
    print_section("MISSING / OUT-OF-ORDER HEADINGS", report.missing_headings)
    print_section("WORD COUNT ERRORS", report.word_count_errors)
    print_section("FORBIDDEN PLACEHOLDERS", report.placeholder_hits)
    print_section("NAVIGATION ERRORS", report.nav_errors)
    print_section("BROKEN MARKDOWN LINKS", report.broken_links)
    print_section("DISALLOWED PYTHON IMPORTS", report.bad_imports)
    print_section("ARXIV CITATION WARNINGS (AUDIT)", report.arxiv_warnings)

    counts = report.day_word_counts
    if counts:
        min_w = min(counts)
        med_w = int(statistics.median(counts))
        max_w = max(counts)
        tot_w = sum(counts)
    else:
        min_w = med_w = max_w = tot_w = 0

    mod_counts = report.module_lesson_counts
    expected_mod_total = sum(len(files) for _, _, _, files in SPECIAL_MODULES)

    print("\n=== COURSE VERIFICATION SUMMARY ===")
    print(f"Days checked:           {len(counts)} / 100")
    print(f"Day word counts:        min={min_w}, median={med_w}, max={max_w}, total={tot_w}")
    print(f"Special module lessons: {len(mod_counts)} / {expected_mod_total}")
    print(f"Missing files:          {len(report.missing_files)}")
    print(f"Title errors:           {len(report.title_errors)}")
    print(f"Missing headings:       {len(report.missing_headings)}")
    print(f"Word count errors:      {len(report.word_count_errors)}")
    print(f"Placeholder hits:       {len(report.placeholder_hits)}")
    print(f"Navigation errors:      {len(report.nav_errors)}")
    print(f"Links checked:          {report.links_checked}")
    print(f"Broken links:           {len(report.broken_links)}")
    print(f"Bad imports:            {len(report.bad_imports)}")
    print(f"arXiv warnings:         {len(report.arxiv_warnings)}")
    print(f"Total errors:           {report.total_errors}")


def main() -> int:
    repo_root = Path(__file__).resolve().parent.parent
    report = run_verification(repo_root)
    print_report(report)
    return 0 if report.total_errors == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
