// Do a company's own interviews pick the people who go on to do the job well? The arithmetic of the page: the twin of
// src/interview_check.py, function by function. tests/js/check_interview.mjs compares the two on every change.
//
// A candidate: { score, criteria: {name: mark}, method, hired, passed, result, ...columns to compare within }
export const Z95 = 1.959963984540054, Z80 = 0.8416212335729143;
export const MIN_HIRES = 10, MIN_GROUP = 10, SMALL_SHARE = 0.02, MIN_LINE = 30, MIN_TWICE = 20, LITTLE = 0.1, FOUR_FIFTHS = 0.8, ALPHA = 0.05;

const sum = (xs, f = (x) => x) => { let s = 0; for (let i = 0; i < xs.length; i++) s += f(xs[i], i); return s; };
export const mean = (xs) => sum(xs) / xs.length;
const given = (x) => x !== null && x !== undefined;
const byText = (a, b) => (a < b ? -1 : a > b ? 1 : 0);
const smallest = (xs, better) => xs.reduce((a, b) => (better(b, a) ? b : a));

export function erfc(x) {
  // to near machine precision: a series for small x, a continued fraction beyond
  const z = Math.abs(x);
  let r;
  if (z < 2.5) {
    let s = z, term = z, k = 0;
    while (Math.abs(term) > 1e-17 * Math.abs(s)) { k++; term *= (-z * z) / k; s += term / (2 * k + 1); }
    r = 1 - (2 / Math.sqrt(Math.PI)) * s;
  } else {
    let f = 0;
    for (let k = 60; k >= 1; k--) f = k / 2 / (z + f);
    r = Math.exp(-z * z) / Math.sqrt(Math.PI) / (z + f);
  }
  return x < 0 ? 2 - r : r;
}
const twoSided = (z) => erfc(Math.abs(z) / Math.SQRT2);

// ---- one correlation, and what range restriction hides of it ------------------------------------------------------
export function spread(xs, groups) {
  const seen = new Map();
  xs.forEach((x, i) => { const s = seen.get(groups[i]) || seen.set(groups[i], [0, 0]).get(groups[i]); s[0] += x; s[1]++; });
  return [xs.map((x, i) => { const s = seen.get(groups[i]); return x - s[0] / s[1]; }), xs.length - seen.size];
}
const sd = (dev, df) => (df > 0 ? Math.sqrt(sum(dev, (d) => d * d) / df) : 0);

export function correlation(a, b) {
  const saa = sum(a, (x) => x * x), sbb = sum(b, (x) => x * x);
  return saa <= 1e-12 || sbb <= 1e-12 ? null : Math.max(-1, Math.min(1, sum(a, (x, i) => x * b[i]) / Math.sqrt(saa * sbb)));
}
export function fisherInterval(r, df) {
  if (Math.abs(r) >= 1 || df < 3) return [-1, 1];
  const half = Z95 / Math.sqrt(df - 2);
  return [Math.tanh(Math.atanh(r) - half), Math.tanh(Math.atanh(r) + half)];
}
// Thorndike's Case II: the correlation among everyone interviewed, from the one among hires.
export const undo = (r, u) => (u === null || u >= 1 ? r : r / u / Math.sqrt(1 + r * r * (1 / (u * u) - 1)));
export const shrink = (big, u) => (u === null || u >= 1 ? big : (big * u) / Math.sqrt(1 + big * big * (u * u - 1)));
export const verdict = (lo, hi) => (hi < 0 ? "against" : lo > 0 ? "yes" : hi < LITTLE ? "no" : "unsure");

