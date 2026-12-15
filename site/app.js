/* ==========================================================================
   AI Safety in 100 Days — Bilingual Landing Page Interactivity (EN / 中文)
   ========================================================================== */

(function () {
  "use strict";

  const STORAGE_DONE_KEY = "aisafety100_done_days";
  const STORAGE_THEME_KEY = "aisafety100_theme";
  const REPO_URL = "https://github.com/tigerneil/ai-safety-in-100-days";

  const SITE_BASE = (document.documentElement.getAttribute("data-site-base") || ".").replace(/\/$/, "");
  const LANG = document.documentElement.getAttribute("data-lang") === "zh" ? "zh" : "en";

  let courseData = null;
  let zhPack = null;
  let activePhaseFilter = "all";
  let searchQuery = "";
  let expandAll = false;
  let openPhases = new Set([1]);
  let doneDays = new Set();
  let activeTrackId = "ml-safety";

  function tUi(key, fallback, vars) {
    let str = LANG === "zh" && zhPack?.ui?.[key] ? zhPack.ui[key] : fallback;
    if (vars) {
      Object.entries(vars).forEach(([k, v]) => {
        str = str.replaceAll(`{${k}}`, String(v));
      });
    }
    return str;
  }

  function getPhaseLoc(phase) {
    if (LANG === "zh" && zhPack?.phases?.[String(phase.number)]) {
      return { ...phase, ...zhPack.phases[String(phase.number)] };
    }
    return phase;
  }

  function getDayLoc(dayObj) {
    if (LANG === "zh" && zhPack?.days?.[String(dayObj.day)]) {
      return { ...dayObj, ...zhPack.days[String(dayObj.day)] };
    }
    return dayObj;
  }

  function getGuideLoc(guide) {
    if (LANG === "zh" && zhPack?.guides?.[guide.id]) {
      return { ...guide, ...zhPack.guides[guide.id] };
    }
    return guide;
  }

  function getTrackLoc(track) {
    if (LANG === "zh" && zhPack?.tracks?.[track.id]) {
      return { ...track, ...zhPack.tracks[track.id] };
    }
    return track;
  }

  function getSpecialModuleLoc(mod) {
    const loc = LANG === "zh" ? zhPack?.specialModules?.[mod.id] : null;
    if (!loc) return mod;
    const localizedLessons = (mod.lessons || []).map((les) => {
      const lloc = loc.lessons?.[String(les.number)];
      return lloc ? { ...les, ...lloc } : les;
    });
    return {
      ...mod,
      title: loc.title || mod.title,
      question: loc.question || mod.question,
      labTitle: loc.labTitle || mod.labTitle,
      labHighlight: loc.labHighlight || mod.labHighlight,
      part1Title: loc.part1Title || mod.part1Title,
      part2Title: loc.part2Title || mod.part2Title,
      lessons: localizedLessons,
    };
  }

  function readerHref(docPath) {
    const langSuffix = LANG === "zh" ? "&lang=zh" : "";
    return `${SITE_BASE}/reader.html?doc=${encodeURIComponent(docPath)}${langSuffix}`;
  }

  function loadDoneDays() {
    try {
      const raw = localStorage.getItem(STORAGE_DONE_KEY);
      if (!raw) return new Set();
      const parsed = JSON.parse(raw);
      return Array.isArray(parsed) ? new Set(parsed.map(Number)) : new Set();
    } catch (_e) {
      return new Set();
    }
  }

  function saveDoneDays() {
    try {
      localStorage.setItem(STORAGE_DONE_KEY, JSON.stringify([...doneDays].sort((a, b) => a - b)));
    } catch (_e) {}
  }

  function initThemeToggle() {
    const btn = document.getElementById("theme-toggle");
    const label = document.getElementById("theme-label");
    if (!btn || !label) return;

    function syncLabel() {
      const isDark = document.documentElement.getAttribute("data-theme") === "dark";
      label.textContent = isDark ? tUi("themeLight", "Light") : tUi("themeDark", "Dark");
      btn.setAttribute("aria-pressed", String(isDark));
    }

    syncLabel();
    btn.addEventListener("click", () => {
      const isDark = document.documentElement.getAttribute("data-theme") === "dark";
      const next = isDark ? "light" : "dark";
      if (next === "dark") {
        document.documentElement.setAttribute("data-theme", "dark");
      } else {
        document.documentElement.removeAttribute("data-theme");
      }
      try {
        localStorage.setItem(STORAGE_THEME_KEY, next);
      } catch (_e) {}
      syncLabel();
    });
  }

  function escapeHtml(str) {
    return String(str)
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");
  }

  function pad3(n) {
    return String(n).padStart(3, "0");
  }

  /* --------------------------------------------------------------------------
     Progress Bar + Curriculum Explorer
     -------------------------------------------------------------------------- */
  function updateProgressUI() {
    const total = courseData ? courseData.meta.totalDays : 100;
    const count = doneDays.size;
    const pct = Math.round((count / total) * 100);
    const textEl = document.getElementById("progress-text");
    const fillEl = document.getElementById("progress-fill");
    if (textEl) {
      textEl.textContent = tUi("progressText", `${count} / ${total} days complete`, {
        done: count,
        total,
      });
    }
    if (fillEl) fillEl.style.width = `${pct}%`;
  }

  function renderPhaseFilterPills() {
    const wrap = document.getElementById("phase-filter-pills");
    if (!wrap || !courseData) return;
    const allLabel = escapeHtml(tUi("all", "All"));
    let html = `<button type="button" class="filter-pill ${activePhaseFilter === "all" ? "is-active" : ""}" data-phase="all">${allLabel}</button>`;
    courseData.phases.forEach((p) => {
      const active = String(activePhaseFilter) === String(p.number);
      html += `<button type="button" class="filter-pill ${active ? "is-active" : ""}" data-phase="${p.number}">P${p.number}</button>`;
    });
    wrap.innerHTML = html;

    wrap.querySelectorAll(".filter-pill").forEach((pill) => {
      pill.addEventListener("click", () => {
        const val = pill.getAttribute("data-phase");
        activePhaseFilter = val === "all" ? "all" : Number(val);
        if (activePhaseFilter !== "all") {
          openPhases.add(activePhaseFilter);
        }
        renderPhaseFilterPills();
        renderCurriculumList();
      });
    });
  }

  function renderCurriculumList() {
    const container = document.getElementById("phase-list");
    if (!container || !courseData) return;

    const q = searchQuery.trim().toLowerCase();
    const filteredPhases = courseData.phases.filter(
      (p) => activePhaseFilter === "all" || p.number === activePhaseFilter
    );

    let html = "";
    let totalShownDays = 0;

    filteredPhases.forEach((rawPhase) => {
      const phase = getPhaseLoc(rawPhase);
      const phaseDays = courseData.days.filter((rawDay) => {
        if (rawDay.phase !== phase.number) return false;
        if (!q) return true;
        const locDay = getDayLoc(rawDay);
        return (
          locDay.title.toLowerCase().includes(q) ||
          locDay.thesis.toLowerCase().includes(q) ||
          rawDay.title.toLowerCase().includes(q) ||
          rawDay.thesis.toLowerCase().includes(q) ||
          `day ${rawDay.day}`.includes(q) ||
          `第 ${rawDay.day} 天`.includes(q) ||
          `第${rawDay.day}天`.includes(q) ||
          pad3(rawDay.day).includes(q) ||
          phase.title.toLowerCase().includes(q) ||
          rawPhase.title.toLowerCase().includes(q)
        );
      });

      if (phaseDays.length === 0) return;
      totalShownDays += phaseDays.length;

      const phaseAllDays = courseData.days.filter((d) => d.phase === phase.number);
      const phaseDoneCount = phaseAllDays.filter((d) => doneDays.has(d.day)).length;
      const isOpen = Boolean(q) || expandAll || activePhaseFilter !== "all" || openPhases.has(phase.number);

      const badgeText =
        LANG === "zh"
          ? `第 ${String(phase.number).padStart(2, "0")} 阶段 · D${phase.dayStart}–${phase.dayEnd}`
          : `PHASE ${String(phase.number).padStart(2, "0")} · D${phase.dayStart}–${phase.dayEnd}`;

      html += `
        <article class="phase-block ${isOpen ? "is-open" : ""}" data-phase-num="${phase.number}">
          <button type="button" class="phase-trigger" aria-expanded="${isOpen}" id="phase-toggle-${phase.number}">
            <span class="phase-badge">${escapeHtml(badgeText)}</span>
            <span class="phase-heading-wrap">
              <h3 class="phase-title">${escapeHtml(phase.title)}</h3>
              <p class="phase-question">${escapeHtml(phase.question)}</p>
            </span>
            <span class="phase-meta-right">
              <span class="tabular">${phaseDoneCount}/10</span>
              <span class="chevron" aria-hidden="true">›</span>
            </span>
          </button>

          <div class="phase-body">
            <div class="phase-subbar">
              <span><strong>${escapeHtml(tUi("capstoneLabel", "Capstone:"))}</strong> ${escapeHtml(phase.labTitle)}</span>
              <div class="phase-sublinks">
                <a class="text-link" href="${readerHref(phase.overviewDoc)}">${escapeHtml(tUi("phaseOverview", "Phase Overview"))}</a>
                <a class="text-link" href="${readerHref(phase.labDoc)}">${escapeHtml(tUi("labGuide", `Lab Guide (${phase.labTests} tests)`, { tests: phase.labTests }))}</a>
              </div>
            </div>

            <ul class="day-rows">
              ${phaseDays
                .map((rawDay) => {
                  const d = getDayLoc(rawDay);
                  const isDone = doneDays.has(d.day);
                  const isCapstone = d.day % 10 === 0;
                  const dayHeading =
                    LANG === "zh"
                      ? `第 ${d.day} 天：${d.title}`
                      : `Day ${d.day}: ${d.title}`;
                  const wordLabel = `${d.wordCount.toLocaleString()} ${tUi("wordUnit", "words")}`;
                  const cbAria = tUi("markCheckboxLabel", `Mark Day ${d.day} complete`, { day: d.day });
                  return `
                    <li class="day-row ${isDone ? "is-done" : ""} ${isCapstone ? "is-capstone" : ""}">
                      <input
                        type="checkbox"
                        class="day-check"
                        id="check-day-${d.day}"
                        data-day="${d.day}"
                        ${isDone ? "checked" : ""}
                        aria-label="${escapeHtml(cbAria)}"
                      >
                      <span class="day-num tabular">${pad3(d.day)}</span>
                      <div class="day-content">
                        <a class="day-link" href="${readerHref(d.doc)}">
                          ${escapeHtml(dayHeading)}
                        </a>
                        <p class="day-thesis">${escapeHtml(d.thesis)}</p>
                      </div>
                      <span class="day-stats tabular">${escapeHtml(wordLabel)}</span>
                    </li>
                  `;
                })
                .join("")}
            </ul>
          </div>
        </article>
      `;
    });

    if (totalShownDays === 0) {
      const emptyMsg = tUi(
        "emptySearch",
        `No lessons match "${searchQuery}". Try clearing the filter or searching another concept.`,
        { query: escapeHtml(searchQuery) }
      );
      container.innerHTML = `<div class="empty-state">${emptyMsg}</div>`;
      return;
    }

    container.innerHTML = html;

    container.querySelectorAll(".phase-trigger").forEach((btn) => {
      btn.addEventListener("click", () => {
        const block = btn.closest(".phase-block");
        const pNum = Number(block.getAttribute("data-phase-num"));
        const willOpen = !block.classList.contains("is-open");
        block.classList.toggle("is-open", willOpen);
        btn.setAttribute("aria-expanded", String(willOpen));
        if (willOpen) {
          openPhases.add(pNum);
        } else {
          openPhases.delete(pNum);
          expandAll = false;
          const expBtn = document.getElementById("toggle-expand-all");
          if (expBtn) expBtn.textContent = tUi("expandAll", "Expand All Phases");
        }
      });
    });

    container.querySelectorAll(".day-check").forEach((cb) => {
      cb.addEventListener("change", () => {
        const dayNum = Number(cb.getAttribute("data-day"));
        const row = cb.closest(".day-row");
        if (cb.checked) {
          doneDays.add(dayNum);
        } else {
          doneDays.delete(dayNum);
        }
        if (row) row.classList.toggle("is-done", cb.checked);
        saveDoneDays();
        updateProgressUI();
        window.dispatchEvent(new CustomEvent("aisafety:progress-updated"));

        const block = cb.closest(".phase-block");
        if (block) {
          const pNum = Number(block.getAttribute("data-phase-num"));
          const pDays = courseData.days.filter((d) => d.phase === pNum);
          const cnt = pDays.filter((d) => doneDays.has(d.day)).length;
          const badge = block.querySelector(".phase-meta-right .tabular");
          if (badge) badge.textContent = `${cnt}/10`;
        }
      });
    });
  }

  function initCurriculumControls() {
    const searchInput = document.getElementById("day-search");
    const clearBtn = document.getElementById("day-search-clear");
    const expandBtn = document.getElementById("toggle-expand-all");
    const resetBtn = document.getElementById("reset-progress-btn");

    if (searchInput && clearBtn) {
      searchInput.addEventListener("input", () => {
        searchQuery = searchInput.value;
        clearBtn.classList.toggle("is-visible", searchQuery.length > 0);
        renderCurriculumList();
      });
      clearBtn.addEventListener("click", () => {
        searchInput.value = "";
        searchQuery = "";
        clearBtn.classList.remove("is-visible");
        renderCurriculumList();
        searchInput.focus();
      });
    }

    if (expandBtn) {
      expandBtn.addEventListener("click", () => {
        expandAll = !expandAll;
        if (expandAll) {
          courseData.phases.forEach((p) => openPhases.add(p.number));
          expandBtn.textContent = tUi("collapseAll", "Collapse All Phases");
        } else {
          openPhases = new Set([1]);
          expandBtn.textContent = tUi("expandAll", "Expand All Phases");
        }
        renderCurriculumList();
      });
    }

    if (resetBtn) {
      resetBtn.addEventListener("click", () => {
        doneDays = new Set();
        saveDoneDays();
        updateProgressUI();
        renderCurriculumList();
        window.dispatchEvent(new CustomEvent("aisafety:progress-updated"));
      });
    }

    window.addEventListener("aisafety:focus-phase", (ev) => {
      const pNum = Number(ev?.detail?.phase);
      if (!pNum) return;
      activePhaseFilter = pNum;
      openPhases.add(pNum);
      if (searchInput) searchInput.value = "";
      if (clearBtn) clearBtn.classList.remove("is-visible");
      searchQuery = "";
      renderPhaseFilterPills();
      renderCurriculumList();
      const target = document.getElementById("curriculum");
      if (target) target.scrollIntoView({ behavior: "smooth" });
    });
  }

  /* --------------------------------------------------------------------------
     Capstone Labs Grid + Copy Buttons
     -------------------------------------------------------------------------- */
  function attachCopyHandler(btn, textToCopy, defaultText) {
    btn.addEventListener("click", async () => {
      try {
        await navigator.clipboard.writeText(textToCopy);
        btn.textContent = tUi("copied", "Copied");
        setTimeout(() => {
          btn.textContent = defaultText;
        }, 1500);
      } catch (_e) {
        btn.textContent = tUi("copyManual", "Copy manually");
      }
    });
  }

  function renderSpecialModule() {
    const host = document.getElementById("special-module-card");
    if (!host || !courseData) return;

    const mods = courseData.specialModules || [];
    if (mods.length === 0) {
      host.innerHTML = "";
      return;
    }

    const badgeText = tUi("specialModuleBadge", "SPECIAL EXTENSION · 10 LESSONS");
    const overviewLabel = tUi("specialModuleOverview", "Module Overview →");
    const labLabel = tUi("specialModuleLabLabel", "Bonus Lab README →");
    const copyLabel = tUi("copy", "Copy");
    const wordUnit = tUi("wordUnit", "w");

    host.innerHTML = mods
      .map((rawMod) => {
        const mod = getSpecialModuleLoc(rawMod);
        const lessons = mod.lessons || [];
        const part1 = lessons.filter((l) => l.part === 1);
        const part2 = lessons.filter((l) => l.part === 2);

        const renderPartRows = (rows, codeCls) =>
          rows
            .map(
              (l) => `
              <li class="special-lesson-row">
                <span class="special-lesson-code ${codeCls}">${escapeHtml(l.code)}</span>
                <div class="special-lesson-body">
                  <a class="special-lesson-title" href="${readerHref(l.doc)}">${escapeHtml(l.title)}</a>
                  <p class="special-lesson-thesis">${escapeHtml(l.thesis || "")}</p>
                </div>
                <span class="special-lesson-words tabular">${l.wordCount.toLocaleString()} ${escapeHtml(wordUnit)}</span>
              </li>
            `
            )
            .join("");

        return `
          <article class="special-module-card">
            <div class="special-module-head">
              <div class="special-module-meta">
                <span class="special-module-badge">${escapeHtml(badgeText)}</span>
                <h3 class="special-module-name">${escapeHtml(mod.title)}</h3>
                <p class="special-module-question">${escapeHtml(mod.question)}</p>
              </div>
              <div class="special-module-actions">
                <div class="cli-bar">
                  <code>${escapeHtml(mod.cliCommand)}</code>
                  <button type="button" class="copy-btn" data-cli="${escapeHtml(mod.cliCommand)}">${escapeHtml(copyLabel)}</button>
                </div>
                <div class="special-module-links">
                  <a class="text-link" href="${readerHref(mod.overviewDoc)}">${escapeHtml(overviewLabel)}</a>
                  <a class="text-link" href="${readerHref(mod.labDoc)}">${escapeHtml(labLabel)}</a>
                </div>
              </div>
            </div>
            <div class="special-module-columns">
              <div class="special-part">
                <h4 class="special-part-title">${escapeHtml(mod.part1Title || "Part I · AI Cybersecurity (M01–M05)")}</h4>
                <ul class="special-lesson-list">
                  ${renderPartRows(part1, "is-part1")}
                </ul>
              </div>
              <div class="special-part">
                <h4 class="special-part-title">${escapeHtml(mod.part2Title || "Part II · Post-Quantum Cryptography (M06–M10)")}</h4>
                <ul class="special-lesson-list">
                  ${renderPartRows(part2, "is-part2")}
                </ul>
              </div>
            </div>
          </article>
        `;
      })
      .join("");

    host.querySelectorAll("button[data-cli]").forEach((btn) => {
      attachCopyHandler(btn, btn.getAttribute("data-cli"), copyLabel);
    });
  }

  function renderLabsGrid() {
    const grid = document.getElementById("labs-grid");
    if (!grid || !courseData) return;

    const copyLabel = tUi("copy", "Copy");
    const readLabLabel = tUi("readLabGuide", "Read Lab Guide →");
    const sourceLabel = tUi("source", "Source ↗");

    const phaseCards = courseData.phases
      .map((rawPhase) => {
        const p = getPhaseLoc(rawPhase);
        const sourceUrl = `${REPO_URL}/tree/master/labs/${p.labSlug}`;
        const phaseTag =
          LANG === "zh"
            ? `第 ${String(p.number).padStart(2, "0")} 阶段 · 第 ${p.dayEnd} 天`
            : `PHASE ${String(p.number).padStart(2, "0")} · DAY ${p.dayEnd}`;
        const testsBadge = tUi("testsBadge", `${p.labTests} pytest checks`, { tests: p.labTests });
        const drillLabel = tUi("dayDrill", `Day ${p.dayEnd} Drill`, { day: p.dayEnd });
        return `
          <article class="lab-entry">
            <div>
              <div class="lab-top">
                <span class="lab-phase-tag">${escapeHtml(phaseTag)}</span>
                <span class="lab-tests-tag tabular">${escapeHtml(testsBadge)}</span>
              </div>
              <h3 class="lab-title">${escapeHtml(p.labTitle)}</h3>
              <p class="lab-desc">${escapeHtml(p.labHighlight)}</p>
            </div>
            <div style="display:flex;flex-direction:column;gap:0.75rem;">
              <div class="cli-bar">
                <code>${escapeHtml(p.cliCommand)}</code>
                <button type="button" class="copy-btn" data-cli="${escapeHtml(p.cliCommand)}">${escapeHtml(copyLabel)}</button>
              </div>
              <div class="lab-links">
                <a class="text-link" href="${readerHref(p.labDoc)}">${escapeHtml(readLabLabel)}</a>
                <a class="text-link" href="${readerHref(`curriculum/${p.slug}/day-${pad3(p.dayEnd)}.md`)}">${escapeHtml(drillLabel)}</a>
                <a class="text-link" href="${escapeHtml(sourceUrl)}" target="_blank" rel="noopener noreferrer">${escapeHtml(sourceLabel)}</a>
              </div>
            </div>
          </article>
        `;
      })
      .join("");

    const bonusCards = (courseData.specialModules || [])
      .map((rawMod) => {
        const mod = getSpecialModuleLoc(rawMod);
        const sourceUrl = `${REPO_URL}/tree/master/labs/${mod.labSlug}`;
        const badgeTag = tUi("specialModuleBadge", "SPECIAL MODULE · BONUS LAB");
        const testsBadge = tUi("testsBadge", `${mod.labTests} pytest checks`, { tests: mod.labTests });
        const lessons = mod.lessons || [];
        const capstone = lessons[lessons.length - 1];
        const capstoneLabel =
          LANG === "zh" ? "M10 专题压轴演练" : "M10 Capstone Drill";
        return `
          <article class="lab-entry is-bonus">
            <div>
              <div class="lab-top">
                <span class="lab-phase-tag">${escapeHtml(badgeTag)}</span>
                <span class="lab-tests-tag tabular">${escapeHtml(testsBadge)}</span>
              </div>
              <h3 class="lab-title">${escapeHtml(mod.labTitle)}</h3>
              <p class="lab-desc">${escapeHtml(mod.labHighlight)}</p>
            </div>
            <div style="display:flex;flex-direction:column;gap:0.75rem;">
              <div class="cli-bar">
                <code>${escapeHtml(mod.cliCommand)}</code>
                <button type="button" class="copy-btn" data-cli="${escapeHtml(mod.cliCommand)}">${escapeHtml(copyLabel)}</button>
              </div>
              <div class="lab-links">
                <a class="text-link" href="${readerHref(mod.labDoc)}">${escapeHtml(readLabLabel)}</a>
                ${
                  capstone
                    ? `<a class="text-link" href="${readerHref(capstone.doc)}">${escapeHtml(capstoneLabel)}</a>`
                    : ""
                }
                <a class="text-link" href="${escapeHtml(sourceUrl)}" target="_blank" rel="noopener noreferrer">${escapeHtml(sourceLabel)}</a>
              </div>
            </div>
          </article>
        `;
      })
      .join("");

    grid.innerHTML = phaseCards + bonusCards;

    grid.querySelectorAll("button[data-cli]").forEach((btn) => {
      attachCopyHandler(btn, btn.getAttribute("data-cli"), copyLabel);
    });
  }

  /* --------------------------------------------------------------------------
     Study Tracks Tabs & Guides Ledger
     -------------------------------------------------------------------------- */
  function renderTracksSection() {
    const tabsEl = document.getElementById("track-tabs");
    const panelEl = document.getElementById("track-panel");
    const guidesEl = document.getElementById("guides-ledger");
    if (!tabsEl || !panelEl || !guidesEl || !courseData) return;

    const localizedTracks = courseData.tracks.map(getTrackLoc);

    tabsEl.innerHTML = localizedTracks
      .map(
        (t) => `
          <button
            type="button"
            class="track-tab ${t.id === activeTrackId ? "is-active" : ""}"
            id="track-tab-${escapeHtml(t.id)}"
            data-track="${escapeHtml(t.id)}"
            role="tab"
            aria-selected="${t.id === activeTrackId}"
          >${escapeHtml(t.shortLabel)}</button>
        `
      )
      .join("");

    const activeTrack = localizedTracks.find((t) => t.id === activeTrackId) || localizedTracks[0];
    panelEl.innerHTML = `
      <div>
        <h3>${escapeHtml(activeTrack.title)}</h3>
        <p class="track-roles"><strong>${escapeHtml(tUi("targetRolesLabel", "Target Roles:"))}</strong> ${escapeHtml(activeTrack.targetRoles)}</p>
        <div class="aside-label">${escapeHtml(tUi("deepDiveLabel", "Deep-Dive Priority Sequence"))}</div>
        <ul class="track-list">
          ${activeTrack.deepPhases.map((item) => `<li>${escapeHtml(item)}</li>`).join("")}
        </ul>
      </div>
      <div class="track-aside">
        <div>
          <div class="aside-label">${escapeHtml(tUi("flagshipLabsLabel", "Flagship Labs to Extend"))}</div>
          <div class="lab-chip-list">
            ${activeTrack.flagshipLabs
              .map(
                (slug) =>
                  `<a class="lab-chip" href="${readerHref(`labs/${slug}/README.md`)}">${escapeHtml(slug)}</a>`
              )
              .join("")}
          </div>
        </div>
        <div>
          <div class="aside-label">${escapeHtml(tUi("proofOfWorkLabel", "Signature Proof-of-Work"))}</div>
          <p class="lab-desc" style="margin:0;">${escapeHtml(activeTrack.proofOfWork)}</p>
        </div>
        <div>
          <a class="text-link" href="${readerHref("guides/STUDY_TRACKS.md")}">${escapeHtml(tUi("readTrackSchedules", "Read Full Track Schedules →"))}</a>
        </div>
      </div>
    `;

    tabsEl.querySelectorAll(".track-tab").forEach((btn) => {
      btn.addEventListener("click", () => {
        activeTrackId = btn.getAttribute("data-track");
        renderTracksSection();
      });
    });

    const readGuideLabel = tUi("readGuide", "Read Guide →");
    guidesEl.innerHTML = courseData.guides
      .filter((g) => g.id !== "labs" && g.id !== "syllabus")
      .map(getGuideLoc)
      .map(
        (g) => `
          <a class="guide-item" href="${readerHref(g.doc)}">
            <div>
              <span class="guide-tag">${escapeHtml(g.tag)}</span>
              <h3 class="guide-title">${escapeHtml(g.title)}</h3>
              <p class="guide-desc">${escapeHtml(g.description)}</p>
            </div>
            <span class="text-link" style="font-size:0.83rem;margin-top:0.4rem;">${escapeHtml(readGuideLabel)}</span>
          </a>
        `
      )
      .join("");
  }

  function hydrateMetaStats() {
    if (!courseData) return;
    const m = courseData.meta;
    const wordsK = (m.totalWords / 1000).toFixed(1) + "k";
    const elDays = document.getElementById("stat-days");
    const elWords = document.getElementById("stat-words");
    const elLabs = document.getElementById("stat-labs");
    const elTests = document.getElementById("stat-tests");
    const telTests = document.getElementById("telemetry-tests");
    if (elDays) elDays.textContent = String(m.totalDays);
    if (elWords) elWords.textContent = wordsK;
    if (elLabs) elLabs.textContent = String(m.totalLabs);
    if (elTests) elTests.textContent = String(m.totalTests);
    if (telTests) {
      telTests.textContent =
        LANG === "zh"
          ? `${m.totalTests} / ${m.totalTests} 通过`
          : `${m.totalTests} / ${m.totalTests} passing`;
    }
  }

  async function boot() {
    doneDays = loadDoneDays();

    try {
      const fetches = [fetch(`${SITE_BASE}/site/course-data.json`)];
      if (LANG === "zh") {
        fetches.push(fetch(`${SITE_BASE}/site/i18n-zh.json`));
      }
      const resps = await Promise.all(fetches);
      if (!resps[0].ok) throw new Error(`HTTP ${resps[0].status}`);
      courseData = await resps[0].json();
      if (LANG === "zh" && resps[1] && resps[1].ok) {
        zhPack = await resps[1].json();
      }
    } catch (err) {
      initThemeToggle();
      const list = document.getElementById("phase-list");
      if (list) {
        list.innerHTML = `<div class="empty-state">Unable to load course index (${escapeHtml(err.message)}).</div>`;
      }
      return;
    }

    initThemeToggle();

    const copyQuickBtn = document.getElementById("copy-quickstart-btn");
    const quickCode = document.getElementById("quickstart-code");
    if (copyQuickBtn && quickCode) {
      attachCopyHandler(copyQuickBtn, quickCode.textContent, tUi("copyCommands", "Copy commands"));
    }

    hydrateMetaStats();
    updateProgressUI();
    renderPhaseFilterPills();
    initCurriculumControls();
    renderCurriculumList();
    renderSpecialModule();
    renderLabsGrid();
    renderTracksSection();
  }

  document.addEventListener("DOMContentLoaded", boot);
})();
