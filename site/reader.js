/* ==========================================================================
   AI Safety in 100 Days — Bilingual Built-In Course Reader Controller
   ========================================================================== */

(function () {
  "use strict";

  const DEFAULT_DOC = "curriculum/phase-01-foundations-and-threat-models/day-001.md";
  const REPO_BLOB_BASE = "https://github.com/tigerneil/ai-safety-in-100-days/blob/master/";
  const STORAGE_DONE_KEY = "aisafety100_done_days";
  const STORAGE_THEME_KEY = "aisafety100_theme";
  const STORAGE_LANG_KEY = "aisafety100_lang";

  let courseData = null;
  let zhPack = null;
  let currentDoc = DEFAULT_DOC;
  let currentMdText = "";
  let doneDays = new Set();
  let lang = "en";

  function detectInitialLang(params) {
    const q = params.get("lang");
    if (q === "zh" || q === "en") return q;
    try {
      const saved = localStorage.getItem(STORAGE_LANG_KEY);
      if (saved === "zh" || saved === "en") return saved;
    } catch (_e) {}
    return "en";
  }

  function tUi(key, fallback, vars) {
    let str = lang === "zh" && zhPack?.ui?.[key] ? zhPack.ui[key] : fallback;
    if (vars) {
      Object.entries(vars).forEach(([k, v]) => {
        str = str.replaceAll(`{${k}}`, String(v));
      });
    }
    return str;
  }

  function getGuideTitle(g) {
    if (lang === "zh" && zhPack?.guides?.[g.id]?.title) {
      return zhPack.guides[g.id].title;
    }
    return g.title;
  }

  function getDayTitle(d) {
    if (lang === "zh" && zhPack?.days?.[String(d.day)]?.title) {
      return zhPack.days[String(d.day)].title;
    }
    return d.title;
  }

  function getModuleLoc(mod) {
    const loc = lang === "zh" ? zhPack?.specialModules?.[mod.id] : null;
    if (!loc) return mod;
    return {
      ...mod,
      title: loc.title || mod.title,
      question: loc.question || mod.question,
      labTitle: loc.labTitle || mod.labTitle,
      labHighlight: loc.labHighlight || mod.labHighlight,
      part1Title: loc.part1Title || mod.part1Title,
      part2Title: loc.part2Title || mod.part2Title,
    };
  }

  function getModuleLessonTitle(modId, lesson) {
    if (lang === "zh" && zhPack?.specialModules?.[modId]?.lessons?.[String(lesson.number)]?.title) {
      return zhPack.specialModules[modId].lessons[String(lesson.number)].title;
    }
    return lesson.title;
  }

  function readerUrlFor(docPath) {
    const suffix = lang === "zh" ? "&lang=zh" : "";
    return `reader.html?doc=${encodeURIComponent(docPath)}${suffix}`;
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

  function escapeHtml(str) {
    return String(str)
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");
  }

  function sanitizeDocPath(raw) {
    if (!raw || typeof raw !== "string") return DEFAULT_DOC;
    const clean = raw.trim().replace(/^\/+/, "");
    if (
      !clean ||
      clean.includes("..") ||
      clean.includes("\\") ||
      /^[a-z]+:/i.test(clean) ||
      !clean.toLowerCase().endsWith(".md")
    ) {
      return DEFAULT_DOC;
    }
    return clean;
  }

  function syncThemeLabel() {
    const btn = document.getElementById("theme-toggle");
    const label = document.getElementById("theme-label");
    if (!btn || !label) return;
    const isDark = document.documentElement.getAttribute("data-theme") === "dark";
    label.textContent = isDark ? tUi("themeLight", "Light") : tUi("themeDark", "Dark");
    btn.setAttribute("aria-pressed", String(isDark));
  }

  function initThemeToggle() {
    const btn = document.getElementById("theme-toggle");
    if (!btn) return;
    syncThemeLabel();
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
      syncThemeLabel();
    });
  }

  function initMobileDrawer() {
    const btn = document.getElementById("mobile-drawer-btn");
    const sidebar = document.getElementById("reader-sidebar");
    if (!btn || !sidebar) return;
    btn.addEventListener("click", () => {
      const open = sidebar.classList.toggle("is-open");
      btn.setAttribute("aria-expanded", String(open));
    });
  }

  function applyChromeLanguage() {
    document.documentElement.lang = lang === "zh" ? "zh-CN" : "en";

    const brandHome = document.getElementById("reader-brand-home");
    const brandTitle = document.getElementById("reader-brand-title");
    if (brandHome) brandHome.href = lang === "zh" ? "./zh/" : "./";
    if (brandTitle) {
      brandTitle.textContent = lang === "zh" ? "100 天掌握 AI 安全" : "AI Safety in 100 Days";
    }

    const navOverview = document.getElementById("nav-overview");
    const navCurriculum = document.getElementById("nav-curriculum");
    const navTracks = document.getElementById("nav-tracks");
    const navGlossary = document.getElementById("nav-glossary");
    const navLabs = document.getElementById("nav-labs");

    if (navOverview) {
      navOverview.href = lang === "zh" ? "./zh/" : "./";
      navOverview.textContent = tUi("readerNavOverview", "Overview");
    }
    if (navCurriculum) {
      navCurriculum.href = lang === "zh" ? "./zh/#curriculum" : "./#curriculum";
      navCurriculum.textContent = tUi("readerNavCurriculum", "Curriculum");
    }
    if (navTracks) {
      navTracks.href = readerUrlFor("guides/STUDY_TRACKS.md");
      navTracks.textContent = tUi("readerNavTracks", "Tracks");
    }
    if (navGlossary) {
      navGlossary.href = readerUrlFor("guides/GLOSSARY.md");
      navGlossary.textContent = tUi("readerNavGlossary", "Glossary");
    }
    if (navLabs) {
      navLabs.href = readerUrlFor("labs/README.md");
      navLabs.textContent = tUi("readerNavLabs", "Labs");
    }

    const drawerBtn = document.getElementById("mobile-drawer-btn");
    if (drawerBtn) drawerBtn.textContent = lang === "zh" ? "目录" : "Index";

    const langBtn = document.getElementById("lang-toggle");
    if (langBtn) {
      langBtn.textContent = lang === "zh" ? "EN" : "中文";
      langBtn.setAttribute("lang", lang === "zh" ? "en" : "zh-CN");
      langBtn.setAttribute(
        "aria-label",
        lang === "zh" ? "Switch to English UI" : "切换到中文界面"
      );
    }

    const filterInput = document.getElementById("sidebar-filter");
    if (filterInput) {
      filterInput.placeholder =
        lang === "zh" ? "搜索第 1–100 天或学习指南..." : "Filter days or guides...";
    }

    const ghLink = document.getElementById("view-github-link");
    if (ghLink) ghLink.textContent = tUi("source", "Source ↗");

    const tocTitle = document.getElementById("toc-title");
    if (tocTitle) tocTitle.textContent = tUi("onThisPage", "On This Page");

    const noteEl = document.getElementById("reader-lang-note");
    if (noteEl) {
      if (lang === "zh") {
        noteEl.innerHTML = tUi("readerNotice", "");
        noteEl.hidden = false;
      } else {
        noteEl.hidden = true;
      }
    }

    syncThemeLabel();
  }

  function renderSidebar(filterText) {
    const nav = document.getElementById("sidebar-nav");
    if (!nav || !courseData) return;

    const q = (filterText || "").trim().toLowerCase();
    const activeDayObj = courseData.days.find((d) => d.doc === currentDoc);
    const activePhaseNum = activeDayObj ? activeDayObj.phase : 1;

    let html = "";

    const matchedGuides = courseData.guides.filter((g) => {
      if (!q) return true;
      const gTitle = getGuideTitle(g);
      return (
        gTitle.toLowerCase().includes(q) ||
        g.title.toLowerCase().includes(q) ||
        g.doc.toLowerCase().includes(q)
      );
    });
    if (matchedGuides.length > 0) {
      html += `<div class="sidebar-group"><h2 class="sidebar-group-title">${escapeHtml(tUi("sidebarCoreGuides", "Core Guides & Index"))}</h2><ul class="sidebar-links">`;
      matchedGuides.forEach((g) => {
        const isAct = g.doc === currentDoc;
        html += `<li><a class="sidebar-link ${isAct ? "is-active" : ""}" href="${readerUrlFor(g.doc)}">${escapeHtml(getGuideTitle(g))}</a></li>`;
      });
      html += `</ul></div>`;
    }

    courseData.phases.forEach((phase) => {
      const days = courseData.days.filter((d) => {
        if (d.phase !== phase.number) return false;
        if (!q) return true;
        const locTitle = getDayTitle(d);
        return (
          locTitle.toLowerCase().includes(q) ||
          d.title.toLowerCase().includes(q) ||
          `day ${d.day}`.includes(q) ||
          `第 ${d.day} 天`.includes(q) ||
          `第${d.day}天`.includes(q) ||
          String(d.day).padStart(3, "0").includes(q)
        );
      });
      if (days.length === 0 && q) return;

      const isExpanded =
        Boolean(q) ||
        phase.number === activePhaseNum ||
        currentDoc === phase.overviewDoc ||
        currentDoc === phase.labDoc;
      const pLabel = tUi("sidebarPhaseLabel", `Phase ${phase.number} (${phase.dayStart}–${phase.dayEnd})`, {
        num: phase.number,
        start: phase.dayStart,
        end: phase.dayEnd,
      });
      const overviewLabel = tUi("sidebarPhaseOverview", `Phase ${phase.number} Overview`, { num: phase.number });
      const labLabel = tUi("sidebarLabReadme", `Lab ${phase.number} README`, { num: phase.number });

      html += `
        <div class="sidebar-group">
          <button type="button" class="sidebar-phase-toggle" data-sp-toggle="${phase.number}" aria-expanded="${isExpanded}">
            <span>${escapeHtml(pLabel)}</span>
            <span aria-hidden="true">${isExpanded ? "▾" : "▸"}</span>
          </button>
          <ul class="sidebar-links ${isExpanded ? "" : "is-collapsed"}">
            <li><a class="sidebar-link ${currentDoc === phase.overviewDoc ? "is-active" : ""}" href="${readerUrlFor(phase.overviewDoc)}">${escapeHtml(overviewLabel)}</a></li>
            ${days
              .map((d) => {
                const isAct = d.doc === currentDoc;
                const isDone = doneDays.has(d.day);
                return `<li><a class="sidebar-link ${isAct ? "is-active" : ""} ${isDone ? "is-done" : ""}" href="${readerUrlFor(d.doc)}"><span class="mono" style="font-size:0.74rem;opacity:0.75;">${String(d.day).padStart(3, "0")}</span><span>${escapeHtml(getDayTitle(d))}</span></a></li>`;
              })
              .join("")}
            <li><a class="sidebar-link ${currentDoc === phase.labDoc ? "is-active" : ""}" href="${readerUrlFor(phase.labDoc)}">${escapeHtml(labLabel)}</a></li>
          </ul>
        </div>
      `;
    });

    (courseData.specialModules || []).forEach((rawMod) => {
      const mod = getModuleLoc(rawMod);
      const lessons = (mod.lessons || []).filter((l) => {
        if (!q) return true;
        const locTitle = getModuleLessonTitle(mod.id, l);
        return (
          locTitle.toLowerCase().includes(q) ||
          l.title.toLowerCase().includes(q) ||
          l.code.toLowerCase().includes(q) ||
          `module ${l.number}`.includes(q) ||
          `第 ${l.number} 节`.includes(q)
        );
      });
      if (lessons.length === 0 && q) return;

      const isExpanded =
        Boolean(q) ||
        currentDoc === mod.overviewDoc ||
        currentDoc === mod.labDoc ||
        (mod.lessons || []).some((l) => l.doc === currentDoc);
      const groupLabel = tUi("sidebarSpecialModules", "Special Modules (M01–M10)");
      const overviewLabel = tUi("sidebarModuleOverview", "Module Overview");
      const bonusLabLabel = tUi("sidebarBonusLabReadme", "AI Cyber & PQC Lab README");

      html += `
        <div class="sidebar-group">
          <button type="button" class="sidebar-phase-toggle" data-sp-toggle="${escapeHtml(mod.id)}" aria-expanded="${isExpanded}">
            <span>${escapeHtml(groupLabel)}</span>
            <span aria-hidden="true">${isExpanded ? "▾" : "▸"}</span>
          </button>
          <ul class="sidebar-links ${isExpanded ? "" : "is-collapsed"}">
            <li><a class="sidebar-link ${currentDoc === mod.overviewDoc ? "is-active" : ""}" href="${readerUrlFor(mod.overviewDoc)}">${escapeHtml(overviewLabel)}</a></li>
            ${lessons
              .map((l) => {
                const isAct = l.doc === currentDoc;
                return `<li><a class="sidebar-link ${isAct ? "is-active" : ""}" href="${readerUrlFor(l.doc)}"><span class="mono" style="font-size:0.74rem;opacity:0.75;">${escapeHtml(l.code)}</span><span>${escapeHtml(getModuleLessonTitle(mod.id, l))}</span></a></li>`;
              })
              .join("")}
            <li><a class="sidebar-link ${currentDoc === mod.labDoc ? "is-active" : ""}" href="${readerUrlFor(mod.labDoc)}">${escapeHtml(bonusLabLabel)}</a></li>
          </ul>
        </div>
      `;
    });

    nav.innerHTML = html;

    nav.querySelectorAll(".sidebar-phase-toggle").forEach((btn) => {
      btn.addEventListener("click", () => {
        const list = btn.nextElementSibling;
        const expanded = btn.getAttribute("aria-expanded") === "true";
        btn.setAttribute("aria-expanded", String(!expanded));
        if (list) list.classList.toggle("is-collapsed", expanded);
        const arrow = btn.lastElementChild;
        if (arrow) arrow.textContent = expanded ? "▸" : "▾";
      });
    });

    const activeEl = nav.querySelector(".sidebar-link.is-active");
    if (activeEl && !q) {
      activeEl.scrollIntoView({ block: "nearest" });
    }
  }

  function renderToc(headings) {
    const tocList = document.getElementById("toc-list");
    const tocBox = document.getElementById("reader-toc");
    if (!tocList || !tocBox) return;

    if (!headings || headings.length === 0) {
      tocList.innerHTML = `<li style="color:var(--ink-muted);">${escapeHtml(tUi("noSubsections", "No subsections"))}</li>`;
      return;
    }

    tocList.innerHTML = headings
      .map(
        (h) =>
          `<li><a class="toc-link ${h.level === 3 ? "is-h3" : ""}" href="#${escapeHtml(h.id)}">${escapeHtml(h.text)}</a></li>`
      )
      .join("");
  }

  function renderPager() {
    const pager = document.getElementById("reader-pager");
    if (!pager || !courseData) return;

    const idx = courseData.days.findIndex((d) => d.doc === currentDoc);
    if (idx === -1) {
      let modMatch = null;
      let lesIdx = -1;
      for (const rawMod of courseData.specialModules || []) {
        const lIdx = (rawMod.lessons || []).findIndex((l) => l.doc === currentDoc);
        if (lIdx !== -1) {
          modMatch = getModuleLoc(rawMod);
          lesIdx = lIdx;
          break;
        }
      }
      if (!modMatch) {
        pager.innerHTML = "";
        return;
      }

      const lessons = modMatch.lessons || [];
      const prevLes = lesIdx > 0 ? lessons[lesIdx - 1] : null;
      const nextLes = lesIdx < lessons.length - 1 ? lessons[lesIdx + 1] : null;

      let mHtml = "";
      if (prevLes) {
        const padPrev = String(prevLes.number).padStart(2, "0");
        mHtml += `
          <a class="pager-card" href="${readerUrlFor(prevLes.doc)}">
            <span class="pager-dir">${escapeHtml(tUi("prevModule", `← Previous · M${padPrev}`, { num: padPrev }))}</span>
            <span class="pager-title">${escapeHtml(getModuleLessonTitle(modMatch.id, prevLes))}</span>
          </a>
        `;
      } else {
        mHtml += `
          <a class="pager-card" href="${readerUrlFor(modMatch.overviewDoc)}">
            <span class="pager-dir">← ${escapeHtml(tUi("sidebarModuleOverview", "Module Overview"))}</span>
            <span class="pager-title">${escapeHtml(modMatch.title)}</span>
          </a>
        `;
      }

      if (nextLes) {
        const padNext = String(nextLes.number).padStart(2, "0");
        mHtml += `
          <a class="pager-card is-next" href="${readerUrlFor(nextLes.doc)}">
            <span class="pager-dir">${escapeHtml(tUi("nextModule", `Next · M${padNext} →`, { num: padNext }))}</span>
            <span class="pager-title">${escapeHtml(getModuleLessonTitle(modMatch.id, nextLes))}</span>
          </a>
        `;
      } else {
        mHtml += `
          <a class="pager-card is-next" href="${readerUrlFor(modMatch.labDoc)}">
            <span class="pager-dir">${escapeHtml(tUi("sidebarBonusLabReadme", "AI Cyber & PQC Lab README"))} →</span>
            <span class="pager-title">${escapeHtml(modMatch.labTitle)}</span>
          </a>
        `;
      }
      pager.innerHTML = mHtml;
      return;
    }

    const prev = idx > 0 ? courseData.days[idx - 1] : null;
    const next = idx < courseData.days.length - 1 ? courseData.days[idx + 1] : null;

    let html = "";
    if (prev) {
      html += `
        <a class="pager-card" href="${readerUrlFor(prev.doc)}">
          <span class="pager-dir">${escapeHtml(tUi("prevDay", `← Previous · Day ${prev.day}`, { day: prev.day }))}</span>
          <span class="pager-title">${escapeHtml(getDayTitle(prev))}</span>
        </a>
      `;
    } else {
      html += `
        <a class="pager-card" href="${readerUrlFor("Day1.md")}">
          <span class="pager-dir">${escapeHtml(tUi("originDir", "← Origin"))}</span>
          <span class="pager-title">${escapeHtml(tUi("originTitle", "Day 1 Origin Manifesto"))}</span>
        </a>
      `;
    }

    if (next) {
      html += `
        <a class="pager-card is-next" href="${readerUrlFor(next.doc)}">
          <span class="pager-dir">${escapeHtml(tUi("nextDay", `Next · Day ${next.day} →`, { day: next.day }))}</span>
          <span class="pager-title">${escapeHtml(getDayTitle(next))}</span>
        </a>
      `;
    } else {
      html += `
        <a class="pager-card is-next" href="${readerUrlFor("guides/ACTION_PLANS.md")}">
          <span class="pager-dir">${escapeHtml(tUi("beyondDir", "Beyond Day 100 →"))}</span>
          <span class="pager-title">${escapeHtml(tUi("beyondTitle", "30 / 60 / 90 / 100-Day Action Plans"))}</span>
        </a>
      `;
    }
    pager.innerHTML = html;
  }

  function updateCompleteButton() {
    const btn = document.getElementById("mark-complete-btn");
    if (!btn || !courseData) return;
    const dayObj = courseData.days.find((d) => d.doc === currentDoc);
    if (!dayObj) {
      btn.style.display = "none";
      return;
    }

    btn.style.display = "inline-flex";
    const syncState = () => {
      const isDone = doneDays.has(dayObj.day);
      btn.classList.toggle("is-done", isDone);
      btn.textContent = isDone
        ? tUi("markedDone", `✓ Day ${dayObj.day} Complete`, { day: dayObj.day })
        : tUi("markComplete", `Mark Day ${dayObj.day} Complete`, { day: dayObj.day });
      btn.setAttribute("aria-pressed", String(isDone));
    };
    syncState();

    btn.onclick = () => {
      if (doneDays.has(dayObj.day)) {
        doneDays.delete(dayObj.day);
      } else {
        doneDays.add(dayObj.day);
      }
      saveDoneDays();
      syncState();
      renderSidebar(document.getElementById("sidebar-filter")?.value || "");
    };
  }

  function tryRenderMath(targetEl) {
    if (typeof window.renderMathInElement !== "function") return false;
    window.renderMathInElement(targetEl, {
      delimiters: [
        { left: "$$", right: "$$", display: true },
        { left: "\\[", right: "\\]", display: true },
        { left: "$", right: "$", display: false },
        { left: "\\(", right: "\\)", display: false },
      ],
      ignoredTags: ["script", "noscript", "style", "textarea", "pre", "code"],
      throwOnError: false,
    });
    return true;
  }

  function wireCodeCopyButtons(container) {
    const copyLabel = tUi("copy", "Copy");
    const copiedLabel = tUi("copied", "Copied");
    container.querySelectorAll("button[data-copy-code]").forEach((btn) => {
      btn.textContent = copyLabel;
      btn.addEventListener("click", async () => {
        const wrap = btn.closest(".code-block-wrap");
        const codeEl = wrap ? wrap.querySelector("pre code") : null;
        if (!codeEl) return;
        try {
          await navigator.clipboard.writeText(codeEl.textContent);
          btn.textContent = copiedLabel;
          setTimeout(() => {
            btn.textContent = copyLabel;
          }, 1500);
        } catch (_e) {}
      });
    });
  }

  function renderCurrentMarkdown() {
    if (!currentMdText) return;
    const article = document.getElementById("reader-article");
    const rendered = window.CourseMarkdown.renderMarkdown(currentMdText, currentDoc, lang);
    if (article) {
      article.innerHTML = rendered.html;
      wireCodeCopyButtons(article);
    }

    const h1 = article?.querySelector("h1");
    if (h1) {
      const suffix = lang === "zh" ? "100 天掌握 AI 安全" : "AI Safety in 100 Days";
      document.title = `${h1.textContent.trim()} — ${suffix}`;
    }

    renderToc(rendered.headings);
    renderSidebar(document.getElementById("sidebar-filter")?.value || "");
    updateCompleteButton();
    renderPager();

    if (window.CourseOrgs) {
      let activePhaseNum = null;
      if (courseData) {
        const dObj = courseData.days.find((d) => d.doc === currentDoc);
        if (dObj) {
          activePhaseNum = dObj.phase;
        } else {
          const pObj = courseData.phases.find(
            (p) => p.overviewDoc === currentDoc || p.labDoc === currentDoc
          );
          if (pObj) {
            activePhaseNum = pObj.number;
          } else if (
            currentDoc.startsWith("modules/ai-cybersecurity-and-post-quantum/") ||
            currentDoc.startsWith("labs/bonus_ai_cyber_pqc/")
          ) {
            activePhaseNum = 5;
          }
        }
      }
      window.CourseOrgs.renderPhaseOrgsStrip("reader-orgs", activePhaseNum, lang);
    }

    const shellEl = document.querySelector(".reader-main")?.parentElement || article;
    if (shellEl && !tryRenderMath(shellEl)) {
      window.addEventListener("load", () => tryRenderMath(shellEl), { once: true });
    }
  }

  async function loadDocument(docPath) {
    currentDoc = sanitizeDocPath(docPath);
    const breadcrumb = document.getElementById("reader-breadcrumb");
    const ghLink = document.getElementById("view-github-link");
    const article = document.getElementById("reader-article");

    if (breadcrumb) breadcrumb.textContent = currentDoc;
    if (ghLink) ghLink.href = REPO_BLOB_BASE + currentDoc;

    try {
      const resp = await fetch("./" + currentDoc);
      if (!resp.ok) throw new Error(`Document not found (${resp.status})`);
      currentMdText = await resp.text();
      renderCurrentMarkdown();

      if (window.location.hash) {
        const target = document.getElementById(window.location.hash.slice(1));
        if (target) target.scrollIntoView();
      } else {
        window.scrollTo({ top: 0, behavior: "instant" });
      }
    } catch (err) {
      if (article) {
        article.innerHTML = `
          <h1>${escapeHtml(tUi("loadErrorTitle", "Unable to Load Document"))}</h1>
          <p><code>${escapeHtml(currentDoc)}</code> (${escapeHtml(err.message)}).</p>
          <p><a href="${readerUrlFor(DEFAULT_DOC)}">${escapeHtml(tUi("returnDay1", "Return to Day 1"))}</a> · <a href="${lang === "zh" ? "./zh/" : "./"}">${escapeHtml(tUi("goHome", "Course Home"))}</a></p>
        `;
      }
    }
  }

  function initLangToggle() {
    const btn = document.getElementById("lang-toggle");
    if (!btn) return;
    btn.addEventListener("click", async () => {
      lang = lang === "zh" ? "en" : "zh";
      try {
        localStorage.setItem(STORAGE_LANG_KEY, lang);
      } catch (_e) {}

      if (lang === "zh" && !zhPack) {
        try {
          const resp = await fetch("./site/i18n-zh.json");
          if (resp.ok) zhPack = await resp.json();
        } catch (_e) {}
      }

      const url = new URL(window.location.href);
      if (lang === "zh") {
        url.searchParams.set("lang", "zh");
      } else {
        url.searchParams.delete("lang");
      }
      window.history.replaceState({}, "", url.toString());

      applyChromeLanguage();
      renderCurrentMarkdown();
    });
  }

  async function boot() {
    doneDays = loadDoneDays();

    const params = new URLSearchParams(window.location.search);
    lang = detectInitialLang(params);
    const requestedDoc = sanitizeDocPath(params.get("doc"));

    try {
      const fetches = [fetch("./site/course-data.json")];
      if (lang === "zh") {
        fetches.push(fetch("./site/i18n-zh.json"));
      }
      const resps = await Promise.all(fetches);
      if (resps[0].ok) courseData = await resps[0].json();
      if (lang === "zh" && resps[1] && resps[1].ok) zhPack = await resps[1].json();
    } catch (_e) {}

    applyChromeLanguage();
    initThemeToggle();
    initMobileDrawer();
    initLangToggle();

    const filterInput = document.getElementById("sidebar-filter");
    if (filterInput) {
      filterInput.addEventListener("input", () => {
        renderSidebar(filterInput.value);
      });
    }

    await loadDocument(requestedDoc);
  }

  document.addEventListener("DOMContentLoaded", boot);
})();
