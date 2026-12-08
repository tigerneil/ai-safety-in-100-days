/* ==========================================================================
   AI Safety in 100 Days — Built-In Course Reader Controller
   ========================================================================== */

(function () {
  "use strict";

  const DEFAULT_DOC = "curriculum/phase-01-foundations-and-threat-models/day-001.md";
  const REPO_BLOB_BASE = "https://github.com/tigerneil/ai-safety-in-100-days/blob/master/";
  const STORAGE_DONE_KEY = "aisafety100_done_days";
  const STORAGE_THEME_KEY = "aisafety100_theme";

  let courseData = null;
  let currentDoc = DEFAULT_DOC;
  let doneDays = new Set();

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

  function initThemeToggle() {
    const btn = document.getElementById("theme-toggle");
    const label = document.getElementById("theme-label");
    if (!btn || !label) return;

    function sync() {
      const isDark = document.documentElement.getAttribute("data-theme") === "dark";
      label.textContent = isDark ? "Light" : "Dark";
      btn.setAttribute("aria-pressed", String(isDark));
    }
    sync();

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
      sync();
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

  function renderSidebar(filterText) {
    const nav = document.getElementById("sidebar-nav");
    if (!nav || !courseData) return;

    const q = (filterText || "").trim().toLowerCase();
    const activeDayObj = courseData.days.find((d) => d.doc === currentDoc);
    const activePhaseNum = activeDayObj ? activeDayObj.phase : 1;

    let html = "";

    const matchedGuides = courseData.guides.filter(
      (g) => !q || g.title.toLowerCase().includes(q) || g.doc.toLowerCase().includes(q)
    );
    if (matchedGuides.length > 0) {
      html += `<div class="sidebar-group"><h2 class="sidebar-group-title">Core Guides &amp; Index</h2><ul class="sidebar-links">`;
      matchedGuides.forEach((g) => {
        const isAct = g.doc === currentDoc;
        html += `<li><a class="sidebar-link ${isAct ? "is-active" : ""}" href="reader.html?doc=${encodeURIComponent(g.doc)}">${escapeHtml(g.title)}</a></li>`;
      });
      html += `</ul></div>`;
    }

    courseData.phases.forEach((phase) => {
      const days = courseData.days.filter((d) => {
        if (d.phase !== phase.number) return false;
        if (!q) return true;
        return (
          d.title.toLowerCase().includes(q) ||
          `day ${d.day}`.includes(q) ||
          String(d.day).padStart(3, "0").includes(q)
        );
      });
      if (days.length === 0 && q) return;

      const isExpanded = Boolean(q) || phase.number === activePhaseNum || currentDoc === phase.overviewDoc || currentDoc === phase.labDoc;
      html += `
        <div class="sidebar-group">
          <button type="button" class="sidebar-phase-toggle" data-sp-toggle="${phase.number}" aria-expanded="${isExpanded}">
            <span>Phase ${phase.number} (${phase.dayStart}–${phase.dayEnd})</span>
            <span aria-hidden="true">${isExpanded ? "▾" : "▸"}</span>
          </button>
          <ul class="sidebar-links ${isExpanded ? "" : "is-collapsed"}">
            <li><a class="sidebar-link ${currentDoc === phase.overviewDoc ? "is-active" : ""}" href="reader.html?doc=${encodeURIComponent(phase.overviewDoc)}">Phase ${phase.number} Overview</a></li>
            ${days
              .map((d) => {
                const isAct = d.doc === currentDoc;
                const isDone = doneDays.has(d.day);
                return `<li><a class="sidebar-link ${isAct ? "is-active" : ""} ${isDone ? "is-done" : ""}" href="reader.html?doc=${encodeURIComponent(d.doc)}"><span class="mono" style="font-size:0.74rem;opacity:0.75;">${String(d.day).padStart(3, "0")}</span><span>${escapeHtml(d.title)}</span></a></li>`;
              })
              .join("")}
            <li><a class="sidebar-link ${currentDoc === phase.labDoc ? "is-active" : ""}" href="reader.html?doc=${encodeURIComponent(phase.labDoc)}">Lab ${phase.number} README</a></li>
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
      tocList.innerHTML = '<li style="color:var(--ink-muted);">No subsections</li>';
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
      pager.innerHTML = "";
      return;
    }

    const prev = idx > 0 ? courseData.days[idx - 1] : null;
    const next = idx < courseData.days.length - 1 ? courseData.days[idx + 1] : null;

    let html = "";
    if (prev) {
      html += `
        <a class="pager-card" href="reader.html?doc=${encodeURIComponent(prev.doc)}">
          <span class="pager-dir">← Previous · Day ${prev.day}</span>
          <span class="pager-title">${escapeHtml(prev.title)}</span>
        </a>
      `;
    } else {
      html += `
        <a class="pager-card" href="reader.html?doc=Day1.md">
          <span class="pager-dir">← Origin</span>
          <span class="pager-title">Day 1 Origin Manifesto</span>
        </a>
      `;
    }

    if (next) {
      html += `
        <a class="pager-card is-next" href="reader.html?doc=${encodeURIComponent(next.doc)}">
          <span class="pager-dir">Next · Day ${next.day} →</span>
          <span class="pager-title">${escapeHtml(next.title)}</span>
        </a>
      `;
    } else {
      html += `
        <a class="pager-card is-next" href="reader.html?doc=guides/ACTION_PLANS.md">
          <span class="pager-dir">Beyond Day 100 →</span>
          <span class="pager-title">30 / 60 / 90 / 100-Day Action Plans</span>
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
      btn.textContent = isDone ? `✓ Day ${dayObj.day} Complete` : `Mark Day ${dayObj.day} Complete`;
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
    container.querySelectorAll("button[data-copy-code]").forEach((btn) => {
      btn.addEventListener("click", async () => {
        const wrap = btn.closest(".code-block-wrap");
        const codeEl = wrap ? wrap.querySelector("pre code") : null;
        if (!codeEl) return;
        try {
          await navigator.clipboard.writeText(codeEl.textContent);
          btn.textContent = "Copied";
          setTimeout(() => {
            btn.textContent = "Copy";
          }, 1500);
        } catch (_e) {}
      });
    });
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
      const mdText = await resp.text();
      const rendered = window.CourseMarkdown.renderMarkdown(mdText, currentDoc);
      if (article) {
        article.innerHTML = rendered.html;
        wireCodeCopyButtons(article);
      }

      const h1 = article?.querySelector("h1");
      if (h1) {
        document.title = `${h1.textContent.trim()} — AI Safety in 100 Days`;
      }

      renderToc(rendered.headings);
      renderSidebar(document.getElementById("sidebar-filter")?.value || "");
      updateCompleteButton();
      renderPager();

      const shellEl = document.querySelector(".reader-main")?.parentElement || article;
      if (shellEl && !tryRenderMath(shellEl)) {
        window.addEventListener("load", () => tryRenderMath(shellEl), { once: true });
      }

      if (window.location.hash) {
        const target = document.getElementById(window.location.hash.slice(1));
        if (target) target.scrollIntoView();
      } else {
        window.scrollTo({ top: 0, behavior: "instant" });
      }
    } catch (err) {
      if (article) {
        article.innerHTML = `
          <h1>Unable to Load Document</h1>
          <p>Could not fetch <code>${escapeHtml(currentDoc)}</code> (${escapeHtml(err.message)}).</p>
          <p><a href="./reader.html?doc=${encodeURIComponent(DEFAULT_DOC)}">Return to Day 1</a> or <a href="./">go to Course Home</a>.</p>
        `;
      }
    }
  }

  async function boot() {
    initThemeToggle();
    initMobileDrawer();
    doneDays = loadDoneDays();

    const params = new URLSearchParams(window.location.search);
    const requestedDoc = sanitizeDocPath(params.get("doc"));

    try {
      const resp = await fetch("./site/course-data.json");
      if (resp.ok) {
        courseData = await resp.json();
      }
    } catch (_e) {}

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
