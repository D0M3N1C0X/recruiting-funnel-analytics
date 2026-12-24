// The page's charts, drawn as SVG from the figures on screen. Every value is also in words or in a table on the same page.
const r1 = (x) => Math.round(x * 10) / 10, small = () => innerWidth < 600;
const svg = (W, H, title, esc, body, cls = "") => `<svg class="chart ${cls}" viewBox="0 0 ${W} ${H}" role="img" aria-label="${esc(title)}">${body}</svg>`;
const text = (x, y, s, cls = "", at = "start") => `<text x="${r1(x)}" y="${r1(y)}" text-anchor="${at}" ${cls ? `class="${cls}"` : ""}>${s}</text>`;

// Links with their margins. rows: { label, value, lo, hi, naive, tip, sure }; refs: [{ at, label, long }]
export function links({ rows, refs = [], fmt, title, wide, esc }) {
  const over = small(), W = over ? 340 : wide ? 1040 : 640, h = over ? 58 : 46, lab = over ? 14 : 190, top = refs.length ? 30 : 8, H = top + rows.length * h + 28, end = H - 26, right = over ? 14 : 60;
  const lo = Math.min(0, Math.floor(Math.min(...rows.flatMap((r) => [r.lo, r.naive ?? 0])) * 10 - 0.01) / 10), hi = Math.min(1, Math.max(0.5, Math.ceil(Math.max(...rows.map((r) => r.hi)) * 10 + 0.01) / 10));
  const x = (v) => lab + ((Math.min(hi, Math.max(lo, v)) - lo) / (hi - lo)) * (W - lab - right), step = hi - lo > (over ? 0.6 : 1.1) ? 2 : 1, ticks = [];
  for (let k = Math.round(lo * 10); k <= Math.round(hi * 10); k++) if (k % step === 0) ticks.push(k / 10);
  return svg(W, H, title, esc, ticks.map((v) => `<line x1="${r1(x(v))}" x2="${r1(x(v))}" y1="${top}" y2="${end}" stroke="var(--${v === 0 ? "ink-2" : "line-soft"})" ${v === 0 ? 'stroke-width="1.5"' : ""}/>${text(x(v), end + 17, esc(fmt(v, 1)), "", "middle")}`).join("")
    + refs.map((r) => `<line x1="${r1(x(r.at))}" x2="${r1(x(r.at))}" y1="${top - 6}" y2="${end}" stroke="var(--ink-2)" stroke-width="1.5" stroke-dasharray="3 5"/>${text(x(r.at), 16, esc(over ? r.label : r.long), "", "middle")}`).join("")
    + rows.map((r, i) => {
      const y = top + i * h + (over ? 38 : h / 2), c = r.sure ? "var(--main)" : "var(--quiet)";
      return `${text(0, over ? y - 16 : y + 5, esc(r.label), "lab")}${over ? text(W, y - 16, esc(fmt(r.value, 2)), "lab", "end") : text(W, y + 5, esc(fmt(r.value, 2)), "lab", "end")}<rect x="${r1(x(r.lo))}" y="${y - 6}" width="${r1(Math.max(3, x(r.hi) - x(r.lo)))}" height="12" rx="6" fill="var(--${r.sure ? "band" : "line"})"/>
      ${r.naive == null || Math.abs(r.naive - r.value) < 1e-9 ? "" : `<line x1="${r1(x(r.naive))}" x2="${r1(x(r.value))}" y1="${y}" y2="${y}" stroke="${c}" stroke-width="2.5"/><circle cx="${r1(x(r.naive))}" cy="${y}" r="5.5" fill="var(--surface)" stroke="${c}" stroke-width="2.5"/>`}
      <circle cx="${r1(x(r.value))}" cy="${y}" r="8.5" fill="${c}" stroke="var(--surface)" stroke-width="2"/><rect data-tip="${esc(r.tip)}" x="0" y="${r1(y - h / 2)}" width="${W}" height="${h}" fill="transparent"/>`;
    }).join(""));
}

// Ten people per row, filled up to the share that turned out well. rows: { label, sub, share, tip, lead }
export function ten({ rows, pct, title, esc }) {
  const over = small(), W = over ? 340 : 640, h = over ? 92 : 78, lab = over ? 0 : 168, right = over ? 0 : 78, step = (W - lab - right) / 10, H = rows.length * h + 4, k = over ? 1 : 1.12;
  const body = (cx, y) => `<circle cx="${r1(cx)}" cy="${r1(y - 13 * k)}" r="${r1(6.6 * k)}"/><path d="M${r1(cx - 11 * k)} ${r1(y + 15 * k)}v-${r1(8 * k)}a${r1(11 * k)} ${r1(11 * k)} 0 0 1 ${r1(22 * k)} 0v${r1(8 * k)}z"/>`;
  return svg(W, H, title, esc, `<defs>${rows.map((r, i) => `<clipPath id="ten-${i}"><rect x="${r1(lab + Math.floor(r.share * 10) * step)}" y="0" width="${r1(step / 2 - 11 * k + (r.share * 10 - Math.floor(r.share * 10)) * 22 * k)}" height="${H}"/></clipPath>`).join("")}</defs>` + rows.map((r, i) => {
    const y = i * h + (over ? 58 : h / 2 + 2), full = Math.floor(r.share * 10 + 1e-9), c = r.lead ? "var(--main)" : "var(--soft)", at = (j) => lab + (j + 0.5) * step, all = [...Array(10).keys()];
    return `${text(0, over ? y - 38 : y - 2, esc(r.label), "lab big")}${over ? text(152, y - 38, esc(r.sub)) : text(0, y + 17, esc(r.sub))}${text(W, over ? y - 36 : y + 9, esc(pct(r.share)), "lab huge", "end")}<g fill="var(--line)">${all.slice(full).map((j) => body(at(j), y)).join("")}</g><g fill="${c}">${all.slice(0, full).map((j) => body(at(j), y)).join("")}${full < 10 ? `<g clip-path="url(#ten-${i})">${body(at(full), y)}</g>` : ""}</g><rect data-tip="${esc(r.tip)}" x="0" y="${i * h}" width="${W}" height="${h}" fill="transparent"/>`;
  }).join(""));
}

