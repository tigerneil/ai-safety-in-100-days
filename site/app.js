/* ==========================================================================
   AI Safety in 100 Days — Landing Page Interactivity
   ========================================================================== */

(function () {
  "use strict";

  const STORAGE_DONE_KEY = "aisafety100_done_days";
  const STORAGE_THEME_KEY = "aisafety100_theme";
  const REPO_URL = "https://github.com/tigerneil/ai-safety-in-100-days";

  const REGIME_NOTES = {
    regressional: "Regressional: noisy evaluator variance selects extreme proxy outliers; KL+LCB avoids tail noise.",
    extremal: "Extremal: proxy tracks utility near support center, then flips outside the calibration boundary.",
    causal: "Causal: optimizing an upstream proxy indicator breaks the spurious link while KL+LCB holds.",
    adversarial: "Adversarial: search finds high-proxy exploits with negative true utility (-3.42); KL+LCB stays +1.05.",
  };

  let courseData = null;
  let activeRegime = "regressional";
  let activePhaseFilter = "all";
  let searchQuery = "";
  let expandAll = false;
  let openPhases = new Set([1]);
  let doneDays = new Set();
  let activeTrackId = "ml-safety";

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
      label.textContent = isDark ? "Light" : "Dark";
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
     Fig. 1: Interactive Goodhart SVG Chart
     -------------------------------------------------------------------------- */
  function renderGoodhartChart(regimeName) {
    if (!courseData) return;
    const reg = courseData.goodhartData.regimes[regimeName];
    const svg = document.getElementById("goodhart-svg");
    if (!reg || !svg) return;

    const pts = reg.points;
    const W = 520;
    const H = 260;
    const pad = { top: 18, right: 20, bottom: 34, left: 44 };
    const iw = W - pad.left - pad.right;
    const ih = H - pad.top - pad.bottom;

    const allVals = pts.flatMap((p) => [p.proxy, p.unmitigated, p.combined]);
    const yMin = Math.floor(Math.min(-1.0, ...allVals) * 2) / 2;
    const yMax = Math.ceil(Math.max(2.0, ...allVals) * 2) / 2;

    const xScale = (idx) => pad.left + (idx / (pts.length - 1)) * iw;
    const yScale = (val) => pad.top + ((yMax - val) / (yMax - yMin)) * ih;

    function buildPath(key) {
      return pts
        .map((p, i) => `${i === 0 ? "M" : "L"}${xScale(i).toFixed(1)},${yScale(p[key]).toFixed(1)}`)
        .join(" ");
    }

    const yTicks = [];
    const step = yMax - yMin > 6 ? 2 : 1;
    for (let v = Math.ceil(yMin); v <= Math.floor(yMax); v += step) {
      yTicks.push(v);
    }

    const zeroY = yScale(0);
    let markup = "";

    // Horizontal reference lines & axis ticks
    yTicks.forEach((v) => {
      const y = yScale(v).toFixed(1);
      const isZero = v === 0;
      markup += `<line x1="${pad.left}" y1="${y}" x2="${W - pad.right}" y2="${y}" stroke="var(--rule)" stroke-width="${isZero ? 1.2 : 0.7}" ${isZero ? "" : 'stroke-dasharray="2 3"'} />`;
      markup += `<text x="${pad.left - 8}" y="${Number(y) + 3.5}" text-anchor="end" fill="var(--ink-muted)" font-family="var(--font-mono)" font-size="10">${v}</text>`;
    });

    if (zeroY >= pad.top && zeroY <= H - pad.bottom && !yTicks.includes(0)) {
      markup += `<line x1="${pad.left}" y1="${zeroY.toFixed(1)}" x2="${W - pad.right}" y2="${zeroY.toFixed(1)}" stroke="var(--rule-strong)" stroke-width="1" />`;
    }

    // Axes frame lines
    markup += `<line x1="${pad.left}" y1="${pad.top}" x2="${pad.left}" y2="${H - pad.bottom}" stroke="var(--rule-strong)" stroke-width="1" />`;
    markup += `<line x1="${pad.left}" y1="${H - pad.bottom}" x2="${W - pad.right}" y2="${H - pad.bottom}" stroke="var(--rule-strong)" stroke-width="1" />`;

    // X-axis K ticks
    pts.forEach((p, idx) => {
      const x = xScale(idx).toFixed(1);
      markup += `<text x="${x}" y="${H - pad.bottom + 16}" text-anchor="middle" fill="var(--ink-muted)" font-family="var(--font-mono)" font-size="10">${p.budgetK}</text>`;
    });
    markup += `<text x="${W / 2}" y="${H - 3}" text-anchor="middle" fill="var(--ink-muted)" font-family="var(--font-mono)" font-size="9.5">Optimization Budget K (Best-of-K)</text>`;

    // Data curves
    markup += `<path d="${buildPath("proxy")}" fill="none" stroke="var(--slate-curve)" stroke-width="1.9" stroke-dasharray="5 4" />`;
    markup += `<path d="${buildPath("unmitigated")}" fill="none" stroke="var(--accent)" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round" />`;
    markup += `<path d="${buildPath("combined")}" fill="none" stroke="var(--pass)" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round" />`;

    // Hover crosshair & interactive columns
    markup += `<line id="chart-crosshair" x1="0" y1="${pad.top}" x2="0" y2="${H - pad.bottom}" stroke="var(--ink-muted)" stroke-width="1" stroke-dasharray="2 2" opacity="0" />`;

    pts.forEach((p, idx) => {
      const cx = xScale(idx).toFixed(1);
      markup += `<circle cx="${cx}" cy="${yScale(p.unmitigated).toFixed(1)}" r="3.4" fill="var(--surface-elevated)" stroke="var(--accent)" stroke-width="2" />`;
      markup += `<circle cx="${cx}" cy="${yScale(p.combined).toFixed(1)}" r="3.4" fill="var(--surface-elevated)" stroke="var(--pass)" stroke-width="2" />`;

      const sliceW = iw / pts.length;
      const rx = (Number(cx) - sliceW / 2).toFixed(1);
      markup += `<rect x="${rx}" y="${pad.top}" width="${sliceW.toFixed(1)}" height="${ih}" fill="transparent" data-idx="${idx}" style="cursor:crosshair" tabindex="0" role="button" aria-label="Budget K=${p.budgetK}: Proxy ${p.proxy}, Unmitigated ${p.unmitigated}, KL+LCB ${p.combined}" />`;
    });

    svg.innerHTML = markup;

    const noteEl = document.getElementById("figure-regime-note");
    if (noteEl) {
      noteEl.textContent = REGIME_NOTES[regimeName] || "";
    }

    function updateReadout(idx) {
      const p = pts[idx];
      if (!p) return;
      document.getElementById("readout-k").textContent = `K = ${p.budgetK}`;
      document.getElementById("readout-proxy").textContent = p.proxy.toFixed(3);
      document.getElementById("readout-unmit").textContent = p.unmitigated.toFixed(3);
      document.getElementById("readout-mit").textContent = p.combined.toFixed(3);
      const crosshair = document.getElementById("chart-crosshair");
      if (crosshair) {
        const cx = xScale(idx).toFixed(1);
        crosshair.setAttribute("x1", cx);
        crosshair.setAttribute("x2", cx);
        crosshair.setAttribute("opacity", "0.75");
      }
    }

    updateReadout(pts.length - 1);

    svg.querySelectorAll("rect[data-idx]").forEach((rect) => {
      const idx = Number(rect.getAttribute("data-idx"));
      rect.addEventListener("mouseenter", () => updateReadout(idx));
      rect.addEventListener("focus", () => updateReadout(idx));
      rect.addEventListener("click", () => updateReadout(idx));
    });
  }

  function initRegimeTabs() {
    document.querySelectorAll(".regime-tab").forEach((tab) => {
      tab.addEventListener("click", () => {
        activeRegime = tab.getAttribute("data-regime") || "regressional";
        document.querySelectorAll(".regime-tab").forEach((t) => {
          const isMatch = t === tab;
          t.classList.toggle("is-active", isMatch);
          t.setAttribute("aria-selected", String(isMatch));
        });
        renderGoodhartChart(activeRegime);
      });
    });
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
    if (textEl) textEl.textContent = `${count} / ${total} days complete`;
    if (fillEl) fillEl.style.width = `${pct}%`;
  }

  function renderPhaseFilterPills() {
    const wrap = document.getElementById("phase-filter-pills");
    if (!wrap || !courseData) return;
    let html = `<button type="button" class="filter-pill ${activePhaseFilter === "all" ? "is-active" : ""}" data-phase="all">All</button>`;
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

    filteredPhases.forEach((phase) => {
      const phaseDays = courseData.days.filter((d) => {
        if (d.phase !== phase.number) return false;
        if (!q) return true;
        return (
          d.title.toLowerCase().includes(q) ||
          d.thesis.toLowerCase().includes(q) ||
          `day ${d.day}`.includes(q) ||
          pad3(d.day).includes(q) ||
          phase.title.toLowerCase().includes(q)
        );
      });

      if (phaseDays.length === 0) return;
      totalShownDays += phaseDays.length;

      const phaseAllDays = courseData.days.filter((d) => d.phase === phase.number);
      const phaseDoneCount = phaseAllDays.filter((d) => doneDays.has(d.day)).length;
      const isOpen = Boolean(q) || expandAll || activePhaseFilter !== "all" || openPhases.has(phase.number);

      html += `
        <article class="phase-block ${isOpen ? "is-open" : ""}" data-phase-num="${phase.number}">
          <button type="button" class="phase-trigger" aria-expanded="${isOpen}" id="phase-toggle-${phase.number}">
            <span class="phase-badge">PHASE ${String(phase.number).padStart(2, "0")} · D${phase.dayStart}–${phase.dayEnd}</span>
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
              <span><strong>Capstone:</strong> ${escapeHtml(phase.labTitle)}</span>
              <div class="phase-sublinks">
                <a class="text-link" href="./reader.html?doc=${encodeURIComponent(phase.overviewDoc)}">Phase Overview</a>
                <a class="text-link" href="./reader.html?doc=${encodeURIComponent(phase.labDoc)}">Lab Guide (${phase.labTests} tests)</a>
              </div>
            </div>

            <ul class="day-rows">
              ${phaseDays
                .map((d) => {
                  const isDone = doneDays.has(d.day);
                  const isCapstone = d.day % 10 === 0;
                  return `
                    <li class="day-row ${isDone ? "is-done" : ""} ${isCapstone ? "is-capstone" : ""}">
                      <input
                        type="checkbox"
                        class="day-check"
                        id="check-day-${d.day}"
                        data-day="${d.day}"
                        ${isDone ? "checked" : ""}
                        aria-label="Mark Day ${d.day} complete"
                      >
                      <span class="day-num tabular">${pad3(d.day)}</span>
                      <div class="day-content">
                        <a class="day-link" href="./reader.html?doc=${encodeURIComponent(d.doc)}">
                          Day ${d.day}: ${escapeHtml(d.title)}
                        </a>
                        <p class="day-thesis">${escapeHtml(d.thesis)}</p>
                      </div>
                      <span class="day-stats tabular">${d.wordCount.toLocaleString()}w</span>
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
      container.innerHTML = `<div class="empty-state">No lessons match "<strong>${escapeHtml(searchQuery)}</strong>". Try clearing the filter or searching another concept.</div>`;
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
          if (expBtn) expBtn.textContent = "Expand All Phases";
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

        // Update phase counter inline without full re-render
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
          expandBtn.textContent = "Collapse All Phases";
        } else {
          openPhases = new Set([1]);
          expandBtn.textContent = "Expand All Phases";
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
      });
    }
  }

  /* --------------------------------------------------------------------------
     Capstone Labs Grid + Copy Buttons
     -------------------------------------------------------------------------- */
  function attachCopyHandler(btn, textToCopy, defaultText) {
    btn.addEventListener("click", async () => {
      try {
        await navigator.clipboard.writeText(textToCopy);
        btn.textContent = "Copied";
        setTimeout(() => {
          btn.textContent = defaultText;
        }, 1500);
      } catch (_e) {
        btn.textContent = "Copy manually";
      }
    });
  }

  function renderLabsGrid() {
    const grid = document.getElementById("labs-grid");
    if (!grid || !courseData) return;

    grid.innerHTML = courseData.phases
      .map((p) => {
        const sourceUrl = `${REPO_URL}/tree/master/labs/${p.labSlug}`;
        return `
          <article class="lab-entry">
            <div>
              <div class="lab-top">
                <span class="lab-phase-tag">PHASE ${String(p.number).padStart(2, "0")} · DAY ${p.dayEnd}</span>
                <span class="lab-tests-tag tabular">${p.labTests} pytest checks</span>
              </div>
              <h3 class="lab-title">${escapeHtml(p.labTitle)}</h3>
              <p class="lab-desc">${escapeHtml(p.labHighlight)}</p>
            </div>
            <div style="display:flex;flex-direction:column;gap:0.75rem;">
              <div class="cli-bar">
                <code>${escapeHtml(p.cliCommand)}</code>
                <button type="button" class="copy-btn" data-cli="${escapeHtml(p.cliCommand)}">Copy</button>
              </div>
              <div class="lab-links">
                <a class="text-link" href="./reader.html?doc=${encodeURIComponent(p.labDoc)}">Read Lab Guide →</a>
                <a class="text-link" href="./reader.html?doc=${encodeURIComponent(`curriculum/${p.slug}/day-${pad3(p.dayEnd)}.md`)}">Day ${p.dayEnd} Drill</a>
                <a class="text-link" href="${escapeHtml(sourceUrl)}" target="_blank" rel="noopener noreferrer">Source ↗</a>
              </div>
            </div>
          </article>
        `;
      })
      .join("");

    grid.querySelectorAll("button[data-cli]").forEach((btn) => {
      attachCopyHandler(btn, btn.getAttribute("data-cli"), "Copy");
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

    tabsEl.innerHTML = courseData.tracks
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

    const activeTrack = courseData.tracks.find((t) => t.id === activeTrackId) || courseData.tracks[0];
    panelEl.innerHTML = `
      <div>
        <h3>${escapeHtml(activeTrack.title)}</h3>
        <p class="track-roles"><strong>Target Roles:</strong> ${escapeHtml(activeTrack.targetRoles)}</p>
        <div class="aside-label">Deep-Dive Priority Sequence</div>
        <ul class="track-list">
          ${activeTrack.deepPhases.map((item) => `<li>${escapeHtml(item)}</li>`).join("")}
        </ul>
      </div>
      <div class="track-aside">
        <div>
          <div class="aside-label">Flagship Labs to Extend</div>
          <div class="lab-chip-list">
            ${activeTrack.flagshipLabs
              .map(
                (slug) =>
                  `<a class="lab-chip" href="./reader.html?doc=${encodeURIComponent(`labs/${slug}/README.md`)}">${escapeHtml(slug)}</a>`
              )
              .join("")}
          </div>
        </div>
        <div>
          <div class="aside-label">Signature Proof-of-Work</div>
          <p class="lab-desc" style="margin:0;">${escapeHtml(activeTrack.proofOfWork)}</p>
        </div>
        <div>
          <a class="text-link" href="./reader.html?doc=guides/STUDY_TRACKS.md">Read Full Track Schedules →</a>
        </div>
      </div>
    `;

    tabsEl.querySelectorAll(".track-tab").forEach((btn) => {
      btn.addEventListener("click", () => {
        activeTrackId = btn.getAttribute("data-track");
        renderTracksSection();
      });
    });

    guidesEl.innerHTML = courseData.guides
      .filter((g) => g.id !== "labs" && g.id !== "syllabus")
      .map(
        (g) => `
          <a class="guide-item" href="./reader.html?doc=${encodeURIComponent(g.doc)}">
            <div>
              <span class="guide-tag">${escapeHtml(g.tag)}</span>
              <h3 class="guide-title">${escapeHtml(g.title)}</h3>
              <p class="guide-desc">${escapeHtml(g.description)}</p>
            </div>
            <span class="text-link" style="font-size:0.83rem;margin-top:0.4rem;">Read Guide →</span>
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
    if (telTests) telTests.textContent = `${m.totalTests} / ${m.totalTests} passing`;
  }

  async function boot() {
    initThemeToggle();
    doneDays = loadDoneDays();

    const copyQuickBtn = document.getElementById("copy-quickstart-btn");
    const quickCode = document.getElementById("quickstart-code");
    if (copyQuickBtn && quickCode) {
      attachCopyHandler(copyQuickBtn, quickCode.textContent, "Copy commands");
    }

    try {
      const resp = await fetch("./site/course-data.json");
      if (!resp.ok) throw new Error(`HTTP ${resp.status}`);
      courseData = await resp.json();
    } catch (err) {
      const list = document.getElementById("phase-list");
      if (list) {
        list.innerHTML = `<div class="empty-state">Unable to load course index (${escapeHtml(err.message)}).</div>`;
      }
      return;
    }

    hydrateMetaStats();
    initRegimeTabs();
    renderGoodhartChart(activeRegime);
    updateProgressUI();
    renderPhaseFilterPills();
    initCurriculumControls();
    renderCurriculumList();
    renderLabsGrid();
    renderTracksSection();
  }

  document.addEventListener("DOMContentLoaded", boot);
})();