export function validity(people, within = null, value = "score") {
  const pool = people.filter((p) => given(p[value])), hires = pool.filter((p) => p.hired && given(p.result));
  const out = { scored: pool.length, hires: hires.length, naive: null, u: null, link: null, lo: null, hi: null, p: null, zbar: null, verdict: "few" };
  if (hires.length < MIN_HIRES) return out;
  const group = (rows) => rows.map((p) => (within ? String(p[within] || "") : ""));
  const [s, df] = spread(hires.map((p) => p[value]), group(hires)), [y] = spread(hires.map((p) => p.result), group(hires));
  const r = df >= MIN_HIRES - 1 ? correlation(s, y) : null;
  if (r === null) return { ...out, verdict: df < MIN_HIRES - 1 ? "few" : "flat" };
  const [lo, hi] = fisherInterval(r, df), [everyone, dfAll] = spread(pool.map((p) => p[value]), group(pool));
  if (pool.length - hires.length >= MIN_HIRES) {
    const all = sd(everyone, dfAll);
    out.u = sd(s, df) / all;
    out.zbar = (mean(hires.map((p) => p[value])) - mean(pool.map((p) => p[value]))) / all;
  }
  Object.assign(out, { naive: r, link: undo(r, out.u), lo: undo(lo, out.u), hi: undo(hi, out.u), p: Math.abs(r) < 1 ? twoSided(Math.atanh(r) * Math.sqrt(df - 2)) : 0 });
  out.verdict = verdict(out.lo, out.hi);
  return out;
}
export function difference(a, b) {
  if (a.link === null || b.link === null) return null;
  const d = a.link - b.link;
  return { link: d, lo: d - Math.sqrt((a.link - a.lo) ** 2 + (b.hi - b.link) ** 2), hi: d + Math.sqrt((a.hi - a.link) ** 2 + (b.link - b.lo) ** 2) };
}
export function holm(ps) {
  const adj = new Array(ps.length).fill(0);
  let running = 0;
  ps.map((_, i) => i).sort((a, b) => ps[a] - ps[b] || a - b).forEach((i, rank) => { running = Math.max(running, Math.min(1, (ps.length - rank) * ps[i])); adj[i] = running; });
  return adj;
}

// ---- the criteria on the scorecard ----------------------------------------------------------------------------------
// Each against the result among everyone interviewed, with the correction for having hired on the whole score (Case III).
export function criteria(people, names) {
  const dev = (rows, f) => spread(rows.map(f), rows.map(() => ""))[0];
  const rows = names.map((name) => {
    const have = people.filter((p) => given(p.score) && given(p.criteria[name])), hires = have.filter((p) => p.hired && given(p.result)), n = hires.length;
    const row = { name, scored: have.length, hires: n, link: null, lo: null, hi: null, p: null, mean: have.length ? mean(have.map((p) => p.criteria[name])) : null, p_adjusted: null, verdict: "few" };
    if (n < MIN_HIRES) return row;
    const x = dev(hires, (p) => p.criteria[name]), z = dev(hires, (p) => p.score), y = dev(hires, (p) => p.result), m = (a, b) => sum(a, (v, i) => v * b[i]) / a.length;
    const xz = m(x, z), yz = m(y, z), zz = m(z, z), xy = m(x, y), xx = m(x, x), yy = m(y, y);
    if (Math.min(zz, xx, yy) <= 1e-12) return row;
    const all = dev(have, (p) => p.score), pool = have.length - n >= MIN_HIRES ? m(all, all) : zz, k = Math.max(0, pool / zz - 1) / zz;
    const cov = xy + k * xz * yz, size = Math.sqrt((xx + k * xz * xz) * (yy + k * yz * yz)), slope = k > 0 ? (-2 * k) / zz - 1 / (zz * zz) : 0;
    const pull = x.map((a, i) => a * y[i] - xy + k * (yz * (a * z[i] - xz) + xz * (y[i] * z[i] - yz)) + slope * xz * yz * (z[i] * z[i] - zz));
    const se = Math.sqrt(sum(pull, (v) => v * v) / (n - 3) / n);
    row.link = cov / size;
    if (se > 0) Object.assign(row, { lo: Math.max(-1, (cov - Z95 * se) / size), hi: Math.min(1, (cov + Z95 * se) / size), p: twoSided(cov / se) });
    return row;
  });
  const tested = rows.filter((r) => r.p !== null);
  holm(tested.map((r) => r.p)).forEach((p, i) => { const r = tested[i]; r.p_adjusted = p; r.verdict = p >= ALPHA ? "unsure" : r.link > 0 ? "yes" : "against"; });
  return rows;
}
// Two interviewers, one candidate: how alike are their scores? cards: [{ candidate, score }]
export function agreement(cards) {
  const seen = new Map();
  for (const c of cards) if (given(c.score)) (seen.get(c.candidate) || seen.set(c.candidate, []).get(c.candidate)).push(c.score);
  const many = [...seen.values()].filter((v) => v.length > 1), out = { candidates: many.length, one: null, mean: null, apart: null, k: null };
  if (many.length < MIN_TWICE) return out;
  const n = many.length, total = sum(many, (v) => v.length), grand = sum(many, (v) => sum(v)) / total;
  const between = sum(many, (v) => v.length * (mean(v) - grand) ** 2) / (n - 1), inside = sum(many, (v) => sum(v, (x) => (x - mean(v)) ** 2)) / (total - n);
  const k = (total - sum(many, (v) => v.length ** 2) / total) / (n - 1);
  if (between + (k - 1) * inside <= 0) return out;
  const one = Math.max(0, (between - inside) / (between + (k - 1) * inside)), gaps = many.flatMap((v) => v.flatMap((a, i) => v.slice(i + 1).map((b) => Math.abs(a - b))));
  return { ...out, one, mean: (k * one) / (1 + (k - 1) * one), apart: mean(gaps), k };
}

