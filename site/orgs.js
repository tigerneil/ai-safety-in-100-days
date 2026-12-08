/* ==========================================================================
   AI Safety Research Ecosystem — Curated Reference Organizations & Vector Marks
   Zero External Assets | Theme-Adaptive SVG Marks (EN / 中文 + Reader Strip)
   ========================================================================== */

(function (global) {
  "use strict";

  const ORGS = [
    {
      id: "anthropic",
      url: "https://www.anthropic.com/research",
      domain: "anthropic.com",
      category: "research",
      phases: [2, 3, 4, 10],
      svg: `<svg viewBox="0 0 32 32" fill="none" aria-hidden="true"><path d="M18.6 6h3.8L29 26h-3.7l-1.4-4.5h-5.6l-1.2-3.2h5.7L18.6 6ZM9.6 6h3.7L19 26h-3.7l-1.1-3.8H8.1L7 26H3.3L9.6 6Zm-.5 13h4.2l-2.1-7.2L9.1 19Z" fill="currentColor"/></svg>`,
      en: {
        name: "Anthropic",
        role: "Frontier Lab",
        focus: "Mechanistic interpretability (circuits, SAEs, attribution graphs), Constitutional AI, alignment faking, and Responsible Scaling Policy (RSP).",
      },
      zh: {
        name: "Anthropic",
        role: "前沿研究实验室",
        focus: "机械可解释性（电路、SAE 与归因图）、宪法 AI、对齐伪装实证与负责任扩展政策（RSP）。",
      },
    },
    {
      id: "deepmind",
      url: "https://deepmind.google/responsibility-and-safety/",
      domain: "deepmind.google",
      category: "research",
      phases: [1, 2, 5, 10],
      svg: `<svg viewBox="0 0 32 32" fill="none" aria-hidden="true"><path d="M16 3c.9 7.2 5.8 12.1 13 13-7.2.9-12.1 5.8-13 13-.9-7.2-5.8-12.1-13-13 7.2-.9 12.1-5.8 13-13Z" stroke="currentColor" stroke-width="2" stroke-linejoin="round"/><circle cx="16" cy="16" r="2.6" fill="currentColor"/></svg>`,
      en: {
        name: "Google DeepMind",
        role: "Frontier Lab",
        focus: "Frontier Safety Framework (FSF), specification gaming, goal misgeneralization, CaMeL prompt-injection isolation, and scalable oversight.",
      },
      zh: {
        name: "Google DeepMind",
        role: "前沿研究实验室",
        focus: "前沿安全框架（FSF）、规范博弈、目标错误泛化、CaMeL 能力隔离与可扩展监督。",
      },
    },
    {
      id: "openai",
      url: "https://openai.com/safety-alignment/",
      domain: "openai.com",
      category: "research",
      phases: [4, 7, 10],
      svg: `<svg viewBox="0 0 32 32" fill="none" aria-hidden="true"><circle cx="16" cy="16" r="5" stroke="currentColor" stroke-width="1.8"/><path d="M16 4v7m10.4-1-6 3.5M26.4 22l-6-3.5M16 28v-7m-10.4 1 6-3.5M5.6 10l6 3.5" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/><circle cx="16" cy="4" r="1.8" fill="currentColor"/><circle cx="26.4" cy="10" r="1.8" fill="currentColor"/><circle cx="26.4" cy="22" r="1.8" fill="currentColor"/><circle cx="16" cy="28" r="1.8" fill="currentColor"/><circle cx="5.6" cy="22" r="1.8" fill="currentColor"/><circle cx="5.6" cy="10" r="1.8" fill="currentColor"/></svg>`,
      en: {
        name: "OpenAI",
        role: "Frontier Lab",
        focus: "Preparedness Framework, Deliberative Alignment over Model Specs, process supervision (PRM), weak-to-strong generalization, and capability evals.",
      },
      zh: {
        name: "OpenAI",
        role: "前沿研究实验室",
        focus: "Preparedness 风险框架、深思熟虑对齐、过程监督（PRM）、弱到强泛化与危险能力评测。",
      },
    },
    {
      id: "redwood",
      url: "https://www.redwoodresearch.org/",
      domain: "redwoodresearch.org",
      category: "research",
      phases: [2, 3, 6],
      svg: `<svg viewBox="0 0 32 32" fill="none" aria-hidden="true"><path d="M16 4 9 14h4.5L7.5 22h17l-6-8H23L16 4Z" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"/><path d="M16 22v6m-4 0h8" stroke="currentColor" stroke-width="1.9" stroke-linecap="round"/></svg>`,
      en: {
        name: "Redwood Research",
        role: "Research Org",
        focus: "Pioneers of the AI Control paradigm (red-team/blue-team protocols & Pareto frontiers), causal scrubbing, and alignment-faking research.",
      },
      zh: {
        name: "Redwood Research",
        role: "独立研究机构",
        focus: "AI 控制范式（红蓝对抗协议与帕累托前沿）开创者，以及因果洗刷（Causal Scrubbing）与对齐伪装合作研究。",
      },
    },
    {
      id: "aisi",
      url: "https://www.aisi.gov.uk/",
      domain: "aisi.gov.uk",
      category: "evals",
      phases: [6, 7, 10],
      svg: `<svg viewBox="0 0 32 32" fill="none" aria-hidden="true"><path d="M16 4 6 8.2v7.2c0 6.5 4.3 11.4 10 13.6 5.7-2.2 10-7.1 10-13.6V8.2L16 4Z" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"/><path d="M11 16h10M16 11v10" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/></svg>`,
      en: {
        name: "UK AI Security Institute",
        role: "Public Safety Institute",
        focus: "Inspect AI open-source evaluation harness, pre-deployment frontier testing, asynchronous control protocols, and structured safety case templates.",
      },
      zh: {
        name: "英国 AI 安全研究所（AISI）",
        role: "公共安全评测机构",
        focus: "开源 Inspect AI 智能体评测框架、部署前前沿风险测试、异步控制研究与结构化安全论证模板。",
      },
    },
    {
      id: "metr",
      url: "https://metr.org/",
      domain: "metr.org",
      category: "evals",
      phases: [7, 10],
      svg: `<svg viewBox="0 0 32 32" fill="none" aria-hidden="true"><circle cx="16" cy="16" r="10.5" stroke="currentColor" stroke-width="1.8"/><path d="M16 5.5v4m0 13v4M5.5 16h4m13 0h4" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/><path d="M11 20c2-5 5-8 10-8" stroke="currentColor" stroke-width="2" stroke-linecap="round"/><circle cx="21" cy="12" r="2" fill="currentColor"/></svg>`,
      en: {
        name: "METR",
        role: "Independent Evaluator",
        focus: "Autonomous replication & AI R&D capability evaluations, agentic task time-horizon scaling benchmarks, and rigorous elicitation standards.",
      },
      zh: {
        name: "METR",
        role: "独立前沿评测机构",
        focus: "自主复制与 AI 研发危险能力评测、长程智能体任务时间跨度标尺与能力激发规范。",
      },
    },
    {
      id: "apollo",
      url: "https://www.apolloresearch.ai/",
      domain: "apolloresearch.ai",
      category: "evals",
      phases: [2, 6, 7],
      svg: `<svg viewBox="0 0 32 32" fill="none" aria-hidden="true"><path d="M16 5 6.5 25.5h4.2l5.3-11.8 5.3 11.8h4.2L16 5Z" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"/><ellipse cx="16" cy="20" rx="11.5" ry="4" transform="rotate(-14 16 20)" stroke="currentColor" stroke-width="1.6"/></svg>`,
      en: {
        name: "Apollo Research",
        role: "Scheming & Evals",
        focus: "In-context scheming model organisms, covert sabotage & sandbagging evaluations, and pre-deployment deception audits.",
      },
      zh: {
        name: "Apollo Research",
        role: "密谋与欺骗评测",
        focus: "上下文密谋模型生物体构造、隐蔽破坏与沙袋伪装评测以及部署前欺骗性行为审计。",
      },
    },
    {
      id: "cais",
      url: "https://www.safe.ai/",
      domain: "safe.ai",
      category: "evals",
      phases: [3, 5, 7],
      svg: `<svg viewBox="0 0 32 32" fill="none" aria-hidden="true"><circle cx="16" cy="16" r="11" stroke="currentColor" stroke-width="1.8"/><circle cx="16" cy="16" r="6.5" stroke="currentColor" stroke-width="1.6" stroke-dasharray="3 2"/><circle cx="16" cy="16" r="2.5" fill="currentColor"/></svg>`,
      en: {
        name: "Center for AI Safety",
        role: "Research & Benchmarks",
        focus: "Representation engineering, latent circuit breakers, tamper-resistant safeguards (TAR), machine unlearning, and hazardous capability benchmarks.",
      },
      zh: {
        name: "AI 安全中心（CAIS）",
        role: "研究与基准机构",
        focus: "表征工程、潜空间断路器、抗篡改防护（TAR）、机器遗忘以及高危能力评测基准。",
      },
    },
    {
      id: "mats",
      url: "https://www.matsprogram.org/",
      domain: "matsprogram.org",
      category: "ecosystem",
      phases: [3, 9, 10],
      svg: `<svg viewBox="0 0 32 32" fill="none" aria-hidden="true"><path d="M16 7 7 23h18L16 7Z" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"/><circle cx="16" cy="7" r="2.4" fill="currentColor"/><circle cx="7" cy="23" r="2.4" fill="currentColor"/><circle cx="25" cy="23" r="2.4" fill="currentColor"/></svg>`,
      en: {
        name: "MATS Program",
        role: "Research Fellowship",
        focus: "Independent mentorship seminar connecting technical fellows with senior researchers across mechanistic interpretability, control, and governance.",
      },
      zh: {
        name: "MATS 研究学者项目",
        role: "研究奖学金与培养",
        focus: "独立研究导师计划，连接技术学者与前沿实验室在可解释性、AI 控制与技术治理方向的一线导师。",
      },
    },
    {
      id: "farai",
      url: "https://far.ai/",
      domain: "far.ai",
      category: "ecosystem",
      phases: [5, 6, 7],
      svg: `<svg viewBox="0 0 32 32" fill="none" aria-hidden="true"><path d="M4 23h24M8 23l8-15 8 15" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/><path d="M11.5 16.5h9" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/><circle cx="16" cy="8" r="2" fill="currentColor"/></svg>`,
      en: {
        name: "FAR.AI",
        role: "Robustness & Control",
        focus: "Adversarial robustness, automated red-teaming, AI control tooling, and empirical verification infrastructure.",
      },
      zh: {
        name: "FAR.AI",
        role: "鲁棒性与控制研究",
        focus: "对抗鲁棒性、自动化红队测试、AI 控制基础设施与实证安全验证工程。",
      },
    },
    {
      id: "miri",
      url: "https://intelligence.org/",
      domain: "intelligence.org",
      category: "ecosystem",
      phases: [1, 9],
      svg: `<svg viewBox="0 0 32 32" fill="none" aria-hidden="true"><circle cx="13" cy="16" r="7.5" stroke="currentColor" stroke-width="1.8"/><circle cx="19" cy="16" r="7.5" stroke="currentColor" stroke-width="1.8"/></svg>`,
      en: {
        name: "MIRI",
        role: "Agent Foundations",
        focus: "Foundational theory on Goodhart's Law taxonomies, embedded agency, logical induction, corrigibility, and decision-theoretic alignment.",
      },
      zh: {
        name: "机器智能研究所（MIRI）",
        role: "智能体基础理论",
        focus: "古德哈特四分法、嵌入式代理（Embedded Agency）、逻辑归纳、可修正性与决策论对齐奠基研究。",
      },
    },
    {
      id: "govai",
      url: "https://www.governance.ai/",
      domain: "governance.ai",
      category: "ecosystem",
      phases: [8, 9, 10],
      svg: `<svg viewBox="0 0 32 32" fill="none" aria-hidden="true"><path d="M5 11h22M7 25h18M9 11v14M16 11v14M23 11v14M16 5l9 6H7l9-6Z" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"/></svg>`,
      en: {
        name: "GovAI",
        role: "Technical Governance",
        focus: "Compute governance, hardware-enabled verification treaties, frontier deployment liability, and international institutional design.",
      },
      zh: {
        name: "AI 治理中心（GovAI）",
        role: "技术治理与政策",
        focus: "算力治理、硬件赋能国际核查条约、前沿模型部署责任制度与跨国安全机制设计。",
      },
    },
  ];

  const CATEGORY_LABELS = {
    en: [
      { id: "all", label: "All (12)" },
      { id: "research", label: "Frontier Labs" },
      { id: "evals", label: "Evals & Institutes" },
      { id: "ecosystem", label: "Fellowships & Policy" },
    ],
    zh: [
      { id: "all", label: "全部 (12)" },
      { id: "research", label: "前沿研究实验室" },
      { id: "evals", label: "独立评测与安全机构" },
      { id: "ecosystem", label: "奖学金、理论与治理" },
    ],
  };

  function escapeHtml(str) {
    return String(str)
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");
  }

  function renderOrgsDirectory(gridId, filterId, lang) {
    const grid = document.getElementById(gridId);
    const filterWrap = document.getElementById(filterId);
    if (!grid) return;

    const l = lang === "zh" ? "zh" : "en";
    let activeCategory = "all";

    function paintFilters() {
      if (!filterWrap) return;
      const cats = CATEGORY_LABELS[l] || CATEGORY_LABELS.en;
      filterWrap.innerHTML = cats
        .map(
          (c) =>
            `<button type="button" class="filter-pill ${activeCategory === c.id ? "is-active" : ""}" id="org-cat-${c.id}" data-org-cat="${c.id}" aria-pressed="${activeCategory === c.id}">${escapeHtml(c.label)}</button>`
        )
        .join("");

      filterWrap.querySelectorAll("button[data-org-cat]").forEach((btn) => {
        btn.addEventListener("click", () => {
          activeCategory = btn.getAttribute("data-org-cat") || "all";
          paintFilters();
          paintCards();
        });
      });
    }

    function paintCards() {
      const items = ORGS.filter((o) => activeCategory === "all" || o.category === activeCategory);
      grid.innerHTML = items
        .map((org) => {
          const meta = org[l] || org.en;
          const phaseTags = org.phases.map((p) => `P${String(p).padStart(2, "0")}`).join(" · ");
          return `
            <a class="org-card" id="org-card-${org.id}" href="${escapeHtml(org.url)}" target="_blank" rel="noopener noreferrer">
              <div class="org-card-top">
                <div class="org-logo-wrap">${org.svg}</div>
                <div class="org-title-wrap">
                  <div class="org-name-row">
                    <h3 class="org-name">${escapeHtml(meta.name)}</h3>
                    <span class="org-arrow" aria-hidden="true">↗</span>
                  </div>
                  <div class="org-domain mono">${escapeHtml(org.domain)}</div>
                </div>
              </div>
              <p class="org-focus">${escapeHtml(meta.focus)}</p>
              <div class="org-meta-row">
                <span class="org-role">${escapeHtml(meta.role)}</span>
                <span class="org-phases mono tabular">${escapeHtml(phaseTags)}</span>
              </div>
            </a>
          `;
        })
        .join("");
    }

    paintFilters();
    paintCards();
  }

  function renderPhaseOrgsStrip(containerId, phaseNum, lang) {
    const el = document.getElementById(containerId);
    if (!el) return;

    const l = lang === "zh" ? "zh" : "en";
    const matched = phaseNum
      ? ORGS.filter((o) => o.phases.includes(Number(phaseNum)))
      : ORGS.filter((o) => ["anthropic", "deepmind", "aisi", "redwood", "mats"].includes(o.id));

    if (matched.length === 0) {
      el.hidden = true;
      return;
    }

    const heading =
      l === "zh"
        ? phaseNum
          ? `第 ${phaseNum} 阶段相关研究机构参考`
          : "核心引用研究机构参考"
        : phaseNum
          ? `Related Organizations · Phase ${phaseNum}`
          : "Primary Reference Organizations";

    el.hidden = false;
    el.innerHTML = `
      <div class="reader-orgs-label">${escapeHtml(heading)}</div>
      <div class="reader-orgs-list">
        ${matched
          .map((org) => {
            const meta = org[l] || org.en;
            return `
              <a class="reader-org-pill" href="${escapeHtml(org.url)}" target="_blank" rel="noopener noreferrer" title="${escapeHtml(meta.focus)}">
                <span class="reader-org-icon">${org.svg}</span>
                <span>${escapeHtml(meta.name)}</span>
                <span class="reader-org-ext" aria-hidden="true">↗</span>
              </a>
            `;
          })
          .join("")}
      </div>
    `;
  }

  document.addEventListener("DOMContentLoaded", () => {
    const lang = document.documentElement.getAttribute("data-lang") === "zh" ? "zh" : "en";
    if (document.getElementById("orgs-grid")) {
      renderOrgsDirectory("orgs-grid", "orgs-filters", lang);
    }
  });

  global.CourseOrgs = {
    ORGS,
    renderOrgsDirectory,
    renderPhaseOrgsStrip,
  };
})(window);
