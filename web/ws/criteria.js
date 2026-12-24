// Section 3: which criteria on the scorecard say something, and whether two interviewers see the same person.
import { links } from "../charts.js";
import { MIN_TWICE } from "../interview.js";

const PILL = { yes: "is-ok", against: "is-high", unsure: "is-medium", few: "pill-none" };
export const sorted = (A) => [...A.criteria()].sort((a, b) => (b.link ?? -9) - (a.link ?? -9));
export function says(A) {
  const { t } = A, rows = sorted(A), yes = rows.filter((r) => r.verdict === "yes").map((r) => A.label(r.name)), no = rows.filter((r) => r.verdict === "unsure" || r.verdict === "against").map((r) => A.label(r.name)), hires = Math.max(0, ...rows.map((r) => r.hires));
  if (!yes.length) return t("crNoneSure", { n: A.n(hires) });
  return [t(yes.length > 1 ? "crSayMany" : "crSay", { y: A.and(yes) }), no.length ? t("crNo", { n: A.and(no) }) : ""].filter(Boolean).join(" ");
}
export const level = (g) => (g.one >= 0.7 ? "good" : g.one >= 0.4 ? "fair" : "poor");
export function render(A) {
  const { t, esc, $ } = A, rows = sorted(A), f2 = (x) => A.n(x, 2), g = A.agree(), drawn = rows.filter((r) => r.lo !== null);
  $("view-criteria").innerHTML = `<h1 class="view-title">${esc(t("crTitle"))}</h1>${A.picker()}
  ${rows.length ? `<div class="s-card"><p class="say">${esc(says(A))}</p></div>
  <div class="s-card"><p class="s-sub">${esc(t("crHow"))}</p>${drawn.length ? links({ rows: drawn.map((r) => ({ label: A.label(r.name), value: r.link, lo: r.lo, hi: r.hi, sure: r.verdict === "yes", tip: t("crTip", { c: A.label(r.name), x: f2(r.link), a: f2(r.lo), b: f2(r.hi), h: A.n(r.hires) }) })), fmt: (x, d) => A.n(x, d), title: t("crTitle"), wide: true, esc }) : ""}
    <div class="s-table-wrap"><table class="s-table"><tr><th class="l"></th><th>${esc(t("linkL"))}</th><th>${esc(t("interval"))}</th><th>${esc(t("crMean"))}</th><th class="l off-phone"></th></tr>${rows.map((r) => `<tr>${A.named(esc(A.label(r.name)), A.pill(PILL[r.verdict], t(`c_${r.verdict}`)))}<td>${f2(r.link)}</td><td>${r.lo === null ? "–" : `${f2(r.lo)} – ${f2(r.hi)}`}</td><td>${f2(r.mean)}</td><td class="l off-phone">${A.pill(PILL[r.verdict], t(`c_${r.verdict}`))}</td></tr>`).join("")}</table></div>
    <p class="note">${esc(t("crNote"))}</p><p class="warn">${esc(t("crDont"))}</p></div>` : `<div class="s-card empty"><p>${esc(t("crEmpty"))}</p></div>`}
  <div class="s-card"><h2>${esc(t("agTitle"))}</h2>${g.one === null ? `<p class="s-sub">${esc(t("agNone", { m: MIN_TWICE, n: A.n(g.candidates) }))}</p>` : `<p class="s-sub">${esc(t(`ag_${level(g)}`))}</p>
    <div class="s-kpis is-odd">${[[t("agOne"), f2(g.one), t("agOneSub"), true], [t("agMean"), f2(g.mean), t("agMeanSub", { k: A.tidy(Math.round(g.k * 10) / 10, 1) })], [t("agApart"), f2(g.apart), t("agApartSub")]].map(([k, v, s, on]) => `<div class="s-kpi ${on ? "is-lead" : ""}"><div class="k">${esc(k)}</div><div class="v">${v}</div><small>${esc(s)}</small></div>`).join("")}</div>`}<p class="note">${esc(t("agNote"))}</p></div>`;
  A.wirePicker();
}