// ---- out of ten people hired ----------------------------------------------------------------------------------------
export function wilson(k, n) {
  const p = k / n, z2 = Z95 * Z95, centre = (p + z2 / (2 * n)) / (1 + z2 / n), half = (Z95 * Math.sqrt((p * (1 - p)) / n + z2 / (4 * n * n))) / (1 + z2 / n);
  return [centre - half, centre + half];
}
export function goodFrom(results) {
  const values = [...new Set(results)].sort((a, b) => a - b).slice(1);
  if (!values.length) return null;
  const off = new Map(values.map((v) => [v, Math.abs(results.filter((r) => r >= v).length / results.length - 0.5)]));
  return smallest(values, (a, b) => off.get(a) < off.get(b) || (off.get(a) === off.get(b) && a > b));
}
export function thirds(people, good) {
  const hires = people.filter((p) => p.hired && given(p.result) && given(p.score)).sort((a, b) => a.score - b.score), n = hires.length;
  if (n < MIN_HIRES) return [];
  const a = hires[Math.floor(n / 3)].score, b = hires[Math.floor((2 * n) / 3)].score;
  let parts = [["low", hires.filter((p) => p.score < a)], ["middle", hires.filter((p) => a <= p.score && p.score < b)], ["high", hires.filter((p) => p.score >= b)]].filter(([, v]) => v.length);
  if (parts.length < 2) return [];
  if (parts.length === 2) parts = [["low", parts[0][1]], ["high", parts[1][1]]];
  return parts.map(([part, v]) => { const g = v.filter((p) => p.result >= good).length, [lo, hi] = wilson(g, v.length); return { part, from: v[0].score, to: v.at(-1).score, hires: v.length, good: g, share: g / v.length, lo, hi }; });
}

