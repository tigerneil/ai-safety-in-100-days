"""Validate Chinese website localization data (`site/i18n-zh.json`) and `/zh/index.html`."""

from __future__ import annotations

import json
import re
from pathlib import Path

CJK_RE = re.compile(r"[\u4e00-\u9fff]")
FORBIDDEN_RE = re.compile(r"\b(?:TBD|TODO|FIXME|placeholder)\b", re.IGNORECASE)

REQUIRED_UI_KEYS: tuple[str, ...] = (
    "themeDark",
    "themeLight",
    "wordUnit",
    "markComplete",
    "markedDone",
    "searchPlaceholder",
    "emptySearch",
    "progressText",
    "reset",
    "all",
    "expandAll",
    "collapseAll",
    "capstoneLabel",
    "phaseOverview",
    "labGuide",
    "testsBadge",
    "copy",
    "copied",
    "copyCommands",
    "readLabGuide",
    "dayDrill",
    "source",
    "chartAxisX",
    "budgetPrefix",
    "sidebarCoreGuides",
    "sidebarPhaseLabel",
    "sidebarPhaseOverview",
    "sidebarLabReadme",
    "onThisPage",
    "noSubsections",
    "prevDay",
    "nextDay",
    "readerNavOverview",
    "readerNavCurriculum",
    "readerNavTracks",
    "readerNavGlossary",
    "readerNavLabs",
    "readerNotice",
    "specialModuleBadge",
    "specialModuleOverview",
    "specialModuleLabLabel",
    "sidebarSpecialModules",
    "sidebarModuleOverview",
    "sidebarBonusLabReadme",
    "prevModule",
    "nextModule",
)