// Everyone interviewed by score, with the hired part in colour. bins: { from, to, all, hired, tip }
export function crowd({ bins, fmt, title, xName, yName, esc }) {
  const over = small(), W = over ? 340 : 640, H = over ? 230 : 262, L = 46, B = 44, top = Math.max(...bins.map((b) => b.all)), lo = bins[0].from, hi = bins.at(-1).to;
  const raw = top / 4, mag = 10 ** Math.floor(Math.log10(Math.max(1, raw))), unit = Math.max(1, [1, 2, 5, 10].map((m) => m * mag).find((m) => m >= raw)), x = (v) => L + ((v - lo) / (hi - lo)) * (W - L - 8), y = (v) => 10 + (1 - v / (top * 1.04)) * (H - 10 - B), ticks = [];
  for (let v = 0; v <= top; v += unit) ticks.push(v);
  const marks = []; for (let v = Math.ceil(lo - 1e-9), s = Math.max(1, Math.ceil((hi - lo) / (over ? 6 : 10))); v <= hi + 1e-9; v += s) marks.push(v);
  return svg(W, H, title, esc, ticks.map((v) => `<line x1="${L}" x2="${W - 8}" y1="${r1(y(v))}" y2="${r1(y(v))}" stroke="var(--line-soft)"/>${text(L - 7, y(v) + 4, esc(fmt(v)), "", "end")}`).join("")
    + bins.map((b) => { const a = x(b.from) + 1, w = Math.max(1.5, x(b.to) - x(b.from) - 2), h1 = y(0) - y(b.hired), h2 = y(0) - y(b.all); return `<rect x="${r1(a)}" y="${r1(y(b.all))}" width="${r1(w)}" height="${r1(Math.max(0, h2 - h1 - (h1 > 0 ? 1.5 : 0)))}" fill="var(--soft-2)" rx="1.5"/><rect x="${r1(a)}" y="${r1(y(b.hired))}" width="${r1(w)}" height="${r1(h1)}" fill="var(--main)" rx="1.5"/><rect data-tip="${esc(b.tip)}" x="${r1(x(b.from))}" y="10" width="${r1(x(b.to) - x(b.from))}" height="${H - B - 10}" fill="transparent"/>`; }).join("")
    + marks.map((v) => text(x(v), H - B + 17, esc(fmt(v)), "", "middle")).join("") + text((L + W) / 2, H - 6, esc(xName), "", "middle") + `<text transform="translate(12 ${r1((H - B) / 2 + 6)}) rotate(-90)" text-anchor="middle">${esc(yName)}</text>`);
}

// What an interview is worth against what it costs, on one line of money.
export function money({ lo, value, hi, cost, costLabel, fmt, title, esc }) {
  const W = small() ? 340 : 1040, H = 132, a = Math.min(0, lo), b = Math.max(hi, cost) * 1.06, x = (v) => 14 + ((v - a) / (b - a)) * (W - 28), y = 62;
  const keep = (v, s) => Math.min(W - s.length * 4.2, Math.max(s.length * 4.2, x(v))), clash = Math.abs(x(lo) - x(0)) < 50;
  return svg(W, H, title, esc, `<line x1="${r1(x(a))}" x2="${r1(x(b))}" y1="${y}" y2="${y}" stroke="var(--line)" stroke-width="2"/><line x1="${r1(x(0))}" x2="${r1(x(0))}" y1="${y - 18}" y2="${y + 18}" stroke="var(--ink-2)" stroke-width="1.5"/>${clash ? "" : text(keep(0, fmt(0)), y + 36, esc(fmt(0)), "", "middle")}
    <rect x="${r1(x(lo))}" y="${y - 9}" width="${r1(Math.max(4, x(hi) - x(lo)))}" height="18" rx="9" fill="var(--band)"/><circle cx="${r1(x(value))}" cy="${y}" r="11" fill="var(--main)" stroke="var(--surface)" stroke-width="2.5"/>${text(keep(value, fmt(value)), y - 24, esc(fmt(value)), "lab big", "middle")}${text(keep(lo, fmt(lo)), y + 36, esc(fmt(lo)), "", "middle")}${text(keep(hi, fmt(hi)), y + 36, esc(fmt(hi)), "", "middle")}
    <line x1="${r1(x(cost))}" x2="${r1(x(cost))}" y1="${y - 14}" y2="${y + 50}" stroke="var(--other)" stroke-width="3"/>${text(keep(cost, costLabel), y + 66, esc(costLabel), "lab", x(cost) < W / 2 ? "start" : "end")}`);
}