// ---- alike for everyone ---------------------------------------------------------------------------------------------
const LOG = [0];
const logFactorial = (n) => { while (LOG.length <= n) LOG.push(LOG.at(-1) + Math.log(LOG.length)); return LOG[n]; };
export function fisher(k1, n1, k2, n2) {
  const k = k1 + k2, n = n1 + n2, f = logFactorial, base = f(k) + f(n - k) + f(n1) + f(n2) - f(n);
  const p = (x) => Math.exp(base - f(x) - f(k - x) - f(n1 - x) - f(n2 - k + x)), seen = p(k1);
  let s = 0;
  for (let x = Math.max(0, k - n2); x <= Math.min(k, n1); x++) { const q = p(x); if (q <= seen * (1 + 1e-7)) s += q; }
  return Math.min(1, s);
}
// Who gets through the interview, group by group, each against the group that passes most often.
export function passing(people, columns) {
  const out = [];
  for (const col of columns) {
    const seen = new Map();
    for (const p of people) if (given(p[col]) && p[col] !== "" && given(p.passed)) (seen.get(String(p[col])) || seen.set(String(p[col]), []).get(String(p[col]))).push(p.passed ? 1 : 0);
    const big = [...seen.keys()].filter((g) => seen.get(g).length >= MIN_GROUP).sort(byText);
    if (!big.length || seen.size < 2) continue;
    const all = sum([...seen.values()], (v) => v.length), sizeable = big.filter((g) => seen.get(g).length >= SMALL_SHARE * all);
    const top = smallest(sizeable.length ? sizeable : big, (a, b) => mean(seen.get(a)) > mean(seen.get(b))), w = seen.get(top), best = mean(w);
    for (const g of [...seen.keys()].sort(byText)) {
      const v = seen.get(g), few = !big.includes(g), rate = mean(v);
      out.push({ column: col, group: g, seen: v.length, passed: sum(v), rate: few ? null : rate, top: g === top, ratio: few || best === 0 ? null : rate / best, p: few || g === top ? null : fisher(sum(v), v.length, sum(w), w.length), p_adjusted: null });
    }
  }
  const tested = out.filter((r) => r.p !== null);
  holm(tested.map((r) => r.p)).forEach((p, i) => { tested[i].p_adjusted = p; });
  for (const r of out) {
    const low = r.ratio !== null && r.ratio < FOUR_FIFTHS, sure = r.p_adjusted !== null && r.p_adjusted < ALPHA;
    r.verdict = r.rate === null ? "few" : r.top ? "top" : low && sure ? "gap" : low ? "watch" : sure ? "small" : "none";
  }
  return out;
}
export function solve(a, b) {
  const n = b.length, m = a.map((row, i) => [...row, ...b.map((_, j) => (i === j ? 1 : 0))]);
  for (let c = 0; c < n; c++) {
    let p = c;
    for (let i = c + 1; i < n; i++) if (Math.abs(m[i][c]) > Math.abs(m[p][c])) p = i;
    if (Math.abs(m[p][c]) < 1e-12) return null;
    [m[c], m[p]] = [m[p], m[c]];
    const d = m[c][c];
    m[c] = m[c].map((x) => x / d);
    for (let i = 0; i < n; i++) if (i !== c) { const f = m[i][c]; m[i] = m[i].map((x, j) => x - f * m[c][j]); }
  }
  const inv = m.map((row) => row.slice(n));
  return [inv.map((row) => sum(row, (x, j) => x * b[j])), inv];
}
function regress(columns, y) {
  const n = y.length, k = columns.length, dot = (a, b) => sum(a, (x, i) => x * b[i]), s = solve(columns.map((a) => columns.map((b) => dot(a, b))), columns.map((a) => dot(a, y)));
  if (!s) return null;
  const [beta, inv] = s, s2 = sum(y, (v, i) => (v - sum(beta, (b, j) => b * columns[j][i])) ** 2) / (n - k);
  return [beta, inv.map((row, i) => Math.sqrt(Math.max(0, s2 * row[i])))];
}
// Cleary's question: at the same score, does one group turn out better or worse than the largest one?
export function alike(people, columns) {
  const by = new Map(), all = people.filter((p) => p.hired && given(p.result) && given(p.score));
  for (const p of all) (by.get(p.method || "") || by.set(p.method || "", []).get(p.method || "")).push(p.score);
  const scale = new Map([...by].map(([m, v]) => { const [dev, df] = spread(v, v.map(() => "")); return [m, [mean(v), sd(dev, df)]]; }));
  const hires = all.filter((p) => scale.get(p.method || "")[1] > 0).map((p) => { const [c, s] = scale.get(p.method || ""); return [p, (p.score - c) / s]; });
  const out = [];
  for (const col of columns) {
    const seen = new Map();
    for (const [p, z] of hires) if (given(p[col]) && p[col] !== "") (seen.get(String(p[col])) || seen.set(String(p[col]), []).get(String(p[col]))).push([z, p.result]);
    if (seen.size < 2) continue;
    const names = [...seen.keys()].sort(byText), main = smallest(names, (a, b) => seen.get(a).length > seen.get(b).length);
    for (const g of names) {
      if (g === main) continue;
      const row = { column: col, group: g, against: main, hires: seen.get(g).length, gap: null, p_gap: null, slope: null, p_slope: null };
      out.push(row);
      if (Math.min(seen.get(g).length, seen.get(main).length) < MIN_LINE) continue;
      const both = [...seen.get(g).map((v) => [...v, 1]), ...seen.get(main).map((v) => [...v, 0])], [z, y, d] = [0, 1, 2].map((i) => both.map((b) => b[i])), one = both.map(() => 1);
      const flat = regress([one, z, d], y), bent = regress([one, z, d, z.map((v, i) => v * d[i])], y);
      if (flat && bent && flat[1][2] > 0 && bent[1][3] > 0) Object.assign(row, { gap: flat[0][2], p_gap: twoSided(flat[0][2] / flat[1][2]), slope: bent[0][3], p_slope: twoSided(bent[0][3] / bent[1][3]) });
    }
  }
  const tests = out.flatMap((r) => ["p_gap", "p_slope"].filter((k) => r[k] !== null).map((k) => [r, k])), sure = new Map(out.map((r) => [r, {}]));
  holm(tests.map(([r, k]) => r[k])).forEach((p, i) => { sure.get(tests[i][0])[tests[i][1]] = p < ALPHA; });
  for (const r of out) { const s = sure.get(r); r.verdict = r.p_gap === null ? "few" : s.p_gap ? (r.gap > 0 ? "under" : "over") : s.p_slope ? "slope" : "alike"; }
  return out;
}

