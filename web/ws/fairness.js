// Section 4: who gets through the interview, and whether the same score means the same thing for everyone.
import { MIN_LINE } from "../interview.js";

const PASS = { gap: "is-high", watch: "is-medium", small: "pill-none", none: "is-ok", top: "pill-none", few: "pill-none" }, SAME = { alike: "is-ok", under: "is-high", over: "is-medium", slope: "is-medium", few: "pill-none" };
export const passWord = (A, r) => A.t(`w_${r.verdict}`), sameWord = (A, r) => A.t(`a_${r.verdict}`, { m: MIN_LINE });
export function says(A) {
  const { t } = A, name = (r) => A.group(r.column, r.group), bad = [...A.passing().filter((r) => ["gap", "watch"].includes(r.verdict)).map((r) => `${name(r)} (${t("paTitle").toLowerCase()}: ${A.n(r.ratio, 2)})`), ...A.alike().filter((r) => ["under", "over", "slope"].includes(r.verdict)).map((r) => `${name(r)} (${sameWord(A, r).toLowerCase()})`)];
  return bad.length ? t("faLook", { d: A.and(bad) }) : t("faOk");
}
export function render(A) {
  const { t, esc, $ } = A, pass = A.passing(), same = A.alike(), wide = (n, title) => `<tr><th class="l" colspan="${n}">${esc(title)}</th></tr>`;
  const by = (rows, n, one) => ["gender", "age"].filter((c) => rows.some((r) => r.column === c)).map((c) => wide(n, t(`c_${c}`)) + rows.filter((r) => r.column === c).map(one).join("")).join("");
  $("view-fairness").innerHTML = `<h1 class="view-title">${esc(t("faTitle"))}</h1>${pass.length || same.length ? `
  <div class="s-card"><p class="say">${esc(says(A))}</p></div>
  ${pass.length ? `<div class="s-card"><h2>${esc(t("paTitle"))}</h2><p class="s-sub">${esc(t("paSub"))} ${A.data().note.byHire ? esc(t("paHire")) : ""}</p><div class="s-table-wrap"><table class="s-table"><tr><th class="l">${esc(t("group"))}</th><th>${esc(t("seen"))}</th><th class="l">${esc(t("rate"))}</th><th>${esc(t("ratio"))}</th><th class="l off-phone"></th></tr>
    ${by(pass, 5, (r) => `<tr>${A.named(esc(A.group(r.column, r.group)), A.pill(PASS[r.verdict], passWord(A, r)))}<td>${A.n(r.seen)}</td><td class="l">${r.rate === null ? "–" : `<span class="rate"><i style="--w:${r.rate}"></i><b>${A.pct(r.rate)}</b></span>`}</td><td>${r.top ? "1" : A.n(r.ratio, 2)}</td><td class="l off-phone">${A.pill(PASS[r.verdict], passWord(A, r))}</td></tr>`)}</table></div></div>` : ""}
  ${same.length ? `<div class="s-card"><h2>${esc(t("alTitle"))}</h2><p class="s-sub">${esc(t("alSub"))}</p><div class="s-table-wrap"><table class="s-table"><tr><th class="l">${esc(t("group"))}</th><th class="l">${esc(t("alAgainst"))}</th><th>${esc(t("hiresL"))}</th><th>${esc(t("alGap"))}</th><th class="l off-phone"></th></tr>
    ${by(same, 5, (r) => `<tr>${A.named(esc(A.group(r.column, r.group)), A.pill(SAME[r.verdict], sameWord(A, r)))}<td class="l">${esc(A.group(r.column, r.against))}</td><td>${A.n(r.hires)}</td><td>${r.gap === null ? "–" : `${r.gap > 0.005 ? "+" : ""}${A.n(r.gap, 2)}`}</td><td class="l off-phone">${A.pill(SAME[r.verdict], sameWord(A, r))}</td></tr>`)}</table></div></div>` : ""}
  <div class="s-card"><p class="note">${esc(t("faNote"))}</p><div class="s-actions no-print"><a class="s-btn is-small" href="funnel/">${esc(t("funnelLink"))}</a><span class="s-why">${esc(t("faFunnel"))}</span></div></div>` : `<div class="s-card empty"><p>${esc(t("faEmpty"))}</p><button type="button" class="s-btn" data-go="data">${esc(t("vData"))}</button></div>`}`;
}
