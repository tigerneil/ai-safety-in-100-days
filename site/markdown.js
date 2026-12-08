/* ==========================================================================
   Zero-dependency GFM Markdown + Relative Link Resolver for Built-In Reader
   ========================================================================== */

(function (global) {
  "use strict";

  const REPO_BLOB_BASE = "https://github.com/tigerneil/ai-safety-in-100-days/blob/master/";

  function escapeHtml(str) {
    return str
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");
  }

  function slugify(text) {
    return text
      .toLowerCase()
      .replace(/<[^>]+>/g, "")
      .replace(/[^a-z0-9\s-]/g, "")
      .trim()
      .replace(/\s+/g, "-")
      .replace(/-+/g, "-") || "section";
  }

  function normalizeRepoPath(baseDocPath, relTarget) {
    const cleanTarget = relTarget.replace(/^<|>$/g, "").trim();
    if (!cleanTarget) return "";
    if (/^(https?:|mailto:|#)/i.test(cleanTarget)) {
      return cleanTarget;
    }

    const hashIdx = cleanTarget.indexOf("#");
    const pathPart = hashIdx === -1 ? cleanTarget : cleanTarget.slice(0, hashIdx);
    const hashPart = hashIdx === -1 ? "" : cleanTarget.slice(hashIdx);

    const baseParts = (baseDocPath || "").split("/").filter(Boolean);
    if (baseParts.length > 0) {
      baseParts.pop(); // remove current filename
    }

    for (const seg of pathPart.split("/")) {
      if (!seg || seg === ".") continue;
      if (seg === "..") {
        if (baseParts.length > 0) baseParts.pop();
      } else {
        baseParts.push(seg);
      }
    }
    return baseParts.join("/") + hashPart;
  }

  function resolveMarkdownHref(baseDocPath, rawHref, lang) {
    const trimmed = rawHref.trim();
    if (!trimmed) return { href: "#", external: false };
    if (trimmed.startsWith("#")) return { href: trimmed, external: false };
    if (/^(https?:|mailto:)/i.test(trimmed)) {
      return { href: trimmed, external: true };
    }

    const normalized = normalizeRepoPath(baseDocPath, trimmed);
    const hashIdx = normalized.indexOf("#");
    const pathOnly = hashIdx === -1 ? normalized : normalized.slice(0, hashIdx);
    const hashOnly = hashIdx === -1 ? "" : normalized.slice(hashIdx);

    if (pathOnly.toLowerCase().endsWith(".md")) {
      const langParam = lang === "zh" ? "&lang=zh" : "";
      return {
        href: `reader.html?doc=${encodeURIComponent(pathOnly)}${langParam}${hashOnly}`,
        external: false,
      };
    }
    return {
      href: `${REPO_BLOB_BASE}${pathOnly}${hashOnly}`,
      external: true,
    };
  }

  function renderInline(raw, baseDocPath, lang) {
    const codeTokens = [];
    const mathTokens = [];

    // 1. Protect inline code spans first
    let work = raw.replace(/(`+)([^`]*?)\1/g, (_, _ticks, code) => {
      const idx = codeTokens.length;
      codeTokens.push(`<code>${escapeHtml(code)}</code>`);
      return `\u0000CODE${idx}\u0000`;
    });

    // 2. Protect escaped \$ so prices ($100) do not trigger math
    work = work.replace(/\\\$/g, "\u0000LITDOLLAR\u0000");

    // 3. Protect inline $...$ and \(...\) math
    work = work.replace(/\\\((.+?)\\\)/g, (_, tex) => {
      const idx = mathTokens.length;
      mathTokens.push(`<span class="math-inline">\\(${escapeHtml(tex)}\\)</span>`);
      return `\u0000MATH${idx}\u0000`;
    });
    work = work.replace(/\$([^\n$]+?)\$/g, (_, tex) => {
      if (/^\s|\s$/.test(tex) && !/[\\^_{}=+\-*/]/.test(tex)) {
        return `$${tex}$`;
      }
      const idx = mathTokens.length;
      mathTokens.push(`<span class="math-inline">$${escapeHtml(tex)}$</span>`);
      return `\u0000MATH${idx}\u0000`;
    });

    // 4. Escape HTML in remaining prose
    work = escapeHtml(work);

    // 5. Links [text](href)
    work = work.replace(/\[([^\[\]]+)\]\(([^)]+)\)/g, (_, label, rawHref) => {
      const urlOnly = rawHref.trim().split(/\s+/)[0];
      const resolved = resolveMarkdownHref(baseDocPath, urlOnly, lang);
      const attrs = resolved.external ? ' target="_blank" rel="noopener noreferrer"' : "";
      return `<a href="${escapeHtml(resolved.href)}"${attrs}>${label}</a>`;
    });

    // 6. Strong, emphasis, strikethrough
    work = work.replace(/\*\*([^*\n]+)\*\*/g, "<strong>$1</strong>");
    work = work.replace(/__([^_\n]+)__/g, "<strong>$1</strong>");
    work = work.replace(/(^|[^\w])\*([^*\n]+)\*(?!\*)/g, "$1<em>$2</em>");
    work = work.replace(/(^|[^\w])_([^_\n]+)_(?!_)/g, "$1<em>$2</em>");
    work = work.replace(/~~([^~\n]+)~~/g, "<del>$1</del>");

    // 7. Restore tokens
    work = work.replace(/\u0000LITDOLLAR\u0000/g, "$");
    work = work.replace(/\u0000MATH(\d+)\u0000/g, (_, i) => mathTokens[Number(i)]);
    work = work.replace(/\u0000CODE(\d+)\u0000/g, (_, i) => codeTokens[Number(i)]);
    return work;
  }

  function isTableDivider(line) {
    return /^\|?(\s*:?-{3,}:?\s*\|)+\s*:?-{3,}:?\s*\|?$/.test(line.trim());
  }

  function splitTableRow(line) {
    let trimmed = line.trim();
    if (trimmed.startsWith("|")) trimmed = trimmed.slice(1);
    if (trimmed.endsWith("|")) trimmed = trimmed.slice(0, -1);
    const cells = [];
    let cur = "";
    let inCode = false;
    for (let i = 0; i < trimmed.length; i++) {
      const ch = trimmed[i];
      if (ch === "`") inCode = !inCode;
      if (ch === "|" && !inCode && trimmed[i - 1] !== "\\") {
        cells.push(cur.trim());
        cur = "";
      } else {
        cur += ch;
      }
    }
    cells.push(cur.trim());
    return cells;
  }

  function parseAlignments(dividerLine) {
    return splitTableRow(dividerLine).map((cell) => {
      const c = cell.trim();
      if (c.startsWith(":") && c.endsWith(":")) return "center";
      if (c.endsWith(":")) return "right";
      return "left";
    });
  }

  function renderMarkdown(mdText, currentDocPath, lang) {
    const lines = mdText.replace(/\r\n?/g, "\n").split("\n");
    const html = [];
    const headings = [];
    const usedIds = new Map();

    let i = 0;
    let codeBlockId = 0;

    function nextHeadingId(rawText) {
      const base = slugify(rawText);
      const count = usedIds.get(base) || 0;
      usedIds.set(base, count + 1);
      return count === 0 ? base : `${base}-${count}`;
    }

    function isBlockBoundary(line) {
      const t = line.trim();
      if (!t) return true;
      if (/^#{1,4}\s+/.test(t)) return true;
      if (/^(```|~~~)/.test(t)) return true;
      if (/^(\$\$|\\\[)/.test(t)) return true;
      if (/^([-*_])\1{2,}$/.test(t)) return true;
      if (/^>/.test(t)) return true;
      if (/^(\s*)([-*+]|\d+\.)\s+/.test(line)) return true;
      return false;
    }

    while (i < lines.length) {
      const line = lines[i];
      const trimmed = line.trim();

      if (!trimmed) {
        i++;
        continue;
      }

      // Fenced code blocks
      const fenceMatch = trimmed.match(/^(```+|~~~+)(.*)$/);
      if (fenceMatch) {
        const fence = fenceMatch[1];
        const lang = fenceMatch[2].trim() || "text";
        const codeLines = [];
        i++;
        while (i < lines.length) {
          const closeMatch = lines[i].trim().match(/^(`{3,}|~{3,})\s*$/);
          if (
            closeMatch &&
            closeMatch[1][0] === fence[0] &&
            closeMatch[1].length >= fence.length
          ) {
            i++;
            break;
          }
          codeLines.push(lines[i]);
          i++;
        }
        codeBlockId++;
        const codeStr = escapeHtml(codeLines.join("\n"));
        html.push(
          `<div class="code-block-wrap" data-code-id="${codeBlockId}">` +
            `<div class="code-block-header"><span>${escapeHtml(lang)}</span>` +
            `<button type="button" class="copy-btn" data-copy-code="${codeBlockId}">Copy</button></div>` +
            `<pre><code>${codeStr}</code></pre></div>`
        );
        continue;
      }

      // Display math blocks $$...$$
      if (trimmed.startsWith("$$")) {
        if (trimmed.length > 4 && trimmed.endsWith("$$")) {
          html.push(`<div class="math-block">${escapeHtml(trimmed)}</div>`);
          i++;
          continue;
        }
        const mathLines = [trimmed];
        i++;
        while (i < lines.length) {
          mathLines.push(lines[i]);
          if (lines[i].trim().endsWith("$$")) {
            i++;
            break;
          }
          i++;
        }
        html.push(`<div class="math-block">${escapeHtml(mathLines.join("\n"))}</div>`);
        continue;
      }

      // Horizontal rule
      if (/^([-*_])(\s*\1){2,}$/.test(trimmed)) {
        html.push("<hr>");
        i++;
        continue;
      }

      // Headings
      const hMatch = trimmed.match(/^(#{1,4})\s+(.+)$/);
      if (hMatch) {
        const level = hMatch[1].length;
        const rawHeading = hMatch[2].trim();
        const plain = rawHeading.replace(/`([^`]+)`/g, "$1");
        const id = nextHeadingId(plain);
        if (level === 2 || level === 3) {
          headings.push({ level, id, text: plain.replace(/\*\*([^*]+)\*\*/g, "$1") });
        }
        html.push(`<h${level} id="${escapeHtml(id)}">${renderInline(rawHeading, currentDocPath, lang)}</h${level}>`);
        i++;
        continue;
      }

      // Blockquote
      if (trimmed.startsWith(">")) {
        const quoteLines = [];
        while (i < lines.length && lines[i].trim().startsWith(">")) {
          quoteLines.push(lines[i].trim().replace(/^>\s?/, ""));
          i++;
        }
        const inner = renderMarkdown(quoteLines.join("\n"), currentDocPath, lang).html;
        html.push(`<blockquote>${inner}</blockquote>`);
        continue;
      }

      // GFM Table
      if (
        line.includes("|") &&
        i + 1 < lines.length &&
        isTableDivider(lines[i + 1])
      ) {
        const headers = splitTableRow(line);
        const aligns = parseAlignments(lines[i + 1]);
        i += 2;
        const rows = [];
        while (i < lines.length && lines[i].trim() && lines[i].includes("|")) {
          rows.push(splitTableRow(lines[i]));
          i++;
        }
        let tHtml = '<div class="table-wrap"><table><thead><tr>';
        headers.forEach((cell, idx) => {
          const align = aligns[idx] || "left";
          tHtml += `<th style="text-align:${align}">${renderInline(cell, currentDocPath, lang)}</th>`;
        });
        tHtml += "</tr></thead><tbody>";
        rows.forEach((row) => {
          tHtml += "<tr>";
          headers.forEach((_, idx) => {
            const align = aligns[idx] || "left";
            const cell = row[idx] || "";
            tHtml += `<td style="text-align:${align}">${renderInline(cell, currentDocPath, lang)}</td>`;
          });
          tHtml += "</tr>";
        });
        tHtml += "</tbody></table></div>";
        html.push(tHtml);
        continue;
      }

      // Lists (unordered & ordered, supporting 1 level of nested items)
      const listMatch = line.match(/^(\s*)([-*+]|\d+\.)\s+(.+)$/);
      if (listMatch) {
        const isOrdered = /^\d+\./.test(listMatch[2]);
        const tag = isOrdered ? "ol" : "ul";
        const baseIndent = listMatch[1].length;
        const items = [];

        while (i < lines.length) {
          const cur = lines[i];
          const m = cur.match(/^(\s*)([-*+]|\d+\.)\s+(.+)$/);
          if (!m) break;
          const indent = m[1].length;
          if (indent > baseIndent + 1 && items.length > 0) {
            const subTag = /^\d+\./.test(m[2]) ? "ol" : "ul";
            const subItems = [];
            while (i < lines.length) {
              const sm = lines[i].match(/^(\s*)([-*+]|\d+\.)\s+(.+)$/);
              if (!sm || sm[1].length <= baseIndent) break;
              subItems.push(`<li>${renderInline(sm[3], currentDocPath, lang)}</li>`);
              i++;
            }
            items[items.length - 1] += `<${subTag}>${subItems.join("")}</${subTag}>`;
            continue;
          }
          let itemText = m[3];
          i++;
          while (
            i < lines.length &&
            lines[i].trim() &&
            !/^(\s*)([-*+]|\d+\.)\s+/.test(lines[i]) &&
            !isBlockBoundary(lines[i])
          ) {
            itemText += " " + lines[i].trim();
            i++;
          }
          items.push(`<li>${renderInline(itemText, currentDocPath, lang)}</li>`);
        }
        html.push(`<${tag}>${items.join("")}</${tag}>`);
        continue;
      }

      // Paragraph
      const pLines = [trimmed];
      i++;
      while (i < lines.length) {
        const nextLine = lines[i];
        if (!nextLine.trim() || isBlockBoundary(nextLine)) break;
        if (nextLine.includes("|") && i + 1 < lines.length && isTableDivider(lines[i + 1])) break;
        pLines.push(nextLine.trim());
        i++;
      }
      html.push(`<p>${renderInline(pLines.join(" "), currentDocPath, lang)}</p>`);
    }

    return { html: html.join("\n"), headings };
  }

  global.CourseMarkdown = {
    renderMarkdown,
    resolveMarkdownHref,
    normalizeRepoPath,
  };
})(window);
