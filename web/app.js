// The page: what the person loaded and decided, kept in one object, and the seven sections that show it. The arithmetic is
// in interview.js, checked against its Python twin, and the reading of the files in read.js. Nothing here talks to a server.
import { createI18n } from "./design/i18n.js";
import { download } from "./design/table.js";
import * as I from "./interview.js";
import { WITHIN, ratingWords, read } from "./read.js";
import { TEXT } from "./text.js";
import * as wf from "./workfile.js";
import * as data from "./ws/data.js";
import * as answer from "./ws/answer.js";
import * as criteria from "./ws/criteria.js";
import * as fairness from "./ws/fairness.js";
import * as value from "./ws/value.js";
import * as guide from "./ws/guide.js";
import * as documents from "./ws/documents.js";

const VIEWS = { data, answer, criteria, fairness, value, guide, documents };
const i18n = createI18n(TEXT, "en"), t = i18n.t, $ = (id) => document.getElementById(id);
const esc = (s) => String(s ?? "").replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[c]);

// cards, results: { name, headers, rows }. roles: which column is which. use: the criteria. good: where a good result starts.
const fresh = () => ({ company: "", sample: false, cards: null, results: null, fromShelf: false, roles: { cards: {}, results: {} }, use: [], words: {}, best1: false,
  outcome: "rating", until: "", good: null, method: null, value: { pay: 35000, low: 0.2, high: 0.4, hours: 2, hourly: 40 }, pace: null, kit: { role: "", picks: ["solving", "knowledge", "others", "care"], own: [] } });
const A = { i18n, t, $, esc, download, fresh, I, S: fresh(), view: "data" };

// ---- words and figures ------------------------------------------------------------------------------------------
const zero = (x, d) => (Math.abs(x) < 0.5 * 10 ** -d ? 0 : x);
A.n = (x, d = 0) => (x == null ? "–" : i18n.number(zero(x, d), d).replace("-", "−"));
A.tidy = (x, d = 2) => A.n(x, [...Array(d + 1).keys()].find((k) => Math.abs(x * 10 ** k - Math.round(x * 10 ** k)) < 1e-6) ?? d);   // 4, 3.5, 3.33
A.pct = (x, d = 0) => (x == null ? "–" : i18n.percent(zero(x, d + 2), d).replace(/ /g, "\u00a0"));
A.money = (x) => { const v = Number(x.toPrecision(2)); return i18n.money(v === 0 ? 0 : v, 0).replace(/ /g, "\u00a0"); };
A.date = (iso) => new Date(`${iso}T00:00:00Z`).toLocaleDateString(i18n.lang === "it" ? "it-IT" : "en-GB", { day: "numeric", month: "short", year: "numeric", timeZone: "UTC" });
A.today = () => new Date().toISOString().slice(0, 10);
A.and = (xs) => new Intl.ListFormat(i18n.lang === "it" ? "it" : "en-GB").format(xs);
// A name as the file has it, without underscores; the age bands and the sample's own words follow the language.
const BANDS = { "Under 30": "n_young", "30-49": "n_middle", "50+": "n_older" };
const SAMPLE = { Structured: "n_structured", Unstructured: "n_unstructured", problem_solving: "n_solving", role_knowledge: "n_knowledge", working_with_others: "n_others", communication: "n_communication", motivation: "n_motivation" };
A.label = (s) => {
  if (BANDS[s]) return t(BANDS[s]);
  if (A.S.sample && SAMPLE[s]) return t(SAMPLE[s]);
  const v = String(s).replace(/_/g, " ").trim();
  return v.charAt(0).toUpperCase() + v.slice(1);
};
// A result as the person wrote it: the word if ratings are words, the figure without the sign turned for "1 is best".
A.rating = (x) => { const v = Math.abs(x), w = Object.entries(A.S.words).find(([, n]) => n !== "" && Number(n) === v); return w ? `“${w[0]}”` : A.tidy(v); };
A.fail = (text) => { const m = $("error"); m.textContent = text || ""; m.className = `s-msg is-error${text ? " is-shown" : ""}`; if (text) m.scrollIntoView({ block: "center" }); };
// The verdict of a row: in its last column, and under the name on a phone, where the last column is out of sight.
A.named = (name, pill) => `<td class="l">${name}<span class="on-phone">${pill}</span></td>`;
A.pill = (kind, text) => `<span class="s-pill ${kind}">${esc(text)}</span>`;

