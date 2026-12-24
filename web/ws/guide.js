// Section 6: how many hires an answer takes, and the next interview built from the criteria chosen.
import { LIBRARY, chosen, guide, sheet } from "../kit.js";
import { writeDocx, toHtml } from "../docx.js";
import { writeXlsx } from "../design/xlsx.js";

const DOCX = "application/vnd.openxmlformats-officedocument.wordprocessingml.document", XLSX = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet";
let open = false;
const lang = (A) => A.i18n.lang, base = (A) => [A.t("kiFile"), A.S.kit.role].filter(Boolean).join("_").normalize("NFD").replace(/[^\w-]+/g, "-").toLowerCase();
export const saveGuide = (A) => A.download(writeDocx(guide(A.S.kit, lang(A)), { title: A.t("dGuide"), lang: lang(A) === "it" ? "it-IT" : "en-GB" }), `${base(A)}.docx`, DOCX);
export function render(A) {
  const { t, esc, $ } = A, K = A.S.kit, v = A.ready() ? A.valid() : null, u = v?.u ?? 0.7, have = v?.hires || 0, pace = () => (A.ready() ? A.pace() : A.S.pace || 20), n = chosen(K, lang(A)).length;
  const when = (need) => { const y = (need - have) / Math.max(1, pace()); return y <= 0 ? t("nhNow") : y < 1 ? t("nhYear") : t("nhYears", { n: A.n(Math.ceil(y)) }); };
  const table = () => `<tr><th class="l">${esc(t("nhLink"))}</th><th>${esc(t("nhNeed"))}</th><th>${esc(t("nhWhen"))}</th></tr>${[[0.42, "nh_42"], [0.3, "nh_30"], [0.19, "nh_19"]].map(([r, k]) => { const need = A.I.needed(r, u); return `<tr><td class="l">${esc(t(k))}</td><td><b>${A.n(need)}</b></td><td>${esc(when(need))}</td></tr>`; }).join("")}`;
  $("view-guide").innerHTML = `<h1 class="view-title">${esc(t("guTitle"))}</h1>
  <div class="s-card"><h2>${esc(t("kiTitle"))}</h2><p class="s-sub">${esc(t("kiSub"))}</p>
    <div class="s-field" style="max-width:420px"><label for="k-role">${esc(t("kiRole"))}</label><input id="k-role" value="${esc(K.role)}" placeholder="${esc(t("kiRolePh"))}" maxlength="80"></div>
    <div class="picks">${LIBRARY.map((c) => `<label class="pick"><input type="checkbox" id="k-${c.key}" data-pick="${c.key}" ${K.picks.includes(c.key) ? "checked" : ""}><span>${esc(c[lang(A)][0])}<small>${esc(c[lang(A)][1])}</small></span></label>`).join("")}${K.own.map((o, i) => `<label class="pick"><input type="checkbox" id="k-own-${i}" data-own="${i}" checked><span>${esc(o)}</span></label>`).join("")}</div>
    <form class="row" id="k-form"><div class="s-field"><label for="k-own">${esc(t("kiOwn"))}</label><input id="k-own" placeholder="${esc(t("kiOwnPh"))}" maxlength="60"></div><button class="s-btn">${esc(t("add"))}</button></form>
    <p class="${n < 3 || n > 6 ? "warn" : "note"}" role="status">${esc(t("kiN", { n }))}${n < 3 ? `. ${esc(t("kiFew"))}` : n > 6 ? `. ${esc(t("kiMany"))}` : ""}</p>
    <div class="s-actions"><button type="button" class="s-btn is-primary" id="k-word" ${n ? "" : "disabled"}>${esc(t("kiWord"))}</button><button type="button" class="s-btn" id="k-excel" ${n ? "" : "disabled"}>${esc(t("kiExcel"))}</button><button type="button" class="s-btn" id="k-read" aria-expanded="${open}" ${n ? "" : "disabled"}>${esc(t("kiPreview"))}</button></div>
    <div class="sheet" id="k-sheet" ${open && n ? "" : "hidden"}>${open && n ? toHtml(guide(K, lang(A))) : ""}</div></div>
  <div class="split"><div class="s-card"><h2>${esc(t("rulesTitle"))}</h2><ol class="rules">${[1, 2, 3, 4, 5].map((i) => `<li>${esc(t(`rule${i}`))}</li>`).join("")}</ol></div>
  <div class="s-card"><h2>${esc(t("nhTitle"))}</h2><p class="s-sub">${esc(t("nhSub"))}</p><div class="s-field" style="max-width:220px"><label for="k-pace">${esc(t("nhPace"))}</label><input type="number" id="k-pace" min="1" step="1" value="${pace()}"></div>
    <div class="s-table-wrap"><table class="s-table" id="k-table">${table()}</table></div>
    <p class="note">${esc(t("nhTwo", { n: A.n(A.I.neededTwo(0.42, 0.19, u)) }))} ${v?.u == null ? esc(t("nhGuess")) : ""}</p></div></div>`;
  const again = (id) => { A.touched(); render(A); $(id)?.focus(); };
  // typing draws only what follows from it, so the field keeps the cursor and the next click is not lost
  $("k-role").addEventListener("input", (e) => { K.role = e.target.value.trim(); A.touched(); if (open && n) $("k-sheet").innerHTML = toHtml(guide(K, lang(A))); });
  $("view-guide").querySelectorAll("[data-pick]").forEach((s) => s.addEventListener("change", () => { K.picks = s.checked ? [...K.picks, s.dataset.pick] : K.picks.filter((p) => p !== s.dataset.pick); again(s.id); }));
  $("view-guide").querySelectorAll("[data-own]").forEach((s) => s.addEventListener("change", () => { K.own.splice(Number(s.dataset.own), 1); again("k-own"); }));
  $("k-form").addEventListener("submit", (e) => { e.preventDefault(); const x = $("k-own").value.trim(); if (x && !K.own.includes(x)) K.own.push(x); again("k-own"); });
  $("k-pace").addEventListener("input", (e) => { A.S.pace = Math.round(Number(e.target.value)) || null; A.touched(); $("k-table").innerHTML = table(); });
  $("k-word").addEventListener("click", () => saveGuide(A));
  $("k-excel").addEventListener("click", () => A.download(writeXlsx(sheet(K, lang(A))), `${base(A)}.xlsx`, XLSX));
  $("k-read").addEventListener("click", () => { open = !open; render(A); $("k-read").focus(); });
}
