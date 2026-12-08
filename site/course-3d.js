/* ==========================================================================
   Fig. 2 — Zero-Dependency Interactive 3D Course Architecture Canvas
   Swiss Editorial Monograph Aesthetic | Pure Vanilla JS + HiDPI 2D Projection
   ========================================================================== */

(function () {
  "use strict";

  const SITE_BASE = (document.documentElement.getAttribute("data-site-base") || ".").replace(/\/$/, "");
  const LANG = document.documentElement.getAttribute("data-lang") === "zh" ? "zh" : "en";
  const STORAGE_DONE_KEY = "aisafety100_done_days";

  const STRATA_PHASES = {
    1: 0,
    2: 0,
    3: 1,
    4: 1,
    5: 2,
    6: 2,
    7: 2,
    8: 3,
    9: 3,
    10: 3,
  };

  const EN_STRATA = [
    "Stratum I · Foundations & Failure Modes",
    "Stratum II · Internals & Oversight",
    "Stratum III · Security, Control & Evals",
    "Stratum IV · Ecosystems, Endgame & Governance",
  ];

  const EN_PHASE_SHORT = {
    1: "Foundations",
    2: "Failure Modes",
    3: "Mech Interp",
    4: "Oversight",
    5: "Agent Security",
    6: "AI Control",
    7: "Evals & Sandbag",
    8: "Multi-Agent",
    9: "Auto-Align & GS",
    10: "Safety Cases",
  };

  const TRACK_HIGHLIGHTS = {
    all: new Set([1, 2, 3, 4, 5, 6, 7, 8, 9, 10]),
    "ml-safety": new Set([1, 2, 3, 4, 6, 7]),
    "alignment-research": new Set([1, 2, 3, 4, 9]),
    "security-control": new Set([1, 2, 5, 6, 7, 8]),
    governance: new Set([1, 4, 6, 7, 8, 9, 10]),
  };

  const DEPENDENCIES = [
    [1, 2, "Goodhart failure modes → Reward hacking & model organisms"],
    [1, 4, "Optimization geometry → KL reward overoptimization"],
    [2, 3, "Sleeper agents & faking → White-box deception probes"],
    [2, 6, "Strategic scheming → AI Control adversarial games"],
    [3, 4, "Circuit tracing & probes → CoT faithfulness monitoring"],
    [4, 9, "Debate & IDA oversight → Automated alignment loops"],
    [5, 6, "CaMeL capability isolation → Securing internal R&D agents"],
    [6, 10, "Control Pareto bounds → Auditable safety cases"],
    [7, 10, "Elicitation & sandbagging → RSP deployment gates"],
    [8, 10, "Ecosystem & cyber-bio risk → Frontier governance"],
    [9, 10, "Formal proofs & FlexHEG → Endgame assurance trees"],
  ];

  const VIEW_PRESETS = {
    helix: { yaw: -0.62, pitch: 0.44, zoom: 1.0 },
    strata: { yaw: -0.25, pitch: 0.11, zoom: 1.04 },
    top: { yaw: 0.0, pitch: 1.38, zoom: 0.98 },
  };

  let courseData = null;
  let zhPack = null;
  let doneDays = new Set();

  let selectedPhase = 1;
  let selectedDay = null;
  let hoverItem = null;
  let activeView = "helix";
  let activeTrack = "all";

  let camYaw = VIEW_PRESETS.helix.yaw;
  let camPitch = VIEW_PRESETS.helix.pitch;
  let camZoom = VIEW_PRESETS.helix.zoom;
  let targetYaw = camYaw;
  let targetPitch = camPitch;
  let targetZoom = camZoom;
  let camAnimating = false;

  const prefersReducedMotion =
    typeof window.matchMedia === "function" &&
    window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  let autoOrbit = !prefersReducedMotion;
  let isDragging = false;
  let dragStart = { x: 0, y: 0 };
  let dragMoved = false;
  let rafId = null;
  let lastTs = 0;

  let dayPoints3D = [];
  let phaseHubs3D = [];
  let projectedHitItems = [];
  let themeColors = {};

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

  function readerHref(docPath) {
    const langSuffix = LANG === "zh" ? "&lang=zh" : "";
    return `${SITE_BASE}/reader.html?doc=${encodeURIComponent(docPath)}${langSuffix}`;
  }

  function d3dText(section, key, fallback, vars) {
    let val = LANG === "zh" ? zhPack?.diagram3d?.[section]?.[key] : null;
    if (!val) val = fallback;
    if (vars) {
      Object.entries(vars).forEach(([k, v]) => {
        val = val.replaceAll(`{${k}}`, String(v));
      });
    }
    return val;
  }

  function getStratumLabel(stratumIdx) {
    if (LANG === "zh" && zhPack?.diagram3d?.strata?.[stratumIdx]) {
      return zhPack.diagram3d.strata[stratumIdx];
    }
    return EN_STRATA[stratumIdx] || EN_STRATA[0];
  }

  function getPhaseShortLabel(num) {
    if (LANG === "zh" && zhPack?.diagram3d?.phaseShort?.[String(num)]) {
      return zhPack.diagram3d.phaseShort[String(num)];
    }
    return EN_PHASE_SHORT[num] || `Phase ${num}`;
  }

  function getPhaseInfo(num) {
    const raw = courseData.phases.find((p) => p.number === num);
    if (!raw) return null;
    if (LANG === "zh" && zhPack?.phases?.[String(num)]) {
      return { ...raw, ...zhPack.phases[String(num)] };
    }
    return raw;
  }

  function getDayInfo(dayNum) {
    const raw = courseData.days.find((d) => d.day === dayNum);
    if (!raw) return null;
    if (LANG === "zh" && zhPack?.days?.[String(dayNum)]) {
      return { ...raw, ...zhPack.days[String(dayNum)] };
    }
    return raw;
  }

  function readThemeTokens() {
    const cs = getComputedStyle(document.documentElement);
    const get = (prop, fallback) => cs.getPropertyValue(prop).trim() || fallback;
    const isDark = document.documentElement.getAttribute("data-theme") === "dark";
    themeColors = {
      isDark,
      bg: get("--surface-elevated", isDark ? "#262930" : "#fdfcf9"),
      surface: get("--surface", isDark ? "#1f2228" : "#f1ede5"),
      ink: get("--ink", isDark ? "#ede9e0" : "#1a1e24"),
      inkMuted: get("--ink-muted", isDark ? "#9aa2b0" : "#565e6c"),
      rule: get("--rule", isDark ? "#353942" : "#dbd4c8"),
      ruleStrong: get("--rule-strong", isDark ? "#4d525f" : "#bfb6a6"),
      accent: get("--accent", isDark ? "#e87043" : "#c23d1f"),
      pass: get("--pass", isDark ? "#40b68e" : "#256a54"),
      slate: get("--slate-curve", isDark ? "#919bad" : "#646d7c"),
    };
  }

  /* --------------------------------------------------------------------------
     Build 3D Spatial Geometry (4 Strata, 100-Day Ascending Helix, 10 Hubs)
     -------------------------------------------------------------------------- */
  function buildGeometry() {
    dayPoints3D = [];
    phaseHubs3D = [];

    const totalDays = 100;
    const ySpan = 230;
    const baseRadius = 122;
    const turns = 2.55;

    for (let d = 1; d <= totalDays; d++) {
      const t = (d - 1) / (totalDays - 1);
      const angle = -Math.PI * 0.85 + t * Math.PI * 2 * turns;
      const radius = baseRadius * (1.03 - 0.24 * t);
      const y = (t - 0.5) * ySpan;
      const x = Math.cos(angle) * radius;
      const z = Math.sin(angle) * radius;
      const phaseNum = Math.ceil(d / 10);

      dayPoints3D.push({
        kind: "day",
        day: d,
        phase: phaseNum,
        stratum: STRATA_PHASES[phaseNum],
        isCapstone: d % 10 === 0,
        x,
        y,
        z,
        angle,
      });
    }

    for (let p = 1; p <= 10; p++) {
      const midIndex = (p - 1) * 10 + 4;
      const anchor = dayPoints3D[midIndex];
      const outward = 1.24;
      phaseHubs3D.push({
        kind: "phase",
        phase: p,
        stratum: STRATA_PHASES[p],
        x: anchor.x * outward,
        y: anchor.y,
        z: anchor.z * outward,
      });
    }
  }

  function projectPoint(x, y, z, width, height) {
    const cosY = Math.cos(camYaw);
    const sinY = Math.sin(camYaw);
    const x1 = x * cosY - z * sinY;
    const z1 = x * sinY + z * cosY;

    const cosP = Math.cos(camPitch);
    const sinP = Math.sin(camPitch);
    const y2 = y * cosP - z1 * sinP;
    const z2 = y * sinP + z1 * cosP;

    const fov = 590;
    const dist = 540 / camZoom;
    const denom = Math.max(95, dist - z2);
    const scale = (fov / denom) * (Math.min(width, height) / 460);

    return {
      sx: width * 0.5 + x1 * scale,
      sy: height * 0.51 - y2 * scale,
      depth: z2,
      scale,
    };
  }

  function isPhaseHighlighted(pNum) {
    return (TRACK_HIGHLIGHTS[activeTrack] || TRACK_HIGHLIGHTS.all).has(pNum);
  }

  function isEdgeHighlighted(fromP, toP) {
    if (activeTrack !== "all") {
      return isPhaseHighlighted(fromP) && isPhaseHighlighted(toP);
    }
    return fromP === selectedPhase || toP === selectedPhase;
  }

  function drawDiagram(canvas) {
    if (!canvas || !courseData) return;
    const rect = canvas.getBoundingClientRect();
    const width = Math.max(280, Math.round(rect.width));
    const height = Math.max(300, Math.round(rect.height));
    const dpr = Math.min(window.devicePixelRatio || 1, 2);

    if (canvas.width !== width * dpr || canvas.height !== height * dpr) {
      canvas.width = width * dpr;
      canvas.height = height * dpr;
    }

    const ctx = canvas.getContext("2d");
    if (!ctx) return;
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    ctx.clearRect(0, 0, width, height);

    // 1. Subtle central vertical spine axis
    const bot = projectPoint(0, -126, 0, width, height);
    const top = projectPoint(0, 128, 0, width, height);
    ctx.save();
    ctx.beginPath();
    ctx.setLineDash([3, 5]);
    ctx.moveTo(bot.sx, bot.sy);
    ctx.lineTo(top.sx, top.sy);
    ctx.strokeStyle = themeColors.ruleStrong;
    ctx.lineWidth = 1;
    ctx.stroke();
    ctx.restore();

    // 2. 4 Ascending Architectural Stratum Rings
    const stratumHeights = [-92, -32, 34, 98];
    const stratumRadii = [148, 138, 128, 118];

    stratumHeights.forEach((syVal, idx) => {
      const r = stratumRadii[idx];
      const segs = 48;
      ctx.save();
      ctx.beginPath();
      for (let s = 0; s <= segs; s++) {
        const a = (s / segs) * Math.PI * 2;
        const pt = projectPoint(Math.cos(a) * r, syVal, Math.sin(a) * r, width, height);
        if (s === 0) ctx.moveTo(pt.sx, pt.sy);
        else ctx.lineTo(pt.sx, pt.sy);
      }
      ctx.closePath();
      ctx.fillStyle = themeColors.isDark
        ? "rgba(255, 255, 255, 0.015)"
        : "rgba(30, 35, 42, 0.018)";
      ctx.fill();
      ctx.strokeStyle = themeColors.rule;
      ctx.lineWidth = 1;
      ctx.stroke();

      // Stratum altitude tick on right edge of ring
      const tickPt = projectPoint(r, syVal, 0, width, height);
      ctx.font = `600 10px "JetBrains Mono", monospace`;
      ctx.fillStyle = themeColors.inkMuted;
      ctx.textAlign = "left";
      ctx.textBaseline = "middle";
      if (width >= 480) {
        ctx.fillText(`S${idx + 1}`, tickPt.sx + 6, tickPt.sy);
      }
      ctx.restore();
    });

    // 3. Helix backbone curve connecting Days 1..100
    const projDays = dayPoints3D.map((d) => ({
      ...d,
      p: projectPoint(d.x, d.y, d.z, width, height),
    }));

    for (let i = 0; i < projDays.length - 1; i++) {
      const a = projDays[i];
      const b = projDays[i + 1];
      const hi = isPhaseHighlighted(a.phase) || isPhaseHighlighted(b.phase);
      ctx.beginPath();
      ctx.moveTo(a.p.sx, a.p.sy);
      ctx.lineTo(b.p.sx, b.p.sy);
      ctx.strokeStyle = hi ? themeColors.ruleStrong : themeColors.rule;
      ctx.globalAlpha = hi ? 0.92 : 0.35;
      ctx.lineWidth = hi ? 1.5 : 1.0;
      ctx.stroke();
    }
    ctx.globalAlpha = 1;

    // 4. Directed 3D Cross-Phase Dependency Arcs (Quadratic Bézier)
    const projHubs = phaseHubs3D.map((h) => ({
      ...h,
      p: projectPoint(h.x, h.y, h.z, width, height),
    }));
    const hubByPhase = new Map(projHubs.map((h) => [h.phase, h]));

    DEPENDENCIES.forEach(([fromP, toP]) => {
      const h1 = hubByPhase.get(fromP);
      const h2 = hubByPhase.get(toP);
      if (!h1 || !h2) return;

      const midX = (h1.x + h2.x) * 0.28;
      const midY = (h1.y + h2.y) * 0.52 + 16;
      const midZ = (h1.z + h2.z) * 0.28;
      const ctrl = projectPoint(midX, midY, midZ, width, height);

      const hi = isEdgeHighlighted(fromP, toP);
      ctx.save();
      ctx.beginPath();
      ctx.moveTo(h1.p.sx, h1.p.sy);
      ctx.quadraticCurveTo(ctrl.sx, ctrl.sy, h2.p.sx, h2.p.sy);
      ctx.strokeStyle = hi ? themeColors.accent : themeColors.slate;
      ctx.globalAlpha = hi ? 0.88 : 0.22;
      ctx.lineWidth = hi ? 2.0 : 1.0;
      if (!hi) ctx.setLineDash([4, 4]);
      ctx.stroke();

      // Directional arrowhead near destination hub for highlighted arcs
      if (hi) {
        ctx.setLineDash([]);
        const tEnd = 0.88;
        const inv = 1 - tEnd;
        const ex = inv * inv * h1.p.sx + 2 * inv * tEnd * ctrl.sx + tEnd * tEnd * h2.p.sx;
        const ey = inv * inv * h1.p.sy + 2 * inv * tEnd * ctrl.sy + tEnd * tEnd * h2.p.sy;
        const dx = 2 * inv * (ctrl.sx - h1.p.sx) + 2 * tEnd * (h2.p.sx - ctrl.sx);
        const dy = 2 * inv * (ctrl.sy - h1.p.sy) + 2 * tEnd * (h2.p.sy - ctrl.sy);
        const ang = Math.atan2(dy, dx);
        const len = 7;
        ctx.beginPath();
        ctx.moveTo(ex, ey);
        ctx.lineTo(ex - len * Math.cos(ang - 0.45), ey - len * Math.sin(ang - 0.45));
        ctx.lineTo(ex - len * Math.cos(ang + 0.45), ey - len * Math.sin(ang + 0.45));
        ctx.closePath();
        ctx.fillStyle = themeColors.accent;
        ctx.fill();
      }
      ctx.restore();
    });

    // 5. Painter's-algorithm depth sort for all 100 day beads + 10 phase hubs
    const drawList = [...projDays, ...projHubs].sort((a, b) => a.p.depth - b.p.depth);
    projectedHitItems = [];

    drawList.forEach((item) => {
      const hi = isPhaseHighlighted(item.phase);
      if (item.kind === "day") {
        const isDone = doneDays.has(item.day);
        const isSel = selectedDay === item.day;
        const isHov = hoverItem?.kind === "day" && hoverItem.day === item.day;
        const baseR = item.isCapstone ? 4.8 : 2.9;
        const radius = Math.max(2.1, baseR * Math.min(1.35, Math.max(0.7, item.p.scale * 0.9)));

        ctx.save();
        ctx.globalAlpha = hi ? 1.0 : 0.25;

        if (item.isCapstone) {
          ctx.beginPath();
          ctx.arc(item.p.sx, item.p.sy, radius + 2.4, 0, Math.PI * 2);
          ctx.strokeStyle = isDone ? themeColors.pass : themeColors.accent;
          ctx.lineWidth = 1.4;
          ctx.stroke();
        }

        ctx.beginPath();
        ctx.arc(item.p.sx, item.p.sy, isSel || isHov ? radius + 1.8 : radius, 0, Math.PI * 2);
        if (isSel || isHov) {
          ctx.fillStyle = themeColors.accent;
        } else if (isDone) {
          ctx.fillStyle = themeColors.pass;
        } else if (item.phase === selectedPhase) {
          ctx.fillStyle = themeColors.ink;
        } else {
          ctx.fillStyle = themeColors.bg;
        }
        ctx.fill();
        ctx.lineWidth = 1.2;
        ctx.strokeStyle = isDone
          ? themeColors.pass
          : item.isCapstone
            ? themeColors.accent
            : themeColors.inkMuted;
        ctx.stroke();
        ctx.restore();

        projectedHitItems.push({
          kind: "day",
          day: item.day,
          phase: item.phase,
          sx: item.p.sx,
          sy: item.p.sy,
          r: radius + 6,
          depth: item.p.depth,
        });
      } else {
        const isSelPhase = selectedPhase === item.phase && !selectedDay;
        const isHovPhase = hoverItem?.kind === "phase" && hoverItem.phase === item.phase;
        const isActive = item.phase === selectedPhase || isHovPhase;
        const hubR = isActive ? 8.5 : 6.5;

        ctx.save();
        ctx.globalAlpha = hi || isActive ? 1.0 : 0.34;

        // Node circle
        ctx.beginPath();
        ctx.arc(item.p.sx, item.p.sy, hubR, 0, Math.PI * 2);
        ctx.fillStyle = isActive ? themeColors.accent : themeColors.bg;
        ctx.fill();
        ctx.lineWidth = isActive ? 2.2 : 1.7;
        ctx.strokeStyle = isActive ? themeColors.accent : themeColors.ink;
        ctx.stroke();
        ctx.restore();

        projectedHitItems.push({
          kind: "phase",
          phase: item.phase,
          sx: item.p.sx,
          sy: item.p.sy,
          r: hubR + 10,
          depth: item.p.depth,
        });
      }
    });

    // 6. De-conflicted Architectural Callout Pass (Zero Overlapping Labels)
    const compactMobile = width < 480;
    const labelFontBase = compactMobile ? 10 : 11;
    const boxH = 20;
    const minStepY = 25;
    const padEdge = 10;

    function relaxColumn(items) {
      if (items.length === 0) return;
      items.sort((a, b) => a.idealY - b.idealY);
      const minCenterY = 16;
      const maxCenterY = height - 16;
      items[0].ly = Math.max(minCenterY, Math.min(maxCenterY, items[0].idealY));
      for (let i = 1; i < items.length; i++) {
        items[i].ly = Math.max(items[i].idealY, items[i - 1].ly + minStepY);
      }
      if (items[items.length - 1].ly > maxCenterY) {
        items[items.length - 1].ly = maxCenterY;
        for (let i = items.length - 2; i >= 0; i--) {
          items[i].ly = Math.min(items[i].ly, items[i + 1].ly - minStepY);
        }
      }
      if (items[0].ly < minCenterY) {
        items[0].ly = minCenterY;
        for (let i = 1; i < items.length; i++) {
          items[i].ly = Math.max(items[i].ly, items[i - 1].ly + minStepY);
        }
      }
    }

    const leftLabels = [];
    const rightLabels = [];

    projHubs.forEach((item) => {
      const hi = isPhaseHighlighted(item.phase);
      const isSelPhase = selectedPhase === item.phase && !selectedDay;
      const isHovPhase = hoverItem?.kind === "phase" && hoverItem.phase === item.phase;
      const isActive = item.phase === selectedPhase || isHovPhase;
      const shortName = getPhaseShortLabel(item.phase);
      const pTag = `P${String(item.phase).padStart(2, "0")}`;
      const tagText = compactMobile && !isActive ? pTag : `${pTag} ${shortName}`;

      ctx.font = `${isActive ? 600 : 500} ${labelFontBase}px "JetBrains Mono", "Noto Sans SC", monospace`;
      const boxW = Math.ceil(ctx.measureText(tagText).width + 12);
      const onRight = item.p.sx >= width * 0.5;

      const entry = {
        phase: item.phase,
        hubX: item.p.sx,
        hubY: item.p.sy,
        depth: item.p.depth,
        hi,
        isSelPhase,
        isActive,
        tagText,
        boxW,
        onRight,
        idealY: item.p.sy,
        ly: item.p.sy,
      };
      if (onRight) {
        rightLabels.push(entry);
      } else {
        leftLabels.push(entry);
      }
    });

    relaxColumn(leftLabels);
    relaxColumn(rightLabels);

    const allLabels = [...leftLabels, ...rightLabels];
    allLabels.forEach((lbl) => {
      const flankRightMin = compactMobile ? width - padEdge - lbl.boxW : width * 0.72;
      const flankLeftMax = compactMobile ? padEdge + lbl.boxW : width * 0.28;

      let lx;
      if (lbl.onRight) {
        lx = Math.min(width - padEdge - lbl.boxW, Math.max(lbl.hubX + 20, flankRightMin));
      } else {
        lx = Math.max(padEdge, Math.min(lbl.hubX - 20 - lbl.boxW, flankLeftMax - lbl.boxW));
      }

      const anchorX = lbl.onRight ? lx : lx + lbl.boxW;
      const anchorY = lbl.ly;

      ctx.save();
      // Hairline drafting leader from hub node to label edge
      ctx.beginPath();
      ctx.moveTo(lbl.hubX, lbl.hubY);
      const elbowX = lbl.onRight
        ? Math.max(lbl.hubX + 8, anchorX - 10)
        : Math.min(lbl.hubX - 8, anchorX + 10);
      ctx.lineTo(elbowX, anchorY);
      ctx.lineTo(anchorX, anchorY);
      ctx.strokeStyle = lbl.isActive ? themeColors.accent : themeColors.ruleStrong;
      ctx.globalAlpha = lbl.hi || lbl.isActive ? 0.85 : 0.28;
      ctx.lineWidth = lbl.isActive ? 1.4 : 0.9;
      ctx.stroke();

      // Label pill box
      ctx.globalAlpha = lbl.hi || lbl.isActive ? 0.96 : 0.58;
      ctx.fillStyle = themeColors.bg;
      ctx.beginPath();
      ctx.roundRect(lx, anchorY - boxH / 2, lbl.boxW, boxH, 3);
      ctx.fill();
      ctx.strokeStyle = lbl.isActive ? themeColors.accent : themeColors.rule;
      ctx.lineWidth = lbl.isActive ? 1.4 : 1;
      ctx.stroke();

      // Label text
      ctx.font = `${lbl.isActive ? 600 : 500} ${labelFontBase}px "JetBrains Mono", "Noto Sans SC", monospace`;
      ctx.globalAlpha = lbl.hi || lbl.isActive ? 1.0 : 0.52;
      ctx.fillStyle = lbl.isSelPhase || lbl.isActive ? themeColors.accent : themeColors.ink;
      ctx.textAlign = "left";
      ctx.textBaseline = "middle";
      ctx.fillText(lbl.tagText, lx + 6, anchorY + 0.5);
      ctx.restore();

      // Make label box itself clickable
      projectedHitItems.push({
        kind: "phase",
        phase: lbl.phase,
        box: { x: lx, y: anchorY - boxH / 2, w: lbl.boxW, h: boxH },
        sx: lx + lbl.boxW / 2,
        sy: anchorY,
        r: 0,
        depth: lbl.depth + 200,
      });
    });
  }

  /* --------------------------------------------------------------------------
     Render Inspector Panel
     -------------------------------------------------------------------------- */
  function renderInspector() {
    const panel = document.getElementById("d3d-inspector");
    if (!panel || !courseData) return;

    const pInfo = getPhaseInfo(selectedPhase);
    if (!pInfo) return;
    const stratumLabel = getStratumLabel(STRATA_PHASES[selectedPhase]);

    const dayInfo = selectedDay ? getDayInfo(selectedDay) : null;
    const targetDoc = dayInfo ? dayInfo.doc : pInfo.overviewDoc;
    const wordsSuffix = d3dText("inspector", "wordsSuffix", "words");

    const badgeText = dayInfo
      ? d3dText("inspector", "dayBadge", `Day ${dayInfo.day} · Phase ${dayInfo.phase}`, {
          day: dayInfo.day,
          phase: dayInfo.phase,
        }) + ` · ${dayInfo.wordCount.toLocaleString()} ${wordsSuffix}`
      : d3dText("inspector", "phaseBadge", `Phase ${pInfo.number} · Days ${pInfo.dayStart}–${pInfo.dayEnd}`, {
          num: String(pInfo.number).padStart(2, "0"),
          start: pInfo.dayStart,
          end: pInfo.dayEnd,
        });

    const headingTitle = dayInfo
      ? LANG === "zh"
        ? `第 ${dayInfo.day} 天：${dayInfo.title}`
        : `Day ${dayInfo.day}: ${dayInfo.title}`
      : pInfo.title;

    const copyLabel = dayInfo
      ? d3dText("inspector", "sharpThesis", "The Sharp Thesis")
      : d3dText("inspector", "coreQuestion", "Core Engineering Question");
    const copyText = dayInfo ? dayInfo.thesis : pInfo.question;

    const phaseDays = courseData.days.filter((d) => d.phase === pInfo.number);
    const upstream = DEPENDENCIES.filter(([, toP]) => toP === selectedPhase);
    const downstream = DEPENDENCIES.filter(([fromP]) => fromP === selectedPhase);
    const noneText = d3dText("inspector", "none", "Entry / Terminal Node");

    function depChipHtml(targetP, edgeFrom, edgeTo, fallbackReason) {
      const edgeKey = `${edgeFrom}-${edgeTo}`;
      const reason =
        LANG === "zh" && zhPack?.diagram3d?.edges?.[edgeKey]
          ? zhPack.diagram3d.edges[edgeKey]
          : fallbackReason;
      const short = getPhaseShortLabel(targetP);
      return `<button type="button" class="dep-chip" data-jump-phase="${targetP}" title="${escapeHtml(reason)}">P${String(targetP).padStart(2, "0")} · ${escapeHtml(short)}</button>`;
    }

    panel.innerHTML = `
      <div>
        <p class="d3d-insp-stratum">${escapeHtml(stratumLabel)}</p>
        <p class="d3d-insp-badge">${escapeHtml(badgeText)}</p>
        <h3 class="d3d-insp-title">${escapeHtml(headingTitle)}</h3>
        <div class="d3d-sublabel">${escapeHtml(copyLabel)}</div>
        <p class="d3d-insp-copy">${escapeHtml(copyText)}</p>
      </div>

      <div>
        <div class="d3d-sublabel">${escapeHtml(d3dText("inspector", "daysInPhase", "Days in Phase (click bead or tile)"))}</div>
        <div class="mini-day-grid">
          ${phaseDays
            .map((d) => {
              const isSel = selectedDay === d.day;
              const isDone = doneDays.has(d.day);
              const isCap = d.day % 10 === 0;
              return `<button type="button" class="mini-day-btn ${isCap ? "is-capstone" : ""} ${isDone ? "is-done" : ""} ${isSel ? "is-selected" : ""}" data-select-day="${d.day}" title="Day ${d.day}: ${escapeHtml(getDayInfo(d.day).title)}">D${pad3(d.day)}</button>`;
            })
            .join("")}
        </div>
      </div>

      <div class="dep-groups">
        <div>
          <div class="d3d-sublabel">${escapeHtml(d3dText("inspector", "upstream", "Upstream Dependencies"))}</div>
          <div class="dep-list">
            ${
              upstream.length
                ? upstream.map(([f, t, r]) => depChipHtml(f, f, t, r)).join("")
                : `<span style="font-size:0.78rem;color:var(--ink-muted);">${escapeHtml(noneText)}</span>`
            }
          </div>
        </div>
        <div>
          <div class="d3d-sublabel">${escapeHtml(d3dText("inspector", "downstream", "Downstream Unlock"))}</div>
          <div class="dep-list">
            ${
              downstream.length
                ? downstream.map(([f, t, r]) => depChipHtml(t, f, t, r)).join("")
                : `<span style="font-size:0.78rem;color:var(--ink-muted);">${escapeHtml(noneText)}</span>`
            }
          </div>
        </div>
      </div>

      <div class="d3d-insp-actions">
        <a class="btn-primary" id="d3d-open-reader" href="${readerHref(targetDoc)}">${escapeHtml(d3dText("inspector", "openReader", "Open in Reader →"))}</a>
        <button type="button" class="btn-secondary" id="d3d-filter-syllabus">${escapeHtml(d3dText("inspector", "filterBelow", "Filter Syllabus Below"))}</button>
      </div>
    `;

    panel.querySelectorAll("button[data-select-day]").forEach((btn) => {
      btn.addEventListener("click", () => {
        const dayNum = Number(btn.getAttribute("data-select-day"));
        selectedDay = selectedDay === dayNum ? null : dayNum;
        renderInspector();
        requestDraw();
      });
    });

    panel.querySelectorAll("button[data-jump-phase]").forEach((btn) => {
      btn.addEventListener("click", () => {
        const targetP = Number(btn.getAttribute("data-jump-phase"));
        focusPhase(targetP);
      });
    });

    const filterBtn = document.getElementById("d3d-filter-syllabus");
    if (filterBtn) {
      filterBtn.addEventListener("click", () => {
        window.dispatchEvent(
          new CustomEvent("aisafety:focus-phase", { detail: { phase: selectedPhase } })
        );
      });
    }
  }

  function focusPhase(phaseNum) {
    selectedPhase = phaseNum;
    selectedDay = null;
    const hub = phaseHubs3D.find((h) => h.phase === phaseNum);
    if (hub && activeView !== "top") {
      // Orient yaw toward selected phase gently without jarring snap
      targetYaw = -Math.atan2(hub.z, hub.x) + Math.PI * 0.35;
      camAnimating = true;
      autoOrbit = false;
      syncOrbitButton();
    }
    renderInspector();
    startLoop();
  }

  /* --------------------------------------------------------------------------
     Camera Animation & Event Loop
     -------------------------------------------------------------------------- */
  function startLoop() {
    if (rafId !== null) return;
    lastTs = performance.now();
    rafId = requestAnimationFrame(tick);
  }

  function requestDraw() {
    const canvas = document.getElementById("course-3d-canvas");
    drawDiagram(canvas);
  }

  function tick(ts) {
    const dt = Math.min(0.05, (ts - lastTs) / 1000);
    lastTs = ts;
    let needsMore = false;

    if (autoOrbit && !isDragging && !camAnimating) {
      camYaw += dt * 0.16;
      needsMore = true;
    }

    if (camAnimating) {
      const alpha = 1 - Math.pow(0.001, dt);
      camYaw += (targetYaw - camYaw) * alpha;
      camPitch += (targetPitch - camPitch) * alpha;
      camZoom += (targetZoom - camZoom) * alpha;
      if (
        Math.abs(targetYaw - camYaw) < 0.003 &&
        Math.abs(targetPitch - camPitch) < 0.003 &&
        Math.abs(targetZoom - camZoom) < 0.003
      ) {
        camYaw = targetYaw;
        camPitch = targetPitch;
        camZoom = targetZoom;
        camAnimating = false;
      } else {
        needsMore = true;
      }
    }

    requestDraw();

    if (needsMore || isDragging) {
      rafId = requestAnimationFrame(tick);
    } else {
      rafId = null;
    }
  }

  function syncOrbitButton() {
    const btn = document.getElementById("d3d-orbit-toggle");
    if (!btn) return;
    btn.textContent = autoOrbit
      ? d3dText("controls", "orbitPause", "Pause")
      : d3dText("controls", "orbitPlay", "Orbit");
    btn.setAttribute("aria-pressed", String(autoOrbit));
  }

  function pickAt(canvas, clientX, clientY) {
    const rect = canvas.getBoundingClientRect();
    const px = clientX - rect.left;
    const py = clientY - rect.top;

    // Prioritize front-most hits; check phase hubs/labels first, then day beads
    let best = null;
    for (let i = projectedHitItems.length - 1; i >= 0; i--) {
      const item = projectedHitItems[i];
      let hit = false;
      if (item.box) {
        hit =
          px >= item.box.x &&
          px <= item.box.x + item.box.w &&
          py >= item.box.y &&
          py <= item.box.y + item.box.h;
      } else {
        const dx = px - item.sx;
        const dy = py - item.sy;
        hit = dx * dx + dy * dy <= item.r * item.r;
      }
      if (hit) {
        if (!best || (item.kind === "phase" && best.kind !== "phase") || item.depth > best.depth) {
          best = item;
        }
      }
    }
    return best;
  }

  function wireControls(canvas) {
    // View presets
    document.querySelectorAll("button[data-d3d-view]").forEach((btn) => {
      btn.addEventListener("click", () => {
        const view = btn.getAttribute("data-d3d-view") || "helix";
        const preset = VIEW_PRESETS[view];
        if (!preset) return;
        activeView = view;
        document.querySelectorAll("button[data-d3d-view]").forEach((b) => {
          const act = b === btn;
          b.classList.toggle("is-active", act);
          b.setAttribute("aria-pressed", String(act));
        });
        targetYaw = preset.yaw;
        targetPitch = preset.pitch;
        targetZoom = preset.zoom;
        camAnimating = true;
        autoOrbit = view === "helix" && !prefersReducedMotion;
        syncOrbitButton();
        startLoop();
      });
    });

    // Track filter pills
    document.querySelectorAll("button[data-d3d-track]").forEach((btn) => {
      btn.addEventListener("click", () => {
        activeTrack = btn.getAttribute("data-d3d-track") || "all";
        document.querySelectorAll("button[data-d3d-track]").forEach((b) => {
          const act = b === btn;
          b.classList.toggle("is-active", act);
          b.setAttribute("aria-pressed", String(act));
        });
        requestDraw();
      });
    });

    // Orbit toggle
    const orbitBtn = document.getElementById("d3d-orbit-toggle");
    if (orbitBtn) {
      syncOrbitButton();
      orbitBtn.addEventListener("click", () => {
        autoOrbit = !autoOrbit;
        syncOrbitButton();
        if (autoOrbit) startLoop();
      });
    }

    // Zoom & reset
    document.getElementById("d3d-zoom-in")?.addEventListener("click", () => {
      targetZoom = Math.min(1.55, camZoom + 0.14);
      targetYaw = camYaw;
      targetPitch = camPitch;
      camAnimating = true;
      startLoop();
    });

    document.getElementById("d3d-zoom-out")?.addEventListener("click", () => {
      targetZoom = Math.max(0.68, camZoom - 0.14);
      targetYaw = camYaw;
      targetPitch = camPitch;
      camAnimating = true;
      startLoop();
    });

    document.getElementById("d3d-reset")?.addEventListener("click", () => {
      const preset = VIEW_PRESETS[activeView] || VIEW_PRESETS.helix;
      targetYaw = preset.yaw;
      targetPitch = preset.pitch;
      targetZoom = preset.zoom;
      camAnimating = true;
      startLoop();
    });

    // Canvas pointer drag & picking
    canvas.addEventListener("pointerdown", (ev) => {
      isDragging = true;
      dragMoved = false;
      camAnimating = false;
      dragStart = { x: ev.clientX, y: ev.clientY };
      canvas.setPointerCapture?.(ev.pointerId);
      startLoop();
    });

    canvas.addEventListener("pointermove", (ev) => {
      if (isDragging) {
        const dx = ev.clientX - dragStart.x;
        const dy = ev.clientY - dragStart.y;
        if (Math.abs(dx) > 3 || Math.abs(dy) > 3) {
          dragMoved = true;
          autoOrbit = false;
          syncOrbitButton();
        }
        camYaw += dx * 0.0075;
        camPitch = Math.max(-0.55, Math.min(1.45, camPitch + dy * 0.0065));
        dragStart = { x: ev.clientX, y: ev.clientY };
        requestDraw();
        return;
      }

      const hit = pickAt(canvas, ev.clientX, ev.clientY);
      const changed =
        (hit?.kind || null) !== (hoverItem?.kind || null) ||
        (hit?.phase || null) !== (hoverItem?.phase || null) ||
        (hit?.day || null) !== (hoverItem?.day || null);
      hoverItem = hit;
      canvas.style.cursor = hit ? "pointer" : "grab";
      if (changed) requestDraw();
    });

    const endDrag = (ev) => {
      if (!isDragging) return;
      isDragging = false;
      if (!dragMoved) {
        const hit = pickAt(canvas, ev.clientX, ev.clientY);
        if (hit) {
          if (hit.kind === "phase") {
            selectedPhase = hit.phase;
            selectedDay = null;
          } else if (hit.kind === "day") {
            selectedPhase = hit.phase;
            selectedDay = hit.day;
          }
          renderInspector();
          requestDraw();
        }
      }
    };

    canvas.addEventListener("pointerup", endDrag);
    canvas.addEventListener("pointercancel", () => {
      isDragging = false;
    });

    // Keyboard rotation accessibility on focused canvas
    canvas.addEventListener("keydown", (ev) => {
      if (ev.key === "ArrowLeft") {
        ev.preventDefault();
        autoOrbit = false;
        syncOrbitButton();
        camYaw -= 0.14;
        requestDraw();
      } else if (ev.key === "ArrowRight") {
        ev.preventDefault();
        autoOrbit = false;
        syncOrbitButton();
        camYaw += 0.14;
        requestDraw();
      } else if (ev.key === "ArrowUp") {
        ev.preventDefault();
        camPitch = Math.min(1.45, camPitch + 0.1);
        requestDraw();
      } else if (ev.key === "ArrowDown") {
        ev.preventDefault();
        camPitch = Math.max(-0.55, camPitch - 0.1);
        requestDraw();
      }
    });
  }

  async function boot() {
    const canvas = document.getElementById("course-3d-canvas");
    if (!canvas) return;

    doneDays = loadDoneDays();
    readThemeTokens();

    try {
      const fetches = [fetch(`${SITE_BASE}/site/course-data.json`)];
      if (LANG === "zh") {
        fetches.push(fetch(`${SITE_BASE}/site/i18n-zh.json`));
      }
      const resps = await Promise.all(fetches);
      if (!resps[0].ok) return;
      courseData = await resps[0].json();
      if (LANG === "zh" && resps[1] && resps[1].ok) {
        zhPack = await resps[1].json();
      }
    } catch (_e) {
      return;
    }

    buildGeometry();
    wireControls(canvas);
    renderInspector();
    requestDraw();

    if (autoOrbit) {
      startLoop();
    }

    if (typeof ResizeObserver === "function") {
      new ResizeObserver(() => requestDraw()).observe(canvas.parentElement || canvas);
    }

    new MutationObserver(() => {
      readThemeTokens();
      requestDraw();
    }).observe(document.documentElement, {
      attributes: true,
      attributeFilter: ["data-theme"],
    });

    window.addEventListener("aisafety:progress-updated", () => {
      doneDays = loadDoneDays();
      renderInspector();
      requestDraw();
    });
  }

  document.addEventListener("DOMContentLoaded", boot);
})();
