// Section 2: does the score say who will do well, how strongly, and does the answer hold.
import { crowd, links, ten } from "../charts.js";
import { MIN_HIRES } from "../interview.js";

export const PILL = { yes: "is-ok", no: "is-high", against: "is-high", unsure: "is-medium", few: "pill-none", flat: "pill-none" };
export const headline = (A, v = A.valid()) => A.t(A.S.outcome === "stay" && ["yes", "no", "against"].includes(v.verdict) ? `v_${v.verdict}_stay` : `v_${v.verdict}`);
export function sentence(A, v = A.valid()) {
  const { t } = A, f = { x: A.n(v.link, 2), a: A.n(v.lo, 2), b: A.n(v.hi, 2), n: A.n(v.hires), m: MIN_HIRES };
  if (v.link === null) return v.verdict === "few" ? t("say_few", f) : "";
  if (v.verdict === "unsure") return t("say_unsure", f);
  return [t("say_yes", f), v.verdict === "yes" && A.S.outcome === "rating" ? t(v.link >= 0.35 ? "strong" : v.link >= 0.22 ? "fair" : "weak") : ""].filter(Boolean).join(" ");
}
// The two types of interview with most hires, the stronger first.
export function versus(A) {
  const both = A.methods().map((m) => ({ name: m.name, v: A.valid(m.name) })).filter((m) => m.v.link !== null).slice(0, 2);
  if (both.length < 2) return null;
  const [a, b] = both.sort((p, q) => q.v.link - p.v.link), d = A.I.difference(a.v, b.v);
  return { a: a.name, b: b.name, sure: d.lo > 0, text: A.t(d.lo > 0 ? "diffYes" : "diffNo", { a: A.label(a.name), b: A.label(b.name), x: A.n(d.link, 2), l: A.n(d.lo, 2), h: A.n(d.hi, 2) }) };
}
export const goodNote = (A) => (A.S.outcome === "stay" ? A.t("tenStay") : A.t("tenGood", { g: A.rating(A.good()) }));
export function holds(A) {
  const { t } = A, rows = [[t("hold_all"), A.valid()], ...A.columns().map((c) => [t(`hold_${c}`), A.within(c)]).filter(([, v]) => v)];
  if (A.other() && !["flat", "few"].includes(A.other().v.verdict)) rows.push([t("hold_other", { o: t(A.other().key === "stay" ? "oStay" : "oRating").toLowerCase() }), A.other().v]);
  return rows;
}
function bins(A) {
  const people = A.pool().filter((p) => p.score !== null), scores = people.map((p) => p.score), lo = Math.min(...scores), hi = Math.max(...scores), kinds = new Set(scores).size;
  const even = kinds <= 12 && scores.every((s) => Number.isInteger(s)) && hi - lo < 13, k = even ? hi - lo + 1 : 18, from = even ? lo - 0.5 : lo, w = even ? 1 : (hi - lo) / k || 1;
  const out = Array.from({ length: k }, (_, i) => ({ from: from + i * w, to: from + (i + 1) * w, all: 0, hired: 0 }));
  for (const p of people) { const b = out[Math.min(k - 1, Math.floor((p.score - from) / w + 1e-9))]; b.all++; if (p.hired) b.hired++; }
  return out.map((b) => ({ ...b, tip: A.t("whyTip", { s: even ? A.n(b.from + 0.5) : `${A.n(b.from, 1)}–${A.n(b.to, 1)}`, a: A.n(b.all), h: A.n(b.hired) }) }));
}
export function render(A) {
  const { t, esc, $ } = A, v = A.valid(), f2 = (x) => A.n(x, 2), third = A.thirds(), vs = versus(A);
  const rows = (A.methods().length > 1 ? A.methods().map((m) => [A.label(m.name), A.valid(m.name)]) : [[t("everyone"), v]]).filter(([, x]) => x.link !== null).slice(0, 8);
  const kpi = [[t("kLink"), f2(v.link), v.link === null ? "" : v.u === null ? t("kLinkOnly") : t("kLinkSub", { a: f2(v.lo), b: f2(v.hi) }), true], [t("kNaive"), f2(v.naive), t("kNaiveSub")], [t("kHires"), A.n(v.hires), t("kHiresSub", { n: A.n(v.scored) })], [t("kKept"), A.pct(v.u), t("kKeptSub")]];
  $("view-answer").innerHTML = `<h1 class="view-title">${esc(t("anTitle"))}</h1>${A.picker()}
  <div class="s-card answer"><p class="verdict">${esc(headline(A, v))}</p><p class="say">${esc(sentence(A, v))}</p></div>
  <div class="s-kpis">${kpi.map(([k, x, s, on]) => `<div class="s-kpi ${on ? "is-lead" : ""}"><div class="k">${esc(k)}</div><div class="v">${esc(x)}</div><small>${esc(s)}</small></div>`).join("")}</div>
  <div class="split"><div class="s-card"><h2>${esc(t("tenTitle"))}</h2>${third.length ? `<p class="s-sub">${esc(t("tenSub"))}</p>${ten({ rows: [...third].reverse().map((p, i) => ({ label: t(`ten_${p.part}`), sub: `${A.n(p.from, 1)}–${A.n(p.to, 1)}`, share: p.share, lead: !i, tip: t("tenTip", { p: t(`ten_${p.part}`), a: A.n(p.from, 1), b: A.n(p.to, 1), g: A.n(p.good), n: A.n(p.hires), l: A.pct(p.lo), h: A.pct(p.hi) }) })), pct: (x) => A.pct(x), title: t("tenTitle"), esc })}<p class="note">${esc(goodNote(A))}</p>` : `<p class="s-sub">${esc(t(v.hires < MIN_HIRES ? "v_few" : "tenNone"))}</p>`}</div>
    <div class="s-card"><h2>${esc(t("whyTitle"))}</h2>${v.scored > v.hires + MIN_HIRES ? `<p class="s-sub">${esc(t("whySub"))}</p><div class="legend"><span><i style="background:var(--main)"></i>${esc(t("whyHired"))}</span><span><i style="background:var(--soft-2)"></i>${esc(t("whyOther"))}</span></div>${crowd({ bins: bins(A), fmt: (x) => A.n(x), title: t("whyTitle"), xName: t("axScore"), yName: t("axCount"), esc })}` : `<p class="s-sub">${esc(t("whyNo"))}</p>`}</div></div>
  ${rows.length ? `<div class="s-card"><h2>${esc(t("linkTitle"))}</h2><p class="s-sub">${esc(t("linkSub"))}</p>
    ${links({ rows: rows.map(([label, x]) => ({ label, value: x.link, lo: x.lo, hi: x.hi, naive: x.naive, sure: x.verdict === "yes", tip: t("linkTip", { m: label, x: f2(x.link), a: f2(x.lo), b: f2(x.hi), n: f2(x.naive), h: A.n(x.hires) }) })), refs: A.S.outcome === "rating" ? [{ at: 0.19, label: t("refU"), long: t("refUl") }, { at: 0.42, label: t("refS"), long: t("refSl") }] : [], fmt: (x, d) => A.n(x, d), title: t("linkTitle"), wide: true, esc })}
    ${vs ? `<p class="warn">${esc(vs.text)} ${esc(t("diffCare"))}</p>` : ""}${A.S.outcome === "rating" ? `<p class="note">${esc(t("refNote"))}</p>` : ""}</div>` : ""}
  ${v.link === null ? "" : `<div class="s-card"><h2>${esc(t("holdTitle"))}</h2><p class="s-sub">${esc(t("holdSub"))}</p><div class="s-table-wrap"><table class="s-table"><tr><th class="l"></th><th>${esc(t("linkL"))}</th><th>${esc(t("interval"))}</th><th>${esc(t("hiresL"))}</th><th class="l off-phone"></th></tr>${holds(A).map(([l, x], i) => `<tr>${A.named(i ? esc(l) : `<b>${esc(l)}</b>`, A.pill(PILL[x.verdict], t(`p_${x.verdict}`)))}<td>${f2(x.link)}</td><td>${x.link === null ? "–" : `${f2(x.lo)} – ${f2(x.hi)}`}</td><td>${A.n(x.hires)}</td><td class="l off-phone">${A.pill(PILL[x.verdict], t(`p_${x.verdict}`))}</td></tr>`).join("")}</table></div><p class="note">${esc(t("holdNote"))}</p></div>`}`;
  A.wirePicker();
}