// ---- the figures, computed once until something changes -----------------------------------------------------------
let memo = new Map();
A.once = (key, make) => { if (!memo.has(key)) memo.set(key, make()); return memo.get(key); };
A.rm = () => (A.S.results ? A.S.roles.results : A.S.roles.cards);
A.words = () => A.once("words", () => ratingWords((A.S.results || A.S.cards).rows, A.rm().rating));
A.data = () => A.once("data", () => read(A.S));
const judged = (rows) => rows.filter((p) => p.hired && p.score !== null && p.result !== null);
A.methods = () => A.once("methods", () => {
  const seen = new Map();
  for (const p of A.data().people) if (p.method) { const s = seen.get(p.method) || seen.set(p.method, { name: p.method, people: 0, hires: 0 }).get(p.method); s.people++; if (p.hired && p.score !== null && p.result !== null) s.hires++; }
  return [...seen.values()].sort((a, b) => b.hires - a.hires || a.name.localeCompare(b.name));
});
// The type of interview on screen: the one with most hires until the person chooses. "" means all together.
A.method = () => { const m = A.methods(); return m.length < 2 ? "" : A.S.method !== null && (A.S.method === "" || m.some((x) => x.name === A.S.method)) ? A.S.method : m[0].name; };
A.pool = (m = A.method()) => A.once(`pool ${m}`, () => (m ? A.data().people.filter((p) => p.method === m) : A.data().people));
A.valid = (m = A.method()) => A.once(`valid ${m}`, () => I.validity(A.pool(m)));
A.within = (c) => A.once(`within ${c} ${A.method()}`, () => (new Set(A.pool().map((p) => p[c]).filter(Boolean)).size > 1 ? I.validity(A.pool(), c) : null));
A.columns = () => WITHIN;
// The same question on the other result, when the file has both.
A.other = () => A.once(`other ${A.method()}`, () => { const k = A.S.outcome === "stay" ? "rating" : "stay", rows = A.pool().map((p) => ({ ...p, result: p[k] })); return judged(rows).length ? { key: k, v: I.validity(rows) } : null; });
A.byRating = () => A.once(`rated ${A.method()}`, () => I.validity(A.pool().map((p) => ({ ...p, result: p.rating }))));
A.good = () => A.once("good", () => (A.S.outcome === "stay" ? 1 : A.S.good ?? I.goodFrom(judged(A.data().people).map((p) => p.result))));
A.thirds = () => A.once(`thirds ${A.method()}`, () => (A.good() === null ? [] : I.thirds(A.pool(), A.good())));
A.criteria = () => A.once(`criteria ${A.method()}`, () => I.criteria(A.pool(), A.data().names).filter((r) => r.scored));
A.agree = () => A.once(`agree ${A.method()}`, () => I.agreement(A.data().cards.filter((c) => !A.method() || c.method === A.method())));
const GROUPS = ["gender", "age"];
A.passing = () => A.once("passing", () => I.passing(A.data().people, GROUPS));
A.alike = () => A.once("alike", () => I.alike(A.data().people, GROUPS));
A.group = (col, g) => (col === "gender" ? t(g) : A.label(g));
// Hires in the last twelve months the file covers; without dates, the person fills it in.
A.pace = () => A.S.pace ?? A.once("pace", () => {
  const xs = A.data().people.filter((p) => p.hired && p.start).map((p) => p.start), last = xs.reduce((a, b) => (a > b ? a : b), "");
  const from = last ? new Date(Date.parse(`${last}T00:00:00Z`) - 365 * 864e5).toISOString().slice(0, 10) : "";
  return xs.filter((x) => x > from).length || Math.max(1, A.data().people.filter((p) => p.hired).length);
});
A.perHire = () => { const p = A.pool().filter((x) => x.score !== null); return p.length / Math.max(1, p.filter((x) => x.hired).length); };
A.worth = () => A.once(`worth ${A.method()}`, () => { const V = A.S.value; return I.worth(A.byRating(), V.pay, Math.min(V.low, V.high), Math.max(V.low, V.high), V.hours, V.hourly, A.perHire()); });
A.picker = () => (A.methods().length < 2 ? "" : `<div class="use"><label for="use-${A.view}">${esc(t("which"))}</label><select class="s-select" id="use-${A.view}">${[...A.methods().map((m) => [m.name, `${A.label(m.name)} · ${t("hiresN", { n: A.n(m.hires) })}`]), ["", t("everyone")]].map(([v, l]) => `<option value="${esc(v)}" ${v === A.method() ? "selected" : ""}>${esc(l)}</option>`).join("")}</select></div>`);
A.wirePicker = () => $(`use-${A.view}`)?.addEventListener("change", (e) => { A.S.method = e.target.value; A.touched(); A.render(); $(`use-${A.view}`).focus(); });