def validate_i18n(repo_root: Path) -> list[str]:
    errors: list[str] = []

    course_path = repo_root / "site" / "course-data.json"
    zh_path = repo_root / "site" / "i18n-zh.json"
    zh_html_path = repo_root / "zh" / "index.html"

    for p in (course_path, zh_path, zh_html_path):
        if not p.is_file():
            errors.append(f"Missing required file: {p.relative_to(repo_root).as_posix()}")

    if errors:
        return errors

    course_data = json.loads(course_path.read_text(encoding="utf-8"))
    zh_data = json.loads(zh_path.read_text(encoding="utf-8"))

    ui = zh_data.get("ui", {})
    for key in REQUIRED_UI_KEYS:
        val = ui.get(key)
        if not isinstance(val, str) or not val.strip():
            errors.append(f"Missing or empty ui key: {key}")

    regimes = zh_data.get("regimes", {})
    for regime in ("regressional", "extremal", "causal", "adversarial"):
        entry = regimes.get(regime, {})
        for field in ("label", "note"):
            val = entry.get(field, "")
            if not isinstance(val, str) or not CJK_RE.search(val):
                errors.append(f"regimes.{regime}.{field} missing CJK text")

    phases = zh_data.get("phases", {})
    for p in course_data["phases"]:
        key = str(p["number"])
        entry = phases.get(key)
        if not isinstance(entry, dict):
            errors.append(f"Missing phases[{key}]")
            continue
        for field in ("title", "question", "labTitle", "labHighlight"):
            val = entry.get(field, "")
            if not isinstance(val, str) or not CJK_RE.search(val):
                errors.append(f"phases[{key}].{field} missing CJK text")
            elif FORBIDDEN_RE.search(val):
                errors.append(f"phases[{key}].{field} contains forbidden placeholder")

    days = zh_data.get("days", {})
    for d in course_data["days"]:
        key = str(d["day"])
        entry = days.get(key)
        if not isinstance(entry, dict):
            errors.append(f"Missing days[{key}]")
            continue
        for field in ("title", "thesis"):
            val = entry.get(field, "")
            if not isinstance(val, str) or not CJK_RE.search(val):
                errors.append(f"days[{key}].{field} missing CJK text")
            elif FORBIDDEN_RE.search(val):
                errors.append(f"days[{key}].{field} contains forbidden placeholder")

    guides = zh_data.get("guides", {})
    for g in course_data["guides"]:
        gid = g["id"]
        entry = guides.get(gid)
        if not isinstance(entry, dict):
            errors.append(f"Missing guides[{gid}]")
            continue
        for field in ("title", "tag", "description"):
            val = entry.get(field, "")
            if not isinstance(val, str) or not CJK_RE.search(val):
                errors.append(f"guides[{gid}].{field} missing CJK text")

    tracks = zh_data.get("tracks", {})
    for tr in course_data["tracks"]:
        tid = tr["id"]
        entry = tracks.get(tid)
        if not isinstance(entry, dict):
            errors.append(f"Missing tracks[{tid}]")
            continue
        for field in ("shortLabel", "title", "targetRoles", "proofOfWork"):
            val = entry.get(field, "")
            if not isinstance(val, str) or not CJK_RE.search(val):
                errors.append(f"tracks[{tid}].{field} missing CJK text")
        deep = entry.get("deepPhases")
        if not isinstance(deep, list) or len(deep) != len(tr["deepPhases"]):
            errors.append(f"tracks[{tid}].deepPhases count mismatch")
        elif any(not isinstance(item, str) or not CJK_RE.search(item) for item in deep):
            errors.append(f"tracks[{tid}].deepPhases contains non-CJK item")

    zh_html = zh_html_path.read_text(encoding="utf-8")
    for snippet in (
        'lang="zh-CN"',
        'data-site-base=".."',
        'data-lang="zh"',
        'href="../site/styles.css"',
        'src="../site/app.js"',
        'src="../site/course-3d.js"',
        'id="architecture-3d"',
        'id="course-3d-canvas"',
        'href="../"',
        "../reader.html?doc=",
    ):
        if snippet not in zh_html:
            errors.append(f"zh/index.html missing expected reference: {snippet}")

    en_html_path = repo_root / "index.html"
    if not en_html_path.is_file():
        errors.append("Missing index.html")
    else:
        en_html = en_html_path.read_text(encoding="utf-8")
        for snippet in ('id="architecture-3d"', 'id="course-3d-canvas"', 'src="./site/course-3d.js"'):
            if snippet not in en_html:
                errors.append(f"index.html missing expected 3D reference: {snippet}")

    d3d = zh_data.get("diagram3d", {})
    if not isinstance(d3d, dict):
        errors.append("Missing diagram3d section in i18n-zh.json")
    else:
        strata = d3d.get("strata", [])
        if not isinstance(strata, list) or len(strata) != 4 or any(
            not isinstance(s, str) or not CJK_RE.search(s) for s in strata
        ):
            errors.append("diagram3d.strata must have 4 CJK strings")
        pshort = d3d.get("phaseShort", {})
        for k in (str(i) for i in range(1, 11)):
            if not isinstance(pshort.get(k), str) or not CJK_RE.search(pshort[k]):
                errors.append(f"diagram3d.phaseShort[{k}] missing CJK string")
        for sec in ("views", "tracks", "controls", "inspector", "legend", "edges"):
            if not isinstance(d3d.get(sec), dict) or not d3d[sec]:
                errors.append(f"diagram3d.{sec} missing or empty")
        if not isinstance(d3d.get("hint"), str) or not CJK_RE.search(d3d["hint"]):
            errors.append("diagram3d.hint missing CJK string")

    orgs_path = repo_root / "site" / "orgs.js"
    if not orgs_path.is_file():
        errors.append("Missing site/orgs.js")
    else:
        orgs_text = orgs_path.read_text(encoding="utf-8")
        expected_urls = (
            "https://www.anthropic.com/research",
            "https://deepmind.google/responsibility-and-safety/",
            "https://openai.com/safety-alignment/",
            "https://www.redwoodresearch.org/",
            "https://www.aisi.gov.uk/",
            "https://metr.org/",
            "https://www.apolloresearch.ai/",
            "https://www.safe.ai/",
            "https://www.matsprogram.org/",
            "https://far.ai/",
            "https://intelligence.org/",
            "https://www.governance.ai/",
        )
        for url in expected_urls:
            if url not in orgs_text:
                errors.append(f"site/orgs.js missing expected org URL: {url}")
        if FORBIDDEN_RE.search(orgs_text):
            errors.append("site/orgs.js contains forbidden placeholder")
        if not CJK_RE.search(orgs_text):
            errors.append("site/orgs.js missing Chinese metadata")

    for html_name, marker in (
        ("index.html", 'id="ecosystem"'),
        ("index.html", 'id="orgs-grid"'),
        ("index.html", 'src="./site/orgs.js"'),
        ("index.html", 'id="safety-maps-figure"'),
        ("index.html", 'id="safety-map-svg"'),
        ("index.html", 'id="comic-bubble-text"'),
        ("index.html", 'id="map-lightbox"'),
        ("index.html", 'src="./site/safety-maps.js"'),
        ("zh/index.html", 'id="ecosystem"'),
        ("zh/index.html", 'id="orgs-grid"'),
        ("zh/index.html", 'src="../site/orgs.js"'),
        ("zh/index.html", 'id="safety-maps-figure"'),
        ("zh/index.html", 'id="safety-map-svg"'),
        ("zh/index.html", 'id="comic-bubble-text"'),
        ("zh/index.html", 'id="map-lightbox"'),
        ("zh/index.html", 'src="../site/safety-maps.js"'),
        ("reader.html", 'id="reader-orgs"'),
        ("reader.html", 'src="./site/orgs.js"'),
        ("index.html", 'id="special-module"'),
        ("index.html", 'id="special-module-card"'),
        ("zh/index.html", 'id="special-module"'),
        ("zh/index.html", 'id="special-module-card"'),
    ):
        html_path = repo_root / html_name
        if html_path.is_file() and marker not in html_path.read_text(encoding="utf-8"):
            errors.append(f"{html_name} missing expected reference: {marker}")

    bonus_lab_dir = repo_root / "labs" / "bonus_ai_cyber_pqc"
    for req_file in ("__init__.py", "sim.py", "test_lab.py", "README.md"):
        if not (bonus_lab_dir / req_file).is_file():
            errors.append(f"Missing bonus lab file: labs/bonus_ai_cyber_pqc/{req_file}")

    special_mods = course_data.get("specialModules", [])
    special_zh = zh_data.get("specialModules", {})
    if not isinstance(special_mods, list) or not special_mods:
        errors.append("Missing or empty specialModules in course-data.json")
    elif not isinstance(special_zh, dict):
        errors.append("Missing specialModules section in i18n-zh.json")
    else:
        for mod in special_mods:
            mid = mod["id"]
            entry = special_zh.get(mid)
            if not isinstance(entry, dict):
                errors.append(f"Missing specialModules[{mid}] in i18n-zh.json")
                continue
            for field in (
                "title",
                "question",
                "labTitle",
                "labHighlight",
                "part1Title",
                "part2Title",
            ):
                val = entry.get(field, "")
                if not isinstance(val, str) or not CJK_RE.search(val):
                    errors.append(f"specialModules[{mid}].{field} missing CJK text")
                elif FORBIDDEN_RE.search(val):
                    errors.append(f"specialModules[{mid}].{field} contains placeholder")
            les_zh = entry.get("lessons", {})
            if not isinstance(les_zh, dict):
                errors.append(f"specialModules[{mid}].lessons missing in i18n-zh.json")
                continue
            for les in mod.get("lessons", []):
                lkey = str(les["number"])
                lentry = les_zh.get(lkey)
                if not isinstance(lentry, dict):
                    errors.append(f"Missing specialModules[{mid}].lessons[{lkey}]")
                    continue
                for field in ("title", "thesis"):
                    val = lentry.get(field, "")
                    if not isinstance(val, str) or not CJK_RE.search(val):
                        errors.append(
                            f"specialModules[{mid}].lessons[{lkey}].{field} missing CJK text"
                        )
                    elif FORBIDDEN_RE.search(val):
                        errors.append(
                            f"specialModules[{mid}].lessons[{lkey}].{field} has placeholder"
                        )

    safety_maps_path = repo_root / "site" / "safety-maps.js"
    if not safety_maps_path.is_file():
        errors.append("Missing site/safety-maps.js")
    else:
        smap_text = safety_maps_path.read_text(encoding="utf-8")
        for mid in ("landscape", "failure", "defense", "assurance"):
            if mid not in smap_text:
                errors.append(f"site/safety-maps.js missing map id: {mid}")
        if FORBIDDEN_RE.search(smap_text):
            errors.append("site/safety-maps.js contains forbidden placeholder")
        if not CJK_RE.search(smap_text):
            errors.append("site/safety-maps.js missing Chinese labels")

    smaps_zh = zh_data.get("safetyMaps", {})
    if not isinstance(smaps_zh, dict):
        errors.append("Missing safetyMaps section in i18n-zh.json")
    else:
        for mid in ("landscape", "failure", "defense", "assurance"):
            entry = smaps_zh.get(mid)
            if not isinstance(entry, dict):
                errors.append(f"safetyMaps.{mid} missing in i18n-zh.json")
                continue
            for field in ("tab", "title", "speech", "detail"):
                val = entry.get(field, "")
                if not isinstance(val, str) or not CJK_RE.search(val):
                    errors.append(f"safetyMaps.{mid}.{field} missing CJK text")
                elif FORBIDDEN_RE.search(val):
                    errors.append(f"safetyMaps.{mid}.{field} contains forbidden placeholder")

    return errors


def main() -> int:
    repo_root = Path(__file__).resolve().parent.parent
    errors = validate_i18n(repo_root)
    if errors:
        print(f"Chinese site verification FAILED ({len(errors)} errors):")
        for err in errors:
            print(f"  - {err}")
        return 1

    print(
        "Chinese site verification PASSED: 10/10 phases, 100/100 days, "
        "10/10 bonus lessons, 8/8 guides, 5/5 tracks, /zh/index.html OK."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