// ---- what it is worth, and how many hires it takes ----------------------------------------------------------------
export function worth(v, pay, low, high, hours, hourly, interviews) {
  if (v.link === null || !v.zbar || v.zbar <= 0 || !(pay > 0)) return null;
  const at = (link, share) => link * v.zbar * share * pay, middle = (low + high) / 2, cost = interviews * hours * hourly, even = (share) => cost / (v.zbar * share * pay);
  return { value: at(v.link, middle), lo: at(v.lo, v.lo > 0 ? low : high), hi: at(v.hi, high), cost, even: even(middle), even_low: even(high), even_high: even(low) };
}
export const needed = (link, u) => Math.ceil(((Z95 + Z80) / Math.atanh(shrink(link, u))) ** 2 + 3);
export const neededTwo = (a, b, u) => Math.ceil(2 * ((Z95 + Z80) / (Math.atanh(shrink(a, u)) - Math.atanh(shrink(b, u)))) ** 2 + 3);
// 1 if the person was still here a year after joining, 0 if they left sooner, null if a year has not passed: recent hires
// do not count even when they have left, or more people would seem to leave than do. Dates as "2026-12-31".
export function stayed(start, left, until, days = 365) {
  const on = (s) => Date.parse(`${s}T00:00:00Z`) / 864e5;
  if (!start || (left && on(left) < on(start)) || on(until) - on(start) < days) return null;
  return left && on(left) - on(start) < days ? 0 : 1;
}
