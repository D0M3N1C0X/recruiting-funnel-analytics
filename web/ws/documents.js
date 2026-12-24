// Section 7: the note for management, the workbook and the guide. No document names a candidate or an interviewer.
import { writeXlsx } from "../design/xlsx.js";
import { writeDocx, toHtml } from "../docx.js";
import { goodNote, headline, holds, sentence, versus } from "./answer.js";
import { level, says as criteriaSay, sorted } from "./criteria.js";
import { passWord, sameWord, says as fairSay } from "./fairness.js";
import { saveGuide } from "./guide.js";

let open = false;
const DOCX = "application/vnd.openxmlformats-officedocument.wordprocessingml.document", XLSX = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet";
export function advice(A) {
  const { t } = A, v = A.valid(), vs = versus(A), weak = sorted(A).filter((r) => ["unsure", "against"].includes(r.verdict)), some = A.criteria().some((r) => r.verdict === "yes"), g = A.agree(), out = [];
  out.push(v.verdict === "yes" ? t("nx_yes") : v.verdict === "unsure" ? t("nx_unsure", { n: A.n(Math.max(20, A.I.needed(0.3, v.u) - v.hires)) }) : ["no", "against"].includes(v.verdict) ? t("nx_no") : t("nx_few"));
  if (vs?.sure) out.push(t("nx_method", { a: A.label(vs.a), b: A.label(vs.b) }));
  if (some && weak.length) out.push(t("nx_criteria", { d: A.and(weak.map((r) => A.label(r.name))) }));
  if (g.one !== null && level(g) !== "good") out.push(t("nx_agree"));
  if (v.u === null) out.push(t("nx_keep"));
  return out;
}
export function note(A) {
  const { t, S } = A, v = A.valid(), w = A.worth(), f2 = (x) => A.n(x, 2), span = (r) => (r.lo === null ? "–" : `${f2(r.lo)} – ${f2(r.hi)}`), out = [{ h1: t("nTitle") }, { small: [S.company && `${S.company}.`, t("nDraft", { d: A.date(A.today()) }), A.method() && `${t("which")}: ${A.label(A.method())}.`].filter(Boolean).join(" ") }];
  out.push({ h2: t("nAnswer") }, { p: `**${headline(A)}** ${sentence(A)}` }, { p: t("nBase", { a: A.n(v.scored), b: A.n(v.hires) }) });
  if (A.thirds().length) out.push({ table: [[t("tenTitle"), t("hiresL"), t("nGood"), t("interval")], ...[...A.thirds()].reverse().map((p) => [t(`ten_${p.part}`), A.n(p.hires), A.pct(p.share), `${A.pct(p.lo)} – ${A.pct(p.hi)}`])] }, { small: goodNote(A) });
  if (versus(A)) out.push({ p: `${versus(A).text} ${t("diffCare")}` });
  if (A.criteria().length) out.push({ h2: t("nCriteria") }, { p: criteriaSay(A) }, { table: [["", t("linkL"), t("interval"), ""], ...sorted(A).map((r) => [A.label(r.name), f2(r.link), span(r), t(`c_${r.verdict}`)])] });
  if (A.agree().one !== null) out.push({ p: `${t("agOne")}: ${f2(A.agree().one)}. ${t(`ag_${level(A.agree())}`)}` });
  if (A.passing().length || A.alike().length) out.push({ h2: t("nFair") }, { p: `${fairSay(A)} ${t("faNote")}` });
  if (w) out.push({ h2: t("nWorth") }, { p: t("nWorthP", { x: A.money(w.value), a: A.money(w.lo), b: A.money(w.hi), c: A.money(w.cost) }) });
  out.push({ h2: t("nNext") }, ...advice(A).map((li) => ({ li })), { h2: t("nLimits") }, { li: t("nl1") }, { li: t("nl2") }, ...(S.outcome === "rating" ? [{ li: t("nl3") }] : []), { li: t("nl4") });
  if (v.u === null && v.link !== null) out.push({ li: t("whyNo") });
  if (w) out.push({ li: t("nl5") });
  return out;
}
export function workbook(A) {
  const { t } = A, r4 = (x) => (x == null ? null : Math.round(x * 1e4) / 1e4), w = A.worth(), V = A.S.value, head = [t("linkL"), t("low"), t("high"), t("kNaive"), t("kKept"), t("hiresL"), t("people"), ""];
  const line = (l, v) => [l, r4(v.link), r4(v.lo), r4(v.hi), r4(v.naive), r4(v.u), v.hires, v.scored, t(`p_${v.verdict}`)], out = [{ name: t("x_answer"), widths: [44, 12, 12, 12, 24, 30, 12, 12, 18], rows: [["", ...head], ...holds(A).map(([l, v]) => line(l, v)), ...(A.methods().length > 1 ? A.methods().map((m) => line(`${t("which")}: ${A.label(m.name)}`, A.valid(m.name))) : [])] }];
  if (A.thirds().length) out.push({ name: t("x_thirds"), widths: [20, 12, 12, 12, 14, 12, 12, 12], rows: [["", t("axScore"), "", t("hiresL"), t("nGood"), "%", t("low"), t("high")], ...A.thirds().map((p) => [t(`ten_${p.part}`), r4(p.from), r4(p.to), p.hires, p.good, r4(p.share), r4(p.lo), r4(p.hi)])] });
  if (A.criteria().length) out.push({ name: t("x_criteria"), widths: [32, 12, 12, 12, 14, 12, 20], rows: [["", t("linkL"), t("low"), t("high"), t("crMean"), t("hiresL"), ""], ...sorted(A).map((r) => [A.label(r.name), r4(r.link), r4(r.lo), r4(r.hi), r4(r.mean), r.hires, t(`c_${r.verdict}`)])] });
  const g = A.agree();
  if (g.one !== null) out.push({ name: t("x_agree"), widths: [44, 12], rows: [["", ""], [t("agOne"), r4(g.one)], [t("agMean"), r4(g.mean)], [t("agApart"), r4(g.apart)], [t("people"), g.candidates]] });
  if (A.passing().length) out.push({ name: t("x_passing"), widths: [16, 20, 14, 12, 12, 18], rows: [["", t("group"), t("seen"), t("rate"), t("ratio"), ""], ...A.passing().map((r) => [t(`c_${r.column}`), A.group(r.column, r.group), r.seen, r4(r.rate), r.top ? 1 : r4(r.ratio), passWord(A, r)])] });
  if (A.alike().length) out.push({ name: t("x_alike"), widths: [16, 20, 20, 12, 28, 34], rows: [["", t("group"), t("alAgainst"), t("hiresL"), t("alGap"), ""], ...A.alike().map((r) => [t(`c_${r.column}`), A.group(r.column, r.group), A.group(r.column, r.against), r.hires, r4(r.gap), sameWord(A, r)])] });
  if (w) out.push({ name: t("x_value"), widths: [52, 14, 14, 14], rows: [["", t("x_input"), "", ""], [t("iPay"), V.pay], [t("iLow"), V.low], [t("iHigh"), V.high], [t("iHours"), V.hours], [t("iHourly"), V.hourly], [t("iYear"), A.pace()], [t("kWorth"), Math.round(w.value), Math.round(w.lo), Math.round(w.hi)], [t("kCost"), Math.round(w.cost)], [t("kEven"), r4(w.even), r4(w.even_low), r4(w.even_high)]] });
  return out;
}
export function render(A) {
  const { t, esc, $ } = A, base = `${t("fileName")}_${A.today()}`;
  const box = (k, buttons) => `<div class="doc"><h3>${esc(t(k))}</h3><p>${esc(t(`${k}Sub`))}</p><div class="s-actions">${buttons.map(([id, label]) => `<button type="button" class="s-btn is-small" id="${id}">${esc(t(label))}</button>`).join("")}</div></div>`;
  $("view-documents").innerHTML = `<h1 class="view-title">${esc(t("doTitle"))}</h1>${A.picker()}<div class="s-card"><p class="s-sub">${esc(t("doSub"))}</p>
    <div class="docs">${box("dNote", [["d-read", "read"], ["d-word", "word"]])}${box("dExcel", [["d-excel", "download"]])}${box("dGuide", [["d-guide", "word"]])}${box("dPrint", [["d-print", "print"]])}</div>
    <div class="sheet" id="sheet" ${open ? "" : "hidden"}>${open ? toHtml(note(A)) : ""}</div></div>`;
  A.wirePicker();
  $("d-read").setAttribute("aria-expanded", String(open));
  $("d-read").addEventListener("click", () => { open = !open; render(A); $("d-read").focus(); if (open) $("sheet").scrollIntoView({ block: "start" }); });
  $("d-word").addEventListener("click", () => A.download(writeDocx(note(A), { title: t("nTitle"), lang: A.i18n.lang === "it" ? "it-IT" : "en-GB" }), `${base}.docx`, DOCX));
  $("d-excel").addEventListener("click", () => A.download(writeXlsx(workbook(A)), `${base}.xlsx`, XLSX));
  $("d-guide").addEventListener("click", () => saveGuide(A));
  $("d-print").addEventListener("click", () => { A.go("answer"); setTimeout(() => print(), 60); });
}
