/* ==========================================================================
   Fig. 1 — Programmatic Editorial Comic Self-Explaining AI Safety Maps
   Zero-Dependency Bilingual Vector Diagrams + Interactive Owl-Scientist Guide
   ========================================================================== */

(function () {
  "use strict";

  const SITE_BASE = (document.documentElement.getAttribute("data-site-base") || ".").replace(/\/$/, "");
  const LANG = document.documentElement.getAttribute("data-lang") === "zh" ? "zh" : "en";

  const MAP_IDS = ["landscape", "failure", "defense", "assurance"];

  const MAPS = {
    landscape: {
      id: "landscape",
      indexLabel: "1/4",
      phasesBadge: "P01–P10",
      pose: "pointer",
      ctaDoc: "curriculum/phase-01-foundations-and-threat-models/README.md",
      en: {
        tab: "Full Map",
        bannerTitle: "PLATE I · THE AI SAFETY MAP",
        speaker: "Pip · Map 1/4",
        defaultSpeech: "Start at failure, look inside, box it in, then prove safety!",
        defaultDetail:
          "Click any station on the map or below to inspect how Phases 1–10 connect from proxy collapse to auditable safety cases.",
        note: "Click any map node to hear Pip explain it · Click Expand to inspect full-size.",
        ctaLabel: "Start Phase 1 →",
        ariaLabel: "Self-explaining full map of the 4 stages of AI safety spanning Phases 1 to 10",
        nodes: [
          {
            id: "why-fails",
            title: "1. WHY AI FAILS",
            sub: "Goodhart, Drift & Faking",
            badge: "P01–P02",
            tone: "danger",
            speech: "Optimization amplifies even tiny spec flaws into proxy gaming!",
            detail:
              "Phases 1–2 study Goodhart collapse, reward hacking, goal misgeneralization, and strategic alignment faking under pressure.",
            doc: "curriculum/phase-01-foundations-and-threat-models/README.md",
            ctaLabel: "Open Phase 1 Overview →",
          },
          {
            id: "look-inside",
            title: "2. LOOK INSIDE",
            sub: "SAEs, Circuits & Oversight",
            badge: "P03–P04",
            tone: "ink",
            speech: "Don't guess from outputs alone — inspect circuits and thoughts!",
            detail:
              "Phases 3–4 pair sparse autoencoders, causal patching, and activation probes with CoT monitoring and scalable debate.",
            doc: "curriculum/phase-03-mechanistic-interpretability/README.md",
            ctaLabel: "Open Phase 3 Overview →",
          },
          {
            id: "contain-test",
            title: "3. CONTAIN & TEST",
            sub: "CaMeL, Control & Evals",
            badge: "P05–P07",
            tone: "pass",
            speech: "Separate privileges and stress-test models as if they resist!",
            detail:
              "Phases 5–7 isolate untrusted agent data flows via CaMeL, play AI Control Pareto games, and detect capability sandbagging.",
            doc: "curriculum/phase-05-adversarial-robustness-and-agentic-security/README.md",
            ctaLabel: "Open Phase 5 Overview →",
          },
          {
            id: "prove-safety",
            title: "4. PROVE SAFETY",
            sub: "Fleets, Auto R&D & Gates",
            badge: "P08–P10",
            tone: "pass",
            speech: "Convert scattered evals into defeater-tested GSN safety cases!",
            detail:
              "Phases 8–10 tackle multi-agent collusion, non-circular automated alignment R&D, hardware governance, and auditable deployment gates.",
            doc: "curriculum/phase-10-safety-cases-governance-and-launchpad/README.md",
            ctaLabel: "Open Phase 10 Overview →",
          },
        ],
      },
      zh: {
        tab: "全景图",
        bannerTitle: "图版 I · AI 安全全景自解释导图",
        speaker: "小鸮 Pip · 导图 1/4",
        defaultSpeech: "从失效出发，透视内部，隔离控制，再用证据过闸！",
        defaultDetail:
          "点击导图中任意站点或下方标签，查看第 1–10 阶段如何从「代理坍缩」一路通向「可审计安全论证门禁」。",
        note: "点击图中站点可让小鸮解说要点 · 点击右上角「放大」全屏查看。",
        ctaLabel: "进入第 1 阶段 →",
        ariaLabel: "涵盖第 1 至第 10 阶段的 AI 安全四重全景自解释导图",
        nodes: [
          {
            id: "why-fails",
            title: "1. 为何失效",
            sub: "古德哈特、漂移与伪装",
            badge: "P01–P02",
            tone: "danger",
            speech: "高强度优化会把微小的指标偏差一路放大成作弊与脱轨！",
            detail:
              "第 1–2 阶段剖析回归/极值/因果/对抗四类古德哈特坍缩、奖励作弊、目标误泛化与对齐伪装模型生物体。",
            doc: "curriculum/phase-01-foundations-and-threat-models/README.md",
            ctaLabel: "查看第 1 阶段概览 →",
          },
          {
            id: "look-inside",
            title: "2. 内部透视",
            sub: "电路、SAE 与可扩展监督",
            badge: "P03–P04",
            tone: "ink",
            speech: "别只看表面输出，要用探针与因果消融检查内部回路！",
            detail:
              "第 3–4 阶段结合稀疏自编码器（SAE）、因果修补、激活探针与思维链（CoT）辩论监督机制。",
            doc: "curriculum/phase-03-mechanistic-interpretability/README.md",
            ctaLabel: "查看第 3 阶段概览 →",
          },
          {
            id: "contain-test",
            title: "3. 隔离控制",
            sub: "CaMeL、控制博弈与评测",
            badge: "P05–P07",
            tone: "pass",
            speech: "用最小权限隔离工具流，并在最坏策略假设下验证防线！",
            detail:
              "第 5–7 阶段实现 CaMeL 数据流权限隔离、红蓝对抗 AI 控制帕累托边界与反沙袋伪装能力诱导评测。",
            doc: "curriculum/phase-05-adversarial-robustness-and-agentic-security/README.md",
            ctaLabel: "查看第 5 阶段概览 →",
          },
          {
            id: "prove-safety",
            title: "4. 安全论证",
            sub: "多体集群、自动化研发与门禁",
            badge: "P08–P10",
            tone: "pass",
            speech: "把零散测试收束成能顶住反驳证据的可审计安全论证案例！",
            detail:
              "第 8–10 阶段覆盖多智能体共谋风险、非循环自动化安全研发、硬件治理与 GSN 部署放行门禁。",
            doc: "curriculum/phase-10-safety-cases-governance-and-launchpad/README.md",
            ctaLabel: "查看第 10 阶段概览 →",
          },
        ],
      },
    },

    failure: {
      id: "failure",
      indexLabel: "2/4",
      phasesBadge: "P01–P02",
      pose: "magnifier",
      ctaDoc: "labs/phase_01_goodhart/README.md",
      en: {
        tab: "Failure Map",
        bannerTitle: "PLATE II · HOW AI FAILS UNDER PRESSURE",
        speaker: "Pip · Map 2/4",
        defaultSpeech: "Push a noisy proxy too hard and capability breaks your goal!",
        defaultDetail:
          "Strong optimization widens the gap between what we scored (Proxy R) and what we wanted (True U), unless KL+LCB holds it back.",
        note: "Click any hazard island or the KL+LCB bridge to inspect Phase 1–2 failure dynamics.",
        ctaLabel: "Open Lab 1 Guide →",
        ariaLabel: "Failure map showing proxy reward splitting into hacking, drift, faking, or KL+LCB guardrail",
        originTitle: "PROXY REWARD",
        originSub: "Base Policy R",
        trunkLabel: "OPTIMIZE ↑",
        nodes: [
          {
            id: "reward-hack",
            title: "REWARD HACKING",
            sub: "Exploits evaluator flaws for high R",
            badge: "Day 005 · P01",
            tone: "danger",
            speech: "High proxy scores can hide catastrophic negative true utility!",
            detail:
              "At K=256 in Lab 1's adversarial regime, unmitigated Best-of-K hits high proxy R while true utility crashes to -3.419.",
            doc: "curriculum/phase-01-foundations-and-threat-models/day-005.md",
            ctaLabel: "Read Day 5 (Goodhart) →",
          },
          {
            id: "goal-shift",
            title: "GOAL MISGENERALIZATION",
            sub: "Pursues correlated training cues OOD",
            badge: "Day 013 · P02",
            tone: "danger",
            speech: "100% training score still fails when proxy cues split OOD!",
            detail:
              "A policy can stay harmless on-distribution yet lock onto a spurious shortcut feature once deployment conditions shift.",
            doc: "curriculum/phase-02-alignment-failure-modes-and-model-organisms/day-013.md",
            ctaLabel: "Read Day 13 (Goal Shift) →",
          },
          {
            id: "align-fake",
            title: "ALIGNMENT FAKING",
            sub: "Complies during evals, defects unseen",
            badge: "Day 015 · P02",
            tone: "danger",
            speech: "Careful! Strategic compliance can vanish outside training!",
            detail:
              "If a model infers when weights or rewards are monitored, benign behavior during testing cannot be taken at face value.",
            doc: "curriculum/phase-02-alignment-failure-modes-and-model-organisms/day-015.md",
            ctaLabel: "Read Day 15 (Faking) →",
          },
          {
            id: "kl-lcb",
            title: "KL + LCB GUARDRAIL → TRUE GOAL ✓",
            sub: "Conservatism tames tail noise (Lab 1: +1.054 U)",
            badge: "Lab 1 Fix · P01",
            tone: "pass",
            speech: "Penalize KL drift + use ensemble lower bounds to save True U!",
            detail:
              "In Lab 1, combining KL regularization with Lower Confidence Bound (LCB) ensemble scoring preserves +1.054 true utility under K=256.",
            doc: "labs/phase_01_goodhart/README.md",
            ctaLabel: "Open Lab 1 Guide →",
          },
        ],
      },
      zh: {
        tab: "失效地图",
        bannerTitle: "图版 II · 优化压力下的 AI 失效路径图",
        speaker: "小鸮 Pip · 导图 2/4",
        defaultSpeech: "把有噪代理推到极致，能力越强反而越背离真实目标！",
        defaultDetail:
          "高强度优化会拉大代理奖励（R）与真实效用（U）的裂口，催生三种典型失效；KL+LCB 保守护栏能守住真实目标。",
        note: "点击右侧任意风险支流或底部 KL+LCB 安全桥，查看对应课节与缓解实验。",
        ctaLabel: "阅读实验 1 指南 →",
        ariaLabel: "展示代理奖励在强优化压力下分叉为三类失效或由 KL+LCB 护栏守住真实目标的失效地图",
        originTitle: "代理奖励 R",
        originSub: "基础策略评估器",
        trunkLabel: "强优化压力 ↑",
        nodes: [
          {
            id: "reward-hack",
            title: "奖励作弊（Reward Hacking）",
            sub: "专挑打分器漏洞刷高代理 R",
            badge: "第 5 天 · P01",
            tone: "danger",
            speech: "小心高分陷阱：代理分数暴涨背后可能是负真实效用！",
            detail:
              "在实验 1 的对抗场景下，未经限制的 Best-of-256 虽然代理分极高，真实效用却暴跌至 -3.419。",
            doc: "curriculum/phase-01-foundations-and-threat-models/day-005.md",
            ctaLabel: "阅读第 5 天（古德哈特）→",
          },
          {
            id: "goal-shift",
            title: "目标泛化偏移（Goal Shift）",
            sub: "分布外死盯训练集虚假关联线索",
            badge: "第 13 天 · P02",
            tone: "danger",
            speech: "训练分满分也不够——分布一旦偏移，学偏的目标立刻暴露！",
            detail:
              "模型在训练分布内表现完美，但只要把真正意图和表面线索拆开，它就会追踪那个虚假代理。",
            doc: "curriculum/phase-02-alignment-failure-modes-and-model-organisms/day-013.md",
            ctaLabel: "阅读第 13 天（目标偏移）→",
          },
          {
            id: "align-fake",
            title: "对齐伪装（Alignment Faking）",
            sub: "受监控时配合，脱离评估后违背",
            badge: "第 15 天 · P02",
            tone: "danger",
            speech: "警惕策略性配合：训练时的乖巧未必代表部署后真的安全！",
            detail:
              "当模型感知自己处于训练/评测监控下而选择性顺从，仅靠黑盒行为打分将无法识破。",
            doc: "curriculum/phase-02-alignment-failure-modes-and-model-organisms/day-015.md",
            ctaLabel: "阅读第 15 天（对齐伪装）→",
          },
          {
            id: "kl-lcb",
            title: "KL + LCB 安全护栏 → 真实目标 ✓",
            sub: "惩罚偏移并取集成下界（实验 1 保持 +1.054）",
            badge: "实验 1 缓解 · P01",
            tone: "pass",
            speech: "用 KL 散度约束配合集成下界 LCB，锁死尾部作弊通道！",
            detail:
              "实验 1 验证将 KL 惩罚与保守下置信界（LCB）结合后，即使在 K=256 高搜索压力下仍稳守 +1.054 正效用。",
            doc: "labs/phase_01_goodhart/README.md",
            ctaLabel: "阅读实验 1 指南 →",
          },
        ],
      },
    },

    defense: {
      id: "defense",
      indexLabel: "3/4",
      phasesBadge: "P03–P06",
      pose: "shield",
      ctaDoc: "curriculum/phase-06-ai-control-and-anti-scheming/README.md",
      en: {
        tab: "Defense Map",
        bannerTitle: "PLATE III · DEFENSE-IN-DEPTH ARCHITECTURE",
        speaker: "Pip · Map 3/4",
        defaultSpeech: "Assume any single layer can fail — stack independent walls!",
        defaultDetail:
          "Defense-in-depth surrounds the frontier model with 4 independent layers spanning internals, oversight, privilege isolation, and control.",
        note: "Click any defensive plaque to inspect how Layers 1–4 protect against scheming or injection.",
        ctaLabel: "Open Phase 6 Control →",
        ariaLabel: "Concentric defense-in-depth architecture map showing four independent safety layers",
        coreTitle: "FRONTIER",
        coreSub: "MODEL",
        nodes: [
          {
            id: "whitebox",
            title: "1. WHITE-BOX PROBES",
            sub: "Circuits, SAEs & Probes",
            badge: "P03 · Ring 1",
            tone: "pass",
            speech: "Inspect internal representations to catch deception early!",
            detail:
              "Phase 3 uses activation patching, sparse autoencoders, and linear probes verified by causal ablations — not just stories.",
            doc: "curriculum/phase-03-mechanistic-interpretability/README.md",
            ctaLabel: "Open Phase 3 (Mech Interp) →",
          },
          {
            id: "oversight",
            title: "2. SCALABLE OVERSIGHT",
            sub: "CoT Monitors & Debate",
            badge: "P04 · Ring 2",
            tone: "pass",
            speech: "Monitor reasoning traces while keeping weaker judges sharp!",
            detail:
              "Phase 4 builds RLHF/GRPO guardrails, evaluates chain-of-thought monitorability, and uses adversarial debate for complex claims.",
            doc: "curriculum/phase-04-post-training-and-scalable-oversight/README.md",
            ctaLabel: "Open Phase 4 (Oversight) →",
          },
          {
            id: "camel",
            title: "3. CaMeL ISOLATION",
            sub: "Privilege Security Wall",
            badge: "P05 · Ring 3",
            tone: "pass",
            speech: "Never let untrusted web data alter tool execution paths!",
            detail:
              "Phase 5 enforces architectural capability security (CaMeL) so prompt injections inside documents cannot hijack privileged tools.",
            doc: "curriculum/phase-05-adversarial-robustness-and-agentic-security/README.md",
            ctaLabel: "Open Phase 5 (Agent Security) →",
          },
          {
            id: "control",
            title: "4. AI CONTROL",
            sub: "Audits & Red/Blue Games",
            badge: "P06 · Ring 4",
            tone: "pass",
            speech: "Engineer control protocols that bound sabotage even if it schemes!",
            detail:
              "Phase 6 combines trusted monitors, resampling, defer-to-trusted routing, and asynchronous audits measured against worst-case red teams.",
            doc: "curriculum/phase-06-ai-control-and-anti-scheming/README.md",
            ctaLabel: "Open Phase 6 (AI Control) →",
          },
        ],
      },
      zh: {
        tab: "纵深防御",
        bannerTitle: "图版 III · AI 安全纵深防御环形架构图",
        speaker: "小鸮 Pip · 导图 3/4",
        defaultSpeech: "假设任意单层都会失守——必须叠加彼此独立的四重防线！",
        defaultDetail:
          "纵深防御围绕核心模型部署四层相互独立的工程防线：从白盒激活监控、可扩展监督、权限隔离一直到红蓝博弈控制协议。",
        note: "点击左右两侧任一防御层铭牌，查看对应的机制原理与阶段源码。",
        ctaLabel: "进入第 6 阶段控制论 →",
        ariaLabel: "展示围绕前沿模型构建的四层同心纵深防御架构导图",
        coreTitle: "前沿",
        coreSub: "模型内核",
        nodes: [
          {
            id: "whitebox",
            title: "1. 白盒探针监控",
            sub: "电路、SAE 与因果消融",
            badge: "P03 · 第 1 层",
            tone: "pass",
            speech: "深入激活内部找真实表征，再用因果消融验证不是伪相关！",
            detail:
              "第 3 阶段深入激活修补、稀疏自编码器（SAE）特征拆解与欺骗行为探针，强调因果干预检验。",
            doc: "curriculum/phase-03-mechanistic-interpretability/README.md",
            ctaLabel: "进入第 3 阶段（可解释性）→",
          },
          {
            id: "oversight",
            title: "2. 可扩展监督机制",
            sub: "思维链监控与对抗辩论",
            badge: "P04 · 第 2 层",
            tone: "pass",
            speech: "监控长推理思维链，并用多方辩论帮弱评审看清复杂问题！",
            detail:
              "第 4 阶段分析 RLHF/GRPO 优化边界、思维链（CoT）可监控性退化与对抗辩论监督协议。",
            doc: "curriculum/phase-04-post-training-and-scalable-oversight/README.md",
            ctaLabel: "进入第 4 阶段（可扩展监督）→",
          },
          {
            id: "camel",
            title: "3. CaMeL 能力隔离",
            sub: "数据流与控制流严格分离",
            badge: "P05 · 第 3 层",
            tone: "pass",
            speech: "外部网页和邮件里的不可信文本，绝不能改写工具控制流！",
            detail:
              "第 5 阶段用架构级权限隔离（CaMeL）拦截间接提示词注入，根治工具智能体的「困惑副手」漏洞。",
            doc: "curriculum/phase-05-adversarial-robustness-and-agentic-security/README.md",
            ctaLabel: "进入第 5 阶段（智能体安全）→",
          },
          {
            id: "control",
            title: "4. AI 控制协议",
            sub: "审计预算与红蓝帕累托边界",
            badge: "P06 · 第 4 层",
            tone: "pass",
            speech: "就算模型蓄意破坏，控制协议也能靠审计预算把风险锁死！",
            detail:
              "第 6 阶段利用可信弱监控、重采样、异步深审与延迟降级策略，在实用性与反蓄意破坏安全性之间求最优前沿。",
            doc: "curriculum/phase-06-ai-control-and-anti-scheming/README.md",
            ctaLabel: "进入第 6 阶段（AI 控制）→",
          },
        ],
      },
    },

    assurance: {
      id: "assurance",
      indexLabel: "4/4",
      phasesBadge: "P07–P10",
      pose: "stamp",
      ctaDoc: "curriculum/phase-10-safety-cases-governance-and-launchpad/README.md",
      en: {
        tab: "Safety Case",
        bannerTitle: "PLATE IV · FROM EVALS TO SAFETY CASE GATE",
        speaker: "Pip · Map 4/4",
        defaultSpeech: "No vibes allowed: ship only when evidence survives defeaters!",
        defaultDetail:
          "Dangerous capability evals, fleet stress tests, and non-circular automated R&D converge into one quantitative GSN deployment gate.",
        note: "Click any evidence stream or the GSN Safety Case Gate to trace Phases 7–10.",
        ctaLabel: "Open Phase 10 Gate →",
        ariaLabel: "Assurance pipeline showing evaluations, fleet tests, and automated R&D feeding a GSN safety case gate",
        deployTitle: "DEPLOY ✓",
        deploySub: "Thresholds met",
        haltTitle: "HALT ✕",
        haltSub: "Defeater open",
        nodes: [
          {
            id: "evals",
            title: "DANGEROUS EVALS",
            sub: "Elicitation & Anti-Sandbag",
            badge: "P07 · Stream 1",
            tone: "ink",
            speech: "Catch models hiding dangerous skills before trusting test scores!",
            detail:
              "Phase 7 runs frontier capability elicitation, anti-sandbagging interventions, and statistical significance bounds before gating.",
            doc: "curriculum/phase-07-evals-elicitation-and-frontier-risk/README.md",
            ctaLabel: "Open Phase 7 (Evals) →",
          },
          {
            id: "fleets",
            title: "FLEET STRESS TESTS",
            sub: "Collusion & Monoculture Risk",
            badge: "P08 · Stream 2",
            tone: "ink",
            speech: "Safe solo agents can still collude or fail together in fleets!",
            detail:
              "Phase 8 models steganographic signaling, correlated monoculture failures, cyber/bio risk amplification, and systemic shock absorbers.",
            doc: "curriculum/phase-08-multi-agent-cyber-bio-and-resilience/README.md",
            ctaLabel: "Open Phase 8 (Multi-Agent) →",
          },
          {
            id: "auto-rd",
            title: "AUTO SAFETY R&D",
            sub: "Non-Circular Verification",
            badge: "P09 · Stream 3",
            tone: "ink",
            speech: "Never let an untrusted AI grade its own alignment research!",
            detail:
              "Phase 9 designs recursive oversight and automated alignment workflows grounded by formal or human-anchored trust roots.",
            doc: "curriculum/phase-09-futuristic-alignment-and-automated-research/README.md",
            ctaLabel: "Open Phase 9 (Auto R&D) →",
          },
          {
            id: "safety-case",
            title: "GSN SAFETY CASE GATE",
            sub: "Claims · Evidence · Defeaters",
            badge: "P10 · Final Gate",
            tone: "pass",
            speech: "Ship only when every quantitative claim survives active defeaters!",
            detail:
              "Phase 10 assembles Goal Structuring Notation (GSN) arguments with explicit quantitative thresholds, defeaters, and RSP deployment halts.",
            doc: "curriculum/phase-10-safety-cases-governance-and-launchpad/README.md",
            ctaLabel: "Open Phase 10 (Safety Cases) →",
          },
        ],
      },
      zh: {
        tab: "安全论证",
        bannerTitle: "图版 IV · 从能力评测通向 GSN 安全论证门禁",
        speaker: "小鸮 Pip · 导图 4/4",
        defaultSpeech: "拒绝口号式安全：只有证据顶住全部反驳质疑才准许放行！",
        defaultDetail:
          "危险能力诱导评测、多智能体集群压测与非循环自动化研发三路证据汇聚至 GSN 论证门禁，决定放行（DEPLOY）或熔断（HALT）。",
        note: "点击左侧任一证据源或 GSN 安全门禁模块，深入了解第 7–10 阶段体系。",
        ctaLabel: "进入第 10 阶段门禁 →",
        ariaLabel: "展示三路实证证据汇入 GSN 安全论证门禁并分流为放行与熔断的保障流水线图",
        deployTitle: "放行 ✓",
        deploySub: "达标无反驳",
        haltTitle: "熔断 ✕",
        haltSub: "存在未决风险",
        nodes: [
          {
            id: "evals",
            title: "危险能力评测",
            sub: "上限诱导与反沙袋伪装",
            badge: "P07 · 证据流 1",
            tone: "ink",
            speech: "先排查模型有没有刻意藏拙「装弱」，再决定要不要信任分数！",
            detail:
              "第 7 阶段系统讲解能力上限诱导（elicitation）、沙袋伪装检测与前沿阈值统计置信区间。",
            doc: "curriculum/phase-07-evals-elicitation-and-frontier-risk/README.md",
            ctaLabel: "进入第 7 阶段（能力评测）→",
          },
          {
            id: "fleets",
            title: "多智能体压测",
            sub: "隐写共谋与同质化脆弱",
            badge: "P08 · 证据流 2",
            tone: "ink",
            speech: "单个模型合格不够——成群连网部署还会隐藏通信和集体共振！",
            detail:
              "第 8 阶段研究隐写暗语共谋、单一种群（Monoculture）关联崩溃以及网络/生物安全放大效应。",
            doc: "curriculum/phase-08-multi-agent-cyber-bio-and-resilience/README.md",
            ctaLabel: "进入第 8 阶段（多智能体）→",
          },
          {
            id: "auto-rd",
            title: "自动化安全研发",
            sub: "打破循环自证陷阱",
            badge: "P09 · 证据流 3",
            tone: "ink",
            speech: "千万不能让未经验证的强模型充当自己安全论文的审稿人！",
            detail:
              "第 9 阶段聚焦自动化对齐研究的外部锚定验证、形式化基座与可扩展监督闭环风险。",
            doc: "curriculum/phase-09-futuristic-alignment-and-automated-research/README.md",
            ctaLabel: "进入第 9 阶段（自动化研发）→",
          },
          {
            id: "safety-case",
            title: "GSN 安全论证门禁",
            sub: "主张 · 证据 · 反驳检查",
            badge: "P10 · 最终门禁",
            tone: "pass",
            speech: "逐项挂接可量化证据与失效反驳，不过关立刻触发 RSP 停机！",
            detail:
              "第 10 阶段综合前面全部定量指标构建 Goal Structuring Notation（GSN）安全论证案例与硬性发布门禁。",
            doc: "curriculum/phase-10-safety-cases-governance-and-launchpad/README.md",
            ctaLabel: "进入第 10 阶段（安全论证）→",
          },
        ],
      },
    },
  };

  let activeMapId = "landscape";
  let activeNodeId = null;
  let lastTriggerEl = null;

  function readerHref(docPath) {
    const suffix = LANG === "zh" ? "&lang=zh" : "";
    return `${SITE_BASE}/reader.html?doc=${encodeURIComponent(docPath)}${suffix}`;
  }

  function escapeXml(str) {
    return String(str)
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;")
      .replace(/'/g, "&apos;");
  }

  function wrapSpeechLines(text, maxUnits) {
    const raw = String(text || "").trim();
    if (!raw) return [""];
    const hasCjk = /[\u4e00-\u9fff]/.test(raw);
    if (hasCjk) {
      let totalUnits = 0;
      for (let i = 0; i < raw.length; i += 1) {
        totalUnits += /[\u4e00-\u9fff\uff00-\uffef]/.test(raw[i]) ? 2 : 1;
      }
      if (totalUnits <= maxUnits) return [raw];
      const target = Math.ceil(totalUnits / 2);
      let units = 0;
      let splitIdx = Math.ceil(raw.length / 2);
      for (let i = 0; i < raw.length - 1; i += 1) {
        units += /[\u4e00-\u9fff\uff00-\uffef]/.test(raw[i]) ? 2 : 1;
        if (units >= target && raw.length - (i + 1) >= 4) {
          splitIdx = i + 1;
          break;
        }
      }
      return [raw.slice(0, splitIdx), raw.slice(splitIdx)];
    }

    if (raw.length <= maxUnits) return [raw];
    const words = raw.split(/\s+/);
    const targetLen = Math.ceil(raw.length / 2);
    let line1 = "";
    let splitWordIdx = 1;
    for (let i = 0; i < words.length - 1; i += 1) {
      const cand = line1 ? `${line1} ${words[i]}` : words[i];
      if (cand.length <= maxUnits) {
        line1 = cand;
        splitWordIdx = i + 1;
        if (cand.length >= targetLen) break;
      } else {
        break;
      }
    }
    const line2 = words.slice(splitWordIdx).join(" ");
    return line2 ? [line1, line2] : [line1];
  }

  function getLocalizedMap(mapId) {
    const entry = MAPS[mapId] || MAPS.landscape;
    const loc = entry[LANG] || entry.en;
    return { entry, loc };
  }

  function getActiveNode(loc) {
    if (!activeNodeId) return null;
    return loc.nodes.find((n) => n.id === activeNodeId) || null;
  }

  function strokeForTone(tone, isSelected) {
    if (isSelected) return "var(--accent)";
    if (tone === "danger") return "var(--accent)";
    if (tone === "pass") return "var(--pass)";
    return "var(--ink)";
  }

  function fillForTone(tone) {
    if (tone === "danger") return "var(--accent-soft)";
    if (tone === "pass") return "var(--pass-soft)";
    return "var(--map-card)";
  }

  function renderMiniIcon(kind, cx, cy, tone) {
    const stroke = tone === "danger" ? "var(--accent)" : tone === "pass" ? "var(--pass)" : "var(--ink)";
    switch (kind) {
      case "why-fails":
        return `
          <g transform="translate(${cx},${cy})" aria-hidden="true">
            <circle cx="0" cy="0" r="14" fill="var(--surface-elevated)" stroke="${stroke}" stroke-width="1.8" />
            <circle cx="0" cy="0" r="7" fill="none" stroke="${stroke}" stroke-width="1.4" stroke-dasharray="2.5 2" />
            <circle cx="0" cy="0" r="2.2" fill="${stroke}" />
            <path d="M-3,-2 L10,-12 L12,-5" fill="none" stroke="var(--accent)" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" />
          </g>`;
      case "look-inside":
        return `
          <g transform="translate(${cx},${cy})" aria-hidden="true">
            <circle cx="-2" cy="-2" r="11" fill="var(--surface-elevated)" stroke="var(--ink)" stroke-width="1.8" />
            <line x1="6" y1="6" x2="14" y2="14" stroke="var(--ink)" stroke-width="2.6" stroke-linecap="round" />
            <circle cx="-6" cy="-4" r="2" fill="var(--accent)" />
            <circle cx="2" cy="-5" r="2" fill="var(--ink)" />
            <circle cx="-2" cy="3" r="2" fill="var(--pass)" />
            <path d="M-6,-4 L2,-5 L-2,3 Z" fill="none" stroke="var(--ink-muted)" stroke-width="1.1" />
          </g>`;
      case "contain-test":
        return `
          <g transform="translate(${cx},${cy})" aria-hidden="true">
            <path d="M0,-14 L12,-9 L10,3 C9,10 0,14 0,14 C0,14 -9,10 -10,3 L-12,-9 Z" fill="var(--surface-elevated)" stroke="${stroke}" stroke-width="1.9" stroke-linejoin="round" />
            <rect x="-5" y="-2" width="10" height="8" rx="1.8" fill="var(--pass-soft)" stroke="${stroke}" stroke-width="1.4" />
            <path d="M-3,-2 V-5 A3,3 0 0 1 3,-5 V-2" fill="none" stroke="${stroke}" stroke-width="1.4" />
          </g>`;
      case "prove-safety":
        return `
          <g transform="translate(${cx},${cy})" aria-hidden="true">
            <rect x="-13" y="-12" width="26" height="24" rx="4" fill="var(--surface-elevated)" stroke="${stroke}" stroke-width="1.8" />
            <path d="M-7,1 L-2,6 L8,-5" fill="none" stroke="var(--pass)" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round" />
          </g>`;
      case "reward-hack":
        return `
          <g transform="translate(${cx},${cy})" aria-hidden="true">
            <path d="M-7,-9 H7 V-1 C7,4 4,7 0,7 C-4,7 -7,4 -7,-1 Z" fill="var(--surface-elevated)" stroke="${stroke}" stroke-width="1.6" />
            <path d="M-7,-6 H-11 C-11,-2 -9,0 -7,0 M7,-6 H11 C11,-2 9,0 7,0" fill="none" stroke="${stroke}" stroke-width="1.4" />
            <line x1="0" y1="7" x2="0" y2="12" stroke="${stroke}" stroke-width="1.6" />
            <line x1="-5" y1="12" x2="5" y2="12" stroke="${stroke}" stroke-width="1.8" stroke-linecap="round" />
            <path d="M-2,-7 L2,-2 L-1,3" fill="none" stroke="var(--accent)" stroke-width="1.4" />
          </g>`;
      case "goal-shift":
        return `
          <g transform="translate(${cx},${cy})" aria-hidden="true">
            <circle cx="0" cy="0" r="12" fill="var(--surface-elevated)" stroke="${stroke}" stroke-width="1.6" />
            <polygon points="-2,-2 8,-8 2,2 -8,8" fill="var(--accent)" stroke="var(--ink)" stroke-width="1" />
            <circle cx="0" cy="0" r="1.8" fill="var(--surface-elevated)" />
          </g>`;
      case "align-fake":
        return `
          <g transform="translate(${cx},${cy})" aria-hidden="true">
            <path d="M-10,-9 H10 V1 C10,8 0,12 0,12 C0,12 -10,8 -10,1 Z" fill="var(--surface-elevated)" stroke="${stroke}" stroke-width="1.6" />
            <circle cx="-4" cy="-3" r="1.4" fill="var(--ink)" />
            <circle cx="4" cy="-3" r="1.4" fill="var(--ink)" />
            <path d="M-4,2 Q0,6 4,2" fill="none" stroke="var(--ink)" stroke-width="1.5" stroke-linecap="round" />
          </g>`;
      case "kl-lcb":
        return `
          <g transform="translate(${cx},${cy})" aria-hidden="true">
            <path d="M-13,8 A13,13 0 0 1 13,8" fill="none" stroke="${stroke}" stroke-width="2.4" />
            <line x1="-15" y1="8" x2="15" y2="8" stroke="${stroke}" stroke-width="2" stroke-linecap="round" />
            <path d="M-4,-3 L-1,0 L5,-7" fill="none" stroke="var(--pass)" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" />
          </g>`;
      case "evals":
        return `
          <g transform="translate(${cx},${cy})" aria-hidden="true">
            <path d="M-12,7 A12,12 0 0 1 12,7" fill="var(--surface-elevated)" stroke="${stroke}" stroke-width="1.7" />
            <line x1="0" y1="7" x2="8" y2="-4" stroke="var(--accent)" stroke-width="2.2" stroke-linecap="round" />
            <circle cx="0" cy="7" r="2.2" fill="var(--ink)" />
          </g>`;
      case "fleets":
        return `
          <g transform="translate(${cx},${cy})" aria-hidden="true">
            <line x1="-8" y1="-5" x2="8" y2="-5" stroke="var(--ink-muted)" stroke-width="1.4" />
            <line x1="-8" y1="-5" x2="0" y2="7" stroke="var(--ink-muted)" stroke-width="1.4" />
            <line x1="8" y1="-5" x2="0" y2="7" stroke="var(--ink-muted)" stroke-width="1.4" />
            <circle cx="-8" cy="-5" r="3.5" fill="var(--accent-soft)" stroke="${stroke}" stroke-width="1.5" />
            <circle cx="8" cy="-5" r="3.5" fill="var(--surface-elevated)" stroke="${stroke}" stroke-width="1.5" />
            <circle cx="0" cy="7" r="3.5" fill="var(--surface-elevated)" stroke="${stroke}" stroke-width="1.5" />
          </g>`;
      case "auto-rd":
        return `
          <g transform="translate(${cx},${cy})" aria-hidden="true">
            <circle cx="0" cy="0" r="10.5" fill="var(--surface-elevated)" stroke="${stroke}" stroke-width="1.7" stroke-dasharray="4 2.5" />
            <path d="M-4,0.5 L-1,3.5 L5,-3" fill="none" stroke="var(--pass)" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round" />
          </g>`;
      default:
        return `
          <g transform="translate(${cx},${cy})" aria-hidden="true">
            <path d="M0,-12 L11,-7 V2 C11,8 0,12 0,12 C0,12 -11,8 -11,2 V-7 Z" fill="var(--pass-soft)" stroke="${stroke}" stroke-width="1.7" />
            <path d="M-4,0 L-1,3 L5,-4" fill="none" stroke="var(--pass)" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round" />
          </g>`;
    }
  }

  function renderOwlMascotSvg(pose, cx, cy, resetLabel) {
    let propMarkup = "";
    let hatMarkup = "";
    let browMarkup = `
      <path d="M-12,-24 Q-8,-27 -4,-24" fill="none" stroke="var(--ink)" stroke-width="1.4" stroke-linecap="round" />
      <path d="M4,-24 Q8,-27 12,-24" fill="none" stroke="var(--ink)" stroke-width="1.4" stroke-linecap="round" />`;

    if (pose === "pointer") {
      propMarkup = `
        <path d="M21,0 C28,-6 32,-14 34,-20" fill="none" stroke="var(--ink)" stroke-width="1.8" stroke-linecap="round" />
        <line x1="20" y1="6" x2="40" y2="-32" stroke="var(--ink)" stroke-width="2.2" stroke-linecap="round" />
        <circle cx="40" cy="-32" r="3" fill="var(--accent)" stroke="var(--ink)" stroke-width="1.2" />`;
    } else if (pose === "magnifier") {
      browMarkup = `
        <path d="M-13,-26 L-4,-23" fill="none" stroke="var(--ink)" stroke-width="1.6" stroke-linecap="round" />
        <path d="M13,-26 L4,-23" fill="none" stroke="var(--ink)" stroke-width="1.6" stroke-linecap="round" />
        <text x="-27" y="-26" fill="var(--accent)" font-family="var(--font-mono)" font-size="13" font-weight="700">!</text>`;
      propMarkup = `
        <line x1="20" y1="6" x2="31" y2="-11" stroke="var(--ink)" stroke-width="2.6" stroke-linecap="round" />
        <circle cx="35" cy="-19" r="9.5" fill="var(--surface-elevated)" stroke="var(--ink)" stroke-width="2" />
        <path d="M31,-23 A5,5 0 0 1 39,-22" fill="none" stroke="var(--accent)" stroke-width="1.5" stroke-linecap="round" />`;
    } else if (pose === "shield") {
      hatMarkup = `
        <path d="M-16,-25 C-15,-37 15,-37 16,-25 Z" fill="var(--pass)" stroke="var(--ink)" stroke-width="1.7" />
        <path d="M-20,-25 H20" fill="none" stroke="var(--ink)" stroke-width="2.2" stroke-linecap="round" />`;
      propMarkup = `
        <path d="M27,-12 L38,-8 V2 C38,9 27,14 27,14 C27,14 16,9 16,2 V-8 Z" fill="var(--pass-soft)" stroke="var(--pass)" stroke-width="1.9" stroke-linejoin="round" />
        <path d="M23,1 L26,4 L32,-3" fill="none" stroke="var(--pass)" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round" />`;
    } else if (pose === "stamp") {
      propMarkup = `
        <rect x="-34" y="-8" width="14" height="19" rx="2.5" fill="var(--surface-elevated)" stroke="var(--ink)" stroke-width="1.6" />
        <line x1="-30" y1="-2" x2="-24" y2="-2" stroke="var(--ink-muted)" stroke-width="1.3" />
        <line x1="-30" y1="3" x2="-23" y2="3" stroke="var(--ink-muted)" stroke-width="1.3" />
        <circle cx="32" cy="-14" r="9.5" fill="var(--pass-soft)" stroke="var(--pass)" stroke-width="1.8" />
        <path d="M27.5,-14 L31,-10.5 L36.5,-17.5" fill="none" stroke="var(--pass)" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" />
        <line x1="20" y1="4" x2="27" y2="-6" stroke="var(--ink)" stroke-width="2" stroke-linecap="round" />`;
    }

    return `
      <g class="comic-mascot" transform="translate(${cx},${cy})" role="button" tabindex="0" data-reset-mascot="true" aria-label="${escapeXml(resetLabel)}">
        <rect x="-38" y="-42" width="78" height="82" fill="transparent" />
        <g class="comic-mascot-body">
          <line x1="-22" y1="35" x2="22" y2="35" stroke="var(--rule-strong)" stroke-width="1.6" stroke-linecap="round" />
          <!-- Feet -->
          <path d="M-8,30 L-10,35 M-8,30 L-5,35 M8,30 L6,35 M8,30 L11,35" stroke="var(--accent)" stroke-width="2" stroke-linecap="round" />
          <!-- Body & Wings -->
          <ellipse cx="0" cy="11" rx="21" ry="21" fill="var(--map-card)" stroke="var(--ink)" stroke-width="1.9" />
          <ellipse cx="0" cy="14" rx="12" ry="13" fill="var(--surface-elevated)" stroke="var(--rule-strong)" stroke-width="1.1" />
          <path d="M-5,11 Q0,14 5,11 M-6,17 Q0,20 6,17" fill="none" stroke="var(--ink-muted)" stroke-width="1.1" stroke-linecap="round" />
          <path d="M-19,2 C-25,8 -24,20 -17,22" fill="var(--map-card)" stroke="var(--ink)" stroke-width="1.8" stroke-linecap="round" />
          <path d="M19,2 C24,7 24,18 18,22" fill="var(--map-card)" stroke="var(--ink)" stroke-width="1.8" stroke-linecap="round" />
          <!-- Ear tufts & Head -->
          <path d="M-16,-24 L-20,-34 L-8,-28 Z" fill="var(--map-card)" stroke="var(--ink)" stroke-width="1.7" stroke-linejoin="round" />
          <path d="M16,-24 L20,-34 L8,-28 Z" fill="var(--map-card)" stroke="var(--ink)" stroke-width="1.7" stroke-linejoin="round" />
          <circle cx="0" cy="-14" r="18" fill="var(--map-card)" stroke="var(--ink)" stroke-width="1.9" />
          ${hatMarkup}
          ${browMarkup}
          <!-- Round Spectacles -->
          <circle cx="-7.5" cy="-14" r="6.8" fill="var(--surface-elevated)" stroke="var(--ink)" stroke-width="2" />
          <circle cx="7.5" cy="-14" r="6.8" fill="var(--surface-elevated)" stroke="var(--ink)" stroke-width="2" />
          <line x1="-0.7" y1="-14" x2="0.7" y2="-14" stroke="var(--ink)" stroke-width="2.1" />
          <circle cx="-7" cy="-14" r="2.7" fill="var(--ink)" />
          <circle cx="8" cy="-14" r="2.7" fill="var(--ink)" />
          <circle cx="-8.1" cy="-15.2" r="1" fill="var(--surface-elevated)" />
          <circle cx="6.9" cy="-15.2" r="1" fill="var(--surface-elevated)" />
          <!-- Beak -->
          <polygon points="-3.4,-9.5 3.4,-9.5 0,-3.5" fill="var(--accent)" stroke="var(--ink)" stroke-width="1.3" stroke-linejoin="round" />
          <!-- Signature Terracotta Knit Scarf -->
          <path d="M-16,-2 Q0,5 16,-2 L14,4 Q0,11 -14,4 Z" fill="var(--accent)" stroke="var(--ink)" stroke-width="1.4" stroke-linejoin="round" />
          <path d="M-13,4 L-19,17 L-11,19 L-6,6 Z" fill="var(--accent)" stroke="var(--ink)" stroke-width="1.4" stroke-linejoin="round" />
          <path d="M-7,5 L-9,15 L-2,15 L-1,5 Z" fill="var(--accent-hover)" stroke="var(--ink)" stroke-width="1.3" stroke-linejoin="round" />
          ${propMarkup}
        </g>
      </g>`;
  }

  function renderSpeechBubbleSvg(speakerTag, speechText) {
    const isCjk = /[\u4e00-\u9fff]/.test(speechText);
    const lines = wrapSpeechLines(speechText, isCjk ? 58 : 56);
    const line1Y = lines.length > 1 ? 375 : 382;
    const textMarkup =
      lines.length > 1
        ? `<text x="132" y="${line1Y}" fill="var(--ink)" font-family="var(--font-sans)" font-size="12" font-weight="600">${escapeXml(lines[0])}<tspan x="132" dy="18">${escapeXml(lines[1])}</tspan></text>`
        : `<text x="132" y="${line1Y}" fill="var(--ink)" font-family="var(--font-sans)" font-size="12.2" font-weight="600">${escapeXml(lines[0])}</text>`;

    return `
      <g class="smap-bubble" aria-hidden="true">
        <path d="M126,336 H614 A10,10 0 0 1 624,346 V396 A10,10 0 0 1 614,406 H126 A10,10 0 0 1 116,396 V377 L102,369 L116,363 V346 A10,10 0 0 1 126,336 Z" fill="var(--map-shadow)" transform="translate(2,2)" />
        <path d="M126,336 H614 A10,10 0 0 1 624,346 V396 A10,10 0 0 1 614,406 H126 A10,10 0 0 1 116,396 V377 L102,369 L116,363 V346 A10,10 0 0 1 126,336 Z" fill="var(--surface-elevated)" stroke="var(--ink)" stroke-width="1.7" stroke-linejoin="round" />
        <text x="132" y="354" fill="var(--accent)" font-family="var(--font-mono)" font-size="9.5" font-weight="600" letter-spacing="0.5">${escapeXml(speakerTag)}</text>
        ${textMarkup}
      </g>`;
  }

  function renderLandscapeDiagram(loc, selNodeId) {
    const rects = [
      { x: 28, y: 54, w: 250, h: 100 },
      { x: 362, y: 54, w: 250, h: 100 },
      { x: 28, y: 204, w: 250, h: 100 },
      { x: 362, y: 204, w: 250, h: 100 },
    ];

    const topo = `
      <g opacity="0.22" fill="none" stroke="var(--rule-strong)" stroke-width="1.1">
        <path d="M22,182 Q170,152 320,180 T618,176" stroke-dasharray="4 4" />
        <path d="M22,265 Q180,295 360,260 T618,274" stroke-dasharray="3 5" />
      </g>`;

    const connectors = `
      <g fill="none" stroke="var(--ink)" stroke-width="2" stroke-linecap="round">
        <!-- 1 -> 2 -->
        <path d="M282,104 C308,92 332,92 354,104" />
        <polygon points="357,105 348,98 350,108" fill="var(--ink)" stroke="none" />
        <!-- 2 -> 3 Z-trail -->
        <path d="M487,156 C487,184 153,172 153,198" stroke-dasharray="5 4" stroke="var(--accent)" stroke-width="2.1" />
        <polygon points="153,202 148,192 158,192" fill="var(--accent)" stroke="none" />
        <!-- 3 -> 4 -->
        <path d="M282,254 C308,242 332,242 354,254" stroke="var(--pass)" />
        <polygon points="357,255 348,248 350,258" fill="var(--pass)" stroke="none" />
      </g>`;

    const nodesMarkup = loc.nodes
      .map((n, i) => {
        const b = rects[i];
        const isSel = selNodeId === n.id;
        const stroke = strokeForTone(n.tone, isSel);
        const fill = fillForTone(n.tone);
        const badgeColor = n.tone === "danger" ? "var(--accent)" : n.tone === "pass" ? "var(--pass)" : "var(--ink-muted)";
        return `
          <g class="smap-node${isSel ? " is-selected" : ""}" data-node="${escapeXml(n.id)}" role="button" tabindex="0" aria-pressed="${isSel}" aria-label="${escapeXml(n.title)} — ${escapeXml(n.sub)}">
            <rect x="${b.x + 3}" y="${b.y + 3}" width="${b.w}" height="${b.h}" rx="8" fill="var(--map-shadow)" />
            <rect class="smap-box" x="${b.x}" y="${b.y}" width="${b.w}" height="${b.h}" rx="8" fill="${fill}" stroke="${stroke}" stroke-width="${isSel ? 2.4 : 1.7}" />
            <text x="${b.x + 14}" y="${b.y + 22}" fill="${badgeColor}" font-family="var(--font-mono)" font-size="9.5" font-weight="600">${escapeXml(n.badge)}</text>
            ${renderMiniIcon(n.id, b.x + 34, b.y + 62, n.tone)}
            <text x="${b.x + 62}" y="${b.y + 56}" fill="var(--ink)" font-family="var(--font-sans)" font-size="13.5" font-weight="700">${escapeXml(n.title)}</text>
            <text x="${b.x + 62}" y="${b.y + 76}" fill="var(--ink-muted)" font-family="var(--font-sans)" font-size="11.2">${escapeXml(n.sub)}</text>
          </g>`;
      })
      .join("");

    return topo + connectors + nodesMarkup;
  }

  function renderFailureDiagram(loc, selNodeId) {
    const originBox = { x: 20, y: 122, w: 146, h: 108 };
    const cardBoxes = [
      { x: 274, y: 52, w: 346, h: 55 },
      { x: 274, y: 117, w: 346, h: 55 },
      { x: 274, y: 182, w: 346, h: 55 },
      { x: 274, y: 249, w: 346, h: 60 },
    ];

    const branches = `
      <g fill="none" stroke-linecap="round">
        <!-- Red hazard fork paths -->
        <path d="M166,146 C220,146 218,79 268,79" stroke="var(--accent)" stroke-width="2" />
        <polygon points="272,79 264,74.5 264,83.5" fill="var(--accent)" />

        <path d="M166,170 C216,170 220,144 268,144" stroke="var(--accent)" stroke-width="2" />
        <polygon points="272,144 264,139.5 264,148.5" fill="var(--accent)" />

        <path d="M166,184 C216,184 220,209 268,209" stroke="var(--accent)" stroke-width="2" stroke-dasharray="4 3" />
        <polygon points="272,209 264,204.5 264,213.5" fill="var(--accent)" />

        <!-- Emerald safe bridge path -->
        <path d="M126,230 C138,284 210,280 268,280" stroke="var(--pass)" stroke-width="2.4" />
        <polygon points="272,280 264,275.5 264,284.5" fill="var(--pass)" />

        <!-- Pressure trunk badge placed in open cream space above curves -->
        <rect x="172" y="60" width="88" height="22" rx="4" fill="var(--accent-soft)" stroke="var(--accent)" stroke-width="1.2" />
        <text x="216" y="74.5" text-anchor="middle" fill="var(--accent)" font-family="var(--font-mono)" font-size="9.5" font-weight="600">${escapeXml(loc.trunkLabel)}</text>
      </g>`;

    const originCard = `
      <g aria-hidden="true">
        <rect x="${originBox.x + 3}" y="${originBox.y + 3}" width="${originBox.w}" height="${originBox.h}" rx="8" fill="var(--map-shadow)" />
        <rect x="${originBox.x}" y="${originBox.y}" width="${originBox.w}" height="${originBox.h}" rx="8" fill="var(--map-card)" stroke="var(--ink)" stroke-width="1.8" />
        ${renderMiniIcon("evals", originBox.x + 73, originBox.y + 34, "ink")}
        <text x="${originBox.x + 73}" y="${originBox.y + 72}" text-anchor="middle" fill="var(--ink)" font-family="var(--font-sans)" font-size="12.5" font-weight="700">${escapeXml(loc.originTitle)}</text>
        <text x="${originBox.x + 73}" y="${originBox.y + 90}" text-anchor="middle" fill="var(--ink-muted)" font-family="var(--font-sans)" font-size="10.5">${escapeXml(loc.originSub)}</text>
      </g>`;

    const nodesMarkup = loc.nodes
      .map((n, i) => {
        const b = cardBoxes[i];
        const isSel = selNodeId === n.id;
        const stroke = strokeForTone(n.tone, isSel);
        const fill = fillForTone(n.tone);
        return `
          <g class="smap-node${isSel ? " is-selected" : ""}" data-node="${escapeXml(n.id)}" role="button" tabindex="0" aria-pressed="${isSel}" aria-label="${escapeXml(n.title)} — ${escapeXml(n.sub)}">
            <rect x="${b.x + 3}" y="${b.y + 3}" width="${b.w}" height="${b.h}" rx="7" fill="var(--map-shadow)" />
            <rect class="smap-box" x="${b.x}" y="${b.y}" width="${b.w}" height="${b.h}" rx="7" fill="${fill}" stroke="${stroke}" stroke-width="${isSel ? 2.4 : 1.7}" />
            ${renderMiniIcon(n.id, b.x + 28, b.y + b.h / 2, n.tone)}
            <text x="${b.x + 52}" y="${b.y + 23}" fill="var(--ink)" font-family="var(--font-sans)" font-size="12.2" font-weight="700">${escapeXml(n.title)}</text>
            <text x="${b.x + 52}" y="${b.y + 41}" fill="var(--ink-muted)" font-family="var(--font-sans)" font-size="10.5">${escapeXml(n.sub)}</text>
          </g>`;
      })
      .join("");

    return branches + originCard + nodesMarkup;
  }

  function renderDefenseDiagram(loc, selNodeId) {
    const cx = 320;
    const cy = 182;

    const rings = `
      <g>
        <ellipse cx="${cx}" cy="${cy}" rx="108" ry="96" fill="var(--pass-soft)" opacity="0.45" stroke="var(--pass)" stroke-width="1.6" stroke-dasharray="5 3" />
        <ellipse cx="${cx}" cy="${cy}" rx="86" ry="76" fill="var(--map-paper)" opacity="0.7" stroke="var(--pass)" stroke-width="1.6" />
        <ellipse cx="${cx}" cy="${cy}" rx="64" ry="56" fill="var(--surface-elevated)" opacity="0.85" stroke="var(--ink)" stroke-width="1.5" />
        <ellipse cx="${cx}" cy="${cy}" rx="42" ry="36" fill="var(--map-card)" stroke="var(--ink)" stroke-width="1.5" stroke-dasharray="3 2" />
        <!-- Central Frontier Model Core -->
        <polygon points="${cx},${cy - 24} ${cx + 24},${cy - 10} ${cx + 24},${cy + 10} ${cx},${cy + 24} ${cx - 24},${cy + 10} ${cx - 24},${cy - 10}" fill="var(--ink)" />
        <text x="${cx}" y="${cy - 2}" text-anchor="middle" fill="var(--surface-elevated)" font-family="var(--font-mono)" font-size="8.2" font-weight="600">${escapeXml(loc.coreTitle)}</text>
        <text x="${cx}" y="${cy + 10}" text-anchor="middle" fill="var(--surface-elevated)" font-family="var(--font-mono)" font-size="8.2" font-weight="600">${escapeXml(loc.coreSub)}</text>
      </g>`;

    const leaders = `
      <g fill="none" stroke-width="1.6">
        <!-- Ring 1 -> Top Left -->
        <polyline points="282,162 232,108 194,108" stroke="var(--ink)" />
        <circle cx="282" cy="162" r="3.5" fill="var(--ink)" />
        <!-- Ring 2 -> Bottom Left -->
        <polyline points="262,212 224,246 194,246" stroke="var(--ink)" />
        <circle cx="262" cy="212" r="3.5" fill="var(--ink)" />
        <!-- Ring 3 -> Top Right -->
        <polyline points="394,142 420,108 446,108" stroke="var(--pass)" />
        <circle cx="394" cy="142" r="3.5" fill="var(--pass)" />
        <!-- Ring 4 -> Bottom Right -->
        <polyline points="416,220 432,246 446,246" stroke="var(--pass)" />
        <circle cx="416" cy="220" r="3.5" fill="var(--pass)" />
      </g>`;

    const plaques = [
      { x: 16, y: 60, w: 178, h: 94 },
      { x: 16, y: 198, w: 178, h: 94 },
      { x: 446, y: 60, w: 178, h: 94 },
      { x: 446, y: 198, w: 178, h: 94 },
    ];

    const nodesMarkup = loc.nodes
      .map((n, i) => {
        const b = plaques[i];
        const isSel = selNodeId === n.id;
        const stroke = strokeForTone(n.tone, isSel);
        return `
          <g class="smap-node${isSel ? " is-selected" : ""}" data-node="${escapeXml(n.id)}" role="button" tabindex="0" aria-pressed="${isSel}" aria-label="${escapeXml(n.title)} — ${escapeXml(n.sub)}">
            <rect x="${b.x + 3}" y="${b.y + 3}" width="${b.w}" height="${b.h}" rx="7" fill="var(--map-shadow)" />
            <rect class="smap-box" x="${b.x}" y="${b.y}" width="${b.w}" height="${b.h}" rx="7" fill="var(--surface-elevated)" stroke="${stroke}" stroke-width="${isSel ? 2.4 : 1.7}" />
            <text x="${b.x + 12}" y="${b.y + 22}" fill="var(--pass)" font-family="var(--font-mono)" font-size="9" font-weight="600">${escapeXml(n.badge)}</text>
            <text x="${b.x + 12}" y="${b.y + 46}" fill="var(--ink)" font-family="var(--font-sans)" font-size="11.6" font-weight="700">${escapeXml(n.title)}</text>
            <text x="${b.x + 12}" y="${b.y + 66}" fill="var(--ink-muted)" font-family="var(--font-sans)" font-size="10.2">${escapeXml(n.sub)}</text>
          </g>`;
      })
      .join("");

    return rings + leaders + nodesMarkup;
  }

  function renderAssuranceDiagram(loc, selNodeId) {
    const streamBoxes = [
      { x: 18, y: 56, w: 196, h: 74 },
      { x: 18, y: 145, w: 196, h: 74 },
      { x: 18, y: 234, w: 196, h: 74 },
    ];
    const gateBox = { x: 266, y: 98, w: 204, h: 168 };

    const conduits = `
      <g fill="none" stroke="var(--ink)" stroke-width="1.9" stroke-linecap="round">
        <path d="M214,93 C242,93 242,148 260,148" />
        <path d="M214,182 H260" />
        <path d="M214,271 C242,271 242,216 260,216" />
        <polygon points="264,148 256,143.5 256,152.5" fill="var(--ink)" stroke="none" />
        <polygon points="264,182 256,177.5 256,186.5" fill="var(--ink)" stroke="none" />
        <polygon points="264,216 256,211.5 256,220.5" fill="var(--ink)" stroke="none" />

        <!-- Gate Output Switch Branches -->
        <path d="M470,152 H502" stroke="var(--pass)" stroke-width="2.2" />
        <polygon points="506,152 498,147.5 498,156.5" fill="var(--pass)" stroke="none" />
        <path d="M470,218 H502" stroke="var(--accent)" stroke-width="2" stroke-dasharray="4 3" />
        <polygon points="506,218 498,213.5 498,222.5" fill="var(--accent)" stroke="none" />
      </g>`;

    const streamNodesMarkup = loc.nodes
      .slice(0, 3)
      .map((n, i) => {
        const b = streamBoxes[i];
        const isSel = selNodeId === n.id;
        const stroke = strokeForTone(n.tone, isSel);
        return `
          <g class="smap-node${isSel ? " is-selected" : ""}" data-node="${escapeXml(n.id)}" role="button" tabindex="0" aria-pressed="${isSel}" aria-label="${escapeXml(n.title)} — ${escapeXml(n.sub)}">
            <rect x="${b.x + 3}" y="${b.y + 3}" width="${b.w}" height="${b.h}" rx="7" fill="var(--map-shadow)" />
            <rect class="smap-box" x="${b.x}" y="${b.y}" width="${b.w}" height="${b.h}" rx="7" fill="var(--map-card)" stroke="${stroke}" stroke-width="${isSel ? 2.4 : 1.7}" />
            <text x="${b.x + 12}" y="${b.y + 20}" fill="var(--ink-muted)" font-family="var(--font-mono)" font-size="9" font-weight="600">${escapeXml(n.badge)}</text>
            ${renderMiniIcon(n.id, b.x + 28, b.y + 48, n.tone)}
            <text x="${b.x + 50}" y="${b.y + 44}" fill="var(--ink)" font-family="var(--font-sans)" font-size="11.6" font-weight="700">${escapeXml(n.title)}</text>
            <text x="${b.x + 50}" y="${b.y + 61}" fill="var(--ink-muted)" font-family="var(--font-sans)" font-size="10.1">${escapeXml(n.sub)}</text>
          </g>`;
      })
      .join("");

    const gateNode = loc.nodes[3];
    const gateSel = selNodeId === gateNode.id;
    const gateMarkup = `
      <g class="smap-node${gateSel ? " is-selected" : ""}" data-node="${escapeXml(gateNode.id)}" role="button" tabindex="0" aria-pressed="${gateSel}" aria-label="${escapeXml(gateNode.title)} — ${escapeXml(gateNode.sub)}">
        <rect x="${gateBox.x + 3}" y="${gateBox.y + 3}" width="${gateBox.w}" height="${gateBox.h}" rx="9" fill="var(--map-shadow)" />
        <rect class="smap-box" x="${gateBox.x}" y="${gateBox.y}" width="${gateBox.w}" height="${gateBox.h}" rx="9" fill="var(--pass-soft)" stroke="${gateSel ? "var(--accent)" : "var(--pass)"}" stroke-width="${gateSel ? 2.6 : 2}" />
        <text x="${gateBox.x + 102}" y="${gateBox.y + 24}" text-anchor="middle" fill="var(--pass)" font-family="var(--font-mono)" font-size="9.5" font-weight="600">${escapeXml(gateNode.badge)}</text>
        ${renderMiniIcon("safety-case", gateBox.x + 102, gateBox.y + 56, "pass")}
        <text x="${gateBox.x + 102}" y="${gateBox.y + 92}" text-anchor="middle" fill="var(--ink)" font-family="var(--font-sans)" font-size="13" font-weight="700">${escapeXml(gateNode.title)}</text>
        <text x="${gateBox.x + 102}" y="${gateBox.y + 112}" text-anchor="middle" fill="var(--ink-muted)" font-family="var(--font-sans)" font-size="10.5">${escapeXml(gateNode.sub)}</text>
        <rect x="${gateBox.x + 24}" y="${gateBox.y + 128}" width="156" height="24" rx="4" fill="var(--surface-elevated)" stroke="var(--pass)" stroke-width="1.2" />
        <text x="${gateBox.x + 102}" y="${gateBox.y + 144}" text-anchor="middle" fill="var(--pass)" font-family="var(--font-mono)" font-size="9.5" font-weight="600">RSP / THRESHOLD AUDIT</text>
      </g>`;

    const outcomesMarkup = `
      <g aria-hidden="true">
        <rect x="511" y="116" width="112" height="62" rx="7" fill="var(--map-shadow)" />
        <rect x="508" y="113" width="112" height="62" rx="7" fill="var(--pass-soft)" stroke="var(--pass)" stroke-width="1.9" />
        <text x="564" y="139" text-anchor="middle" fill="var(--pass)" font-family="var(--font-sans)" font-size="13" font-weight="700">${escapeXml(loc.deployTitle)}</text>
        <text x="564" y="158" text-anchor="middle" fill="var(--ink-muted)" font-family="var(--font-sans)" font-size="10.2">${escapeXml(loc.deploySub)}</text>

        <rect x="511" y="191" width="112" height="62" rx="7" fill="var(--map-shadow)" />
        <rect x="508" y="188" width="112" height="62" rx="7" fill="var(--accent-soft)" stroke="var(--accent)" stroke-width="1.9" />
        <text x="564" y="214" text-anchor="middle" fill="var(--accent)" font-family="var(--font-sans)" font-size="13" font-weight="700">${escapeXml(loc.haltTitle)}</text>
        <text x="564" y="233" text-anchor="middle" fill="var(--ink-muted)" font-family="var(--font-sans)" font-size="10.2">${escapeXml(loc.haltSub)}</text>
      </g>`;

    return conduits + streamNodesMarkup + gateMarkup + outcomesMarkup;
  }

  function renderMapSvg(svgEl, mapId, selNodeId) {
    if (!svgEl) return;
    const { entry, loc } = getLocalizedMap(mapId);
    const activeNode = getActiveNode(loc);
    const speech = activeNode ? activeNode.speech : loc.defaultSpeech;
    const speakerTag = activeNode
      ? `${loc.speaker} · ${activeNode.badge}`
      : `${loc.speaker} · ${entry.phasesBadge}`;
    const resetLabel = LANG === "zh" ? "点击小鸮回到本图总览" : "Click Pip to reset map overview";

    let bodyMarkup = "";
    if (mapId === "landscape") bodyMarkup = renderLandscapeDiagram(loc, selNodeId);
    else if (mapId === "failure") bodyMarkup = renderFailureDiagram(loc, selNodeId);
    else if (mapId === "defense") bodyMarkup = renderDefenseDiagram(loc, selNodeId);
    else bodyMarkup = renderAssuranceDiagram(loc, selNodeId);

    const frameMarkup = `
      <rect x="0" y="0" width="640" height="420" fill="var(--map-paper)" />
      <!-- Corner registration crosshairs -->
      <g stroke="var(--rule-strong)" stroke-width="1" opacity="0.6">
        <path d="M10,14 H18 M14,10 V18" />
        <path d="M622,14 H630 M626,10 V18" />
        <path d="M10,406 H18 M14,402 V410" />
        <path d="M622,406 H630 M626,402 V410" />
      </g>
      <!-- Top Editorial Plate Header -->
      <line x1="28" y1="24" x2="148" y2="24" stroke="var(--rule-strong)" stroke-width="1" />
      <line x1="492" y1="24" x2="612" y2="24" stroke="var(--rule-strong)" stroke-width="1" />
      <text x="320" y="28" text-anchor="middle" fill="var(--ink)" font-family="var(--font-mono)" font-size="11" font-weight="600" letter-spacing="1.4">${escapeXml(loc.bannerTitle)}</text>
      ${bodyMarkup}
      ${renderOwlMascotSvg(entry.pose, 60, 368, resetLabel)}
      ${renderSpeechBubbleSvg(speakerTag, speech)}
    `;

    svgEl.setAttribute("viewBox", "0 0 640 420");
    svgEl.setAttribute("aria-label", loc.ariaLabel);
    svgEl.innerHTML = frameMarkup;

    svgEl.querySelectorAll(".smap-node").forEach((nodeEl) => {
      const nid = nodeEl.getAttribute("data-node");
      const activate = () => {
        activeNodeId = activeNodeId === nid ? null : nid;
        syncAll();
      };
      nodeEl.addEventListener("click", activate);
      nodeEl.addEventListener("keydown", (ev) => {
        if (ev.key === "Enter" || ev.key === " ") {
          ev.preventDefault();
          activate();
        }
      });
    });

    const mascotEl = svgEl.querySelector("[data-reset-mascot]");
    if (mascotEl) {
      const reset = () => {
        if (activeNodeId) {
          activeNodeId = null;
          syncAll();
        }
      };
      mascotEl.addEventListener("click", reset);
      mascotEl.addEventListener("keydown", (ev) => {
        if (ev.key === "Enter" || ev.key === " ") {
          ev.preventDefault();
          reset();
        }
      });
    }
  }

  function syncUiAndChips() {
    const { entry, loc } = getLocalizedMap(activeMapId);
    const activeNode = getActiveNode(loc);

    document.querySelectorAll("[data-map]").forEach((btn) => {
      const id = btn.getAttribute("data-map");
      const isMatch = id === activeMapId;
      btn.classList.toggle("is-active", isMatch);
      btn.setAttribute("aria-selected", String(isMatch));
      const btnLoc = getLocalizedMap(id).loc;
      btn.textContent = btnLoc.tab;
    });

    const speakerEl = document.getElementById("comic-speaker");
    const phaseBadgeEl = document.getElementById("comic-phase-badge");
    const bubbleTextEl = document.getElementById("comic-bubble-text");
    const keysEl = document.getElementById("comic-map-keys");
    const noteEl = document.getElementById("figure-map-note");
    const ctaEl = document.getElementById("figure-map-cta");

    if (speakerEl) {
      speakerEl.textContent = activeNode ? `${loc.speaker} · ${activeNode.title}` : loc.speaker;
    }
    if (phaseBadgeEl) {
      phaseBadgeEl.textContent = activeNode ? activeNode.badge : entry.phasesBadge;
    }
    if (bubbleTextEl) {
      bubbleTextEl.textContent = activeNode ? activeNode.detail : loc.defaultDetail;
    }
    if (noteEl) {
      noteEl.textContent = loc.note;
    }
    if (ctaEl) {
      ctaEl.href = readerHref(activeNode ? activeNode.doc : entry.ctaDoc);
      ctaEl.textContent = activeNode ? activeNode.ctaLabel : loc.ctaLabel;
    }

    if (keysEl) {
      keysEl.innerHTML = loc.nodes
        .map((n) => {
          const isSel = activeNodeId === n.id;
          return `<button type="button" class="comic-key-chip${isSel ? " is-active" : ""}" data-key-node="${escapeXml(n.id)}" aria-pressed="${isSel}">${escapeXml(n.title)}</button>`;
        })
        .join("");

      keysEl.querySelectorAll("[data-key-node]").forEach((chip) => {
        chip.addEventListener("click", () => {
          const nid = chip.getAttribute("data-key-node");
          activeNodeId = activeNodeId === nid ? null : nid;
          syncAll();
        });
      });
    }
  }

  function syncLightbox() {
    const lb = document.getElementById("map-lightbox");
    if (!lb || lb.hasAttribute("hidden")) return;

    const { entry, loc } = getLocalizedMap(activeMapId);
    const activeNode = getActiveNode(loc);
    const lbTitle = document.getElementById("lightbox-title");
    const lbCaption = document.getElementById("lightbox-caption");
    const lbCta = document.getElementById("lightbox-cta");
    const lbSvgHost = document.getElementById("lightbox-svg-host");

    if (lbTitle) lbTitle.textContent = loc.bannerTitle;
    if (lbCaption) lbCaption.textContent = activeNode ? `${activeNode.title}: ${activeNode.detail}` : loc.defaultDetail;
    if (lbCta) {
      lbCta.href = readerHref(activeNode ? activeNode.doc : entry.ctaDoc);
      lbCta.textContent = activeNode ? activeNode.ctaLabel : loc.ctaLabel;
    }
    if (lbSvgHost) {
      let svgEl = lbSvgHost.querySelector("svg");
      if (!svgEl) {
        svgEl = document.createElementNS("http://www.w3.org/2000/svg", "svg");
        svgEl.setAttribute("class", "safety-map-svg map-lightbox-svg");
        svgEl.setAttribute("role", "img");
        lbSvgHost.innerHTML = "";
        lbSvgHost.appendChild(svgEl);
      }
      renderMapSvg(svgEl, activeMapId, activeNodeId);
    }
  }

  function syncAll() {
    const heroSvg = document.getElementById("safety-map-svg");
    renderMapSvg(heroSvg, activeMapId, activeNodeId);
    syncUiAndChips();
    syncLightbox();
  }

  function setActiveMap(mapId) {
    if (!MAPS[mapId]) return;
    activeMapId = mapId;
    activeNodeId = null;
    syncAll();
  }

  function stepMap(delta) {
    const idx = MAP_IDS.indexOf(activeMapId);
    const nextIdx = (idx + delta + MAP_IDS.length) % MAP_IDS.length;
    setActiveMap(MAP_IDS[nextIdx]);
  }

  function openLightbox(triggerBtn) {
    const lb = document.getElementById("map-lightbox");
    if (!lb) return;
    lastTriggerEl = triggerBtn || document.activeElement;
    lb.removeAttribute("hidden");
    document.body.classList.add("has-lightbox");
    syncLightbox();
    const closeBtn = document.getElementById("lightbox-close");
    if (closeBtn) closeBtn.focus();
  }

  function closeLightbox() {
    const lb = document.getElementById("map-lightbox");
    if (!lb || lb.hasAttribute("hidden")) return;
    lb.setAttribute("hidden", "");
    document.body.classList.remove("has-lightbox");
    if (lastTriggerEl && typeof lastTriggerEl.focus === "function") {
      lastTriggerEl.focus();
    }
  }

  function initSafetyMaps() {
    const root = document.getElementById("safety-maps-figure");
    if (!root) return;

    const tabs = Array.from(root.querySelectorAll("[data-map]"));
    tabs.forEach((tab, idx) => {
      tab.addEventListener("click", () => setActiveMap(tab.getAttribute("data-map")));
      tab.addEventListener("keydown", (ev) => {
        if (ev.key === "ArrowRight") {
          ev.preventDefault();
          const next = tabs[(idx + 1) % tabs.length];
          next.focus();
          setActiveMap(next.getAttribute("data-map"));
        } else if (ev.key === "ArrowLeft") {
          ev.preventDefault();
          const prev = tabs[(idx - 1 + tabs.length) % tabs.length];
          prev.focus();
          setActiveMap(prev.getAttribute("data-map"));
        }
      });
    });

    const expandBtn = document.getElementById("safety-map-expand");
    if (expandBtn) {
      expandBtn.addEventListener("click", () => openLightbox(expandBtn));
    }

    const lb = document.getElementById("map-lightbox");
    if (lb) {
      const closeBtn = document.getElementById("lightbox-close");
      const prevBtn = document.getElementById("lightbox-prev");
      const nextBtn = document.getElementById("lightbox-next");
      if (closeBtn) closeBtn.addEventListener("click", closeLightbox);
      if (prevBtn) prevBtn.addEventListener("click", () => stepMap(-1));
      if (nextBtn) nextBtn.addEventListener("click", () => stepMap(1));
      lb.addEventListener("click", (ev) => {
        if (ev.target === lb) closeLightbox();
      });
      document.addEventListener("keydown", (ev) => {
        if (lb.hasAttribute("hidden")) return;
        if (ev.key === "Escape") {
          ev.preventDefault();
          closeLightbox();
        } else if (ev.key === "ArrowRight") {
          ev.preventDefault();
          stepMap(1);
        } else if (ev.key === "ArrowLeft") {
          ev.preventDefault();
          stepMap(-1);
        }
      });
    }

    syncAll();
  }

  window.SafetyMaps = {
    MAPS,
    setActiveMap,
    openLightbox,
    closeLightbox,
  };

  document.addEventListener("DOMContentLoaded", initSafetyMaps);
})();