// ---- what the page shows ------------------------------------------------------------------------------------------
let dirty = false, fileName = "";
A.ready = () => Boolean(A.S.cards) && A.once("ready", () => A.data().people.some((p) => p.score !== null) && A.data().people.some((p) => p.hired && p.result !== null));
A.changed = () => { memo = new Map(); dirty = true; chrome(); };
A.touched = () => { dirty = true; chrome(); };
A.render = () => { VIEWS[A.view].render(A); chrome(); };
const open = (v) => v === "data" || v === "guide" || A.ready();          // building an interview needs no file
function chrome() {
  document.querySelectorAll("#line button").forEach((b) => {
    b.disabled = !open(b.dataset.v);
    if (b.dataset.v === A.view) b.setAttribute("aria-current", "page"); else b.removeAttribute("aria-current");
  });
  document.querySelectorAll("[data-view]").forEach((v) => { v.hidden = v.dataset.view !== A.view; });
  const any = Boolean(A.S.cards || A.S.results || dirty);
  $("save").disabled = $("clear").disabled = !any;
  $("save-state").textContent = !any || A.S.sample ? "" : dirty ? t("unsaved") : fileName ? t("saved") : "";
  document.title = A.S.company ? `${A.S.company} · ${t("docTitle")}` : t("docTitle");
}
A.go = (view, push = true) => {
  if (!VIEWS[view] || !open(view)) view = "data";
  A.view = view;
  A.render();
  if (push) { history.pushState({ view }, "", `#${view}`); scrollTo({ top: 0 }); }
  document.querySelector(`#line [data-v="${view}"]`).scrollIntoView({ block: "nearest", inline: "center" });
};
document.addEventListener("click", (e) => { const b = e.target.closest?.("[data-go]"); if (b) A.go(b.dataset.go); });
document.querySelectorAll("#line button").forEach((b) => b.addEventListener("click", () => A.go(b.dataset.v)));
addEventListener("popstate", () => A.go(location.hash.slice(1) || "data", false));
$("company").addEventListener("input", (e) => { A.S.company = e.target.value.trim(); A.touched(); });

// a small label beside the pointer, for the charts
const tip = $("tip");
document.addEventListener("pointermove", (e) => {
  const at = e.target.closest?.("[data-tip]");
  tip.hidden = !at;
  if (!at) return;
  tip.textContent = at.dataset.tip;
  const r = tip.getBoundingClientRect();
  tip.style.left = `${Math.min(innerWidth - r.width - 8, e.clientX + 14)}px`;
  tip.style.top = `${e.clientY + 20 + r.height > innerHeight ? e.clientY - r.height - 12 : e.clientY + 20}px`;
});

// ---- the working file ---------------------------------------------------------------------------------------------
const dialog = $("dialog");
let onPassword = null;
function ask(title, text, twice, action) {
  $("dialog-title").textContent = $("dialog-ok").textContent = title;
  $("dialog-text").textContent = text;
  $("twice").hidden = $("password-help").hidden = !twice;
  $("password").value = $("password-2").value = "";
  $("password").autocomplete = twice ? "new-password" : "current-password";
  $("dialog-error").className = "s-msg is-error";
  onPassword = action;
  dialog.showModal();
}
$("dialog-cancel").addEventListener("click", () => dialog.close());
$("dialog-form").addEventListener("submit", async (e) => {
  e.preventDefault();
  $("dialog-ok").disabled = true;
  try { await onPassword($("password").value); dialog.close(); } catch (err) {
    $("dialog-error").textContent = { short: t("eShort"), different: t("eDifferent"), format: t("e_format"), version: t("e_version"), password: t("e_password") }[err.message] || err.message;
    $("dialog-error").className = "s-msg is-error is-shown";
  } finally { $("dialog-ok").disabled = false; }
});
$("save").addEventListener("click", () => ask(t("lSaveT"), t("lSaveP"), true, async (pw) => {
  if (pw.length < wf.MIN_PASSWORD) throw new Error("short");
  if (pw !== $("password-2").value) throw new Error("different");
  fileName = `${t("fileName")}_${A.today()}.interview`;
  download(await wf.lock({ state: A.S }, pw), fileName, "application/json");
  dirty = false;
  chrome();
}));
$("open").addEventListener("click", () => $("file-work").click());
$("file-work").addEventListener("change", async (e) => {
  const f = e.target.files[0];
  e.target.value = "";
  if (!f) return;
  const text = await f.text();
  ask(t("lOpenT"), t("lOpenP"), false, async (pw) => {
    const { state } = await wf.unlock(text, pw);
    A.S = { ...fresh(), ...state };
    fileName = f.name;
    A.fail("");
    A.changed();
    dirty = false;
    $("company").value = A.S.company;
    A.go(A.ready() ? "answer" : "data");
  });
});
A.reset = () => { A.S = { ...fresh(), company: A.S.sample ? "" : A.S.company, kit: A.S.kit }; $("company").value = A.S.company; fileName = ""; memo = new Map(); };
$("clear").addEventListener("click", () => {
  if (!confirm(t("clearAsk"))) return;
  A.S = fresh(); $("company").value = ""; fileName = ""; memo = new Map();
  A.fail(""); dirty = false;
  A.go("data");
});
addEventListener("beforeunload", (e) => { if (dirty && !A.S.sample) e.preventDefault(); });

// ---- start --------------------------------------------------------------------------------------------------------
i18n.apply();
i18n.onChange(() => A.render());
matchMedia("(max-width: 599px)").addEventListener("change", () => A.render());
data.start(A);
document.querySelectorAll("[data-wait]").forEach((b) => { b.disabled = false; });
A.go(location.hash.slice(1) || "data", false);
if (location.protocol === "https:" && "serviceWorker" in navigator) navigator.serviceWorker.register("sw.js").catch(() => {});
