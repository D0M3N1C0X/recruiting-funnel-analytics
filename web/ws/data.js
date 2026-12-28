// Section 1: the files, the columns, the criteria, what a good result is, and what the check found.
import { normalise, readTable } from "../design/table.js";
import { MIN_HIRES } from "../interview.js";
import { CARD_FIELDS, RESULT_FIELDS, findCriteria, guessColumns, lastDay, mark } from "../read.js";
import { view } from "../shelf/shelf.js";
import { shelfStrip } from "../shelf/strip.js";

const KNOWN = { cards: CARD_FIELDS, results: RESULT_FIELDS }, OUTCOMES = ["rating", "start", "left"];
const PERSONAL = /^(nome|cognome|name|surname|first_name|last_name|full_name|candidate_name|nome_candidato|nome_e_cognome|cognome_e_nome|email|e_mail|indirizzo_email|email_address|mail|telefono|cellulare|phone|imie|nazwisko|vorname|nachname|nombre|apellidos?|codice_fiscale|pesel|data_di_nascita|date_of_birth)$/;
const $ = (id) => document.getElementById(id);
let A, strip;

// After new files or new columns: which result is there to look at, and until which day it is known.
function settle() {
  const S = A.S, m = A.rm();
  if (!S.cards && !S.results) return;
  S.until ||= m.start ? lastDay(S) : "";
  S.good = null;
  if (S.outcome === "rating" && !m.rating && m.start) S.outcome = "stay";
  if (S.outcome === "stay" && !m.start) S.outcome = "rating";
}
function put(kind, f, roles) {
  const S = A.S;
  S[kind] = f; S.roles[kind] = roles; S.until = ""; S.words = {};
  if (kind === "cards") { S.use = findCriteria(f, roles); S.method = null; S.pace = null; } else S.fromShelf = false;
  settle();
}
export async function load(kind, file, quiet) {
  const { t } = A;
  try {
    const table = await readTable(file, { fields: KNOWN[kind], loose: true });
    if (!table.rows.length) throw new Error(t("eEmpty"));
    if (!quiet && A.S.sample) A.reset();
    put(kind, { name: file.name, headers: table.headers, rows: table.rows }, guessColumns(table, KNOWN[kind]));
    A.fail("");
    A.changed();
    if (!quiet) A.render();
    return true;
  } catch (e) { A.fail(t("eFile", { f: file.name, e: e.message })); return false; }
}
async function sample() {
  A.reset();
  try {
    for (const [k, n] of [["cards", "sample_interview_cards.csv"], ["results", "sample_hire_results.csv"]]) {
      const r = await fetch(n);
      if (!r.ok) throw new Error(`${n} ${r.status}`);
      if (!(await load(k, new File([await r.blob()], n.replace("sample_", "")), true))) return;
    }
  } catch (e) { return A.fail(A.t("eFile", { f: A.t("sampleBtn"), e: e.message })); }
  A.S.sample = true;
  $("company").value = A.S.company = "Velatura";
  A.changed(); A.go("answer");
}
// The staff list kept on this device for all the HR tools: only the code, the two dates and a rating, if one was kept.
function shelf() {
  strip = shelfStrip({ at: $("shelf"), i18n: A.i18n,
    current: () => (A.S.fromShelf ? { table: A.S.results, name: A.S.results.name, company: A.S.company, mapping: {}, sample: false, answers: {} } : null),
    use: (list) => {
      const v = view(list, { keys: ["employee_id", "hire_date", "exit_date"], gone: true }), id = v.mapping.employee_id;
      if (!id || v.table.rows.every((r) => /^#\d+$/.test(String(r[id] ?? "")))) { A.fail(A.t("shelfNoId")); return false; }
      if (A.S.sample) A.reset();
      const roles = { employee_id: id, start: v.mapping.hire_date || "", left: v.mapping.exit_date || "", rating: guessColumns({ headers: v.table.headers }, RESULT_FIELDS).rating || "" };
      const headers = Object.values(roles).filter(Boolean);
      put("results", { name: v.name, headers, rows: v.table.rows.map((r) => Object.fromEntries(headers.map((h) => [h, r[h]]))) }, roles);
      A.S.fromShelf = true;
      if (roles.start && list.answers.snapshot) A.S.until = list.answers.snapshot;
      if (!A.S.company && v.company) $("company").value = A.S.company = v.company;
      A.fail(""); A.changed(); A.render();
    } });
}
export function start(app) {
  A = app;
  for (const kind of ["cards", "results"]) {
    const drop = $(`drop-${kind}`), input = $(`file-${kind}`);
    input.addEventListener("change", (e) => { const f = e.target.files[0]; e.target.value = ""; if (f) load(kind, f); });
    drop.addEventListener("dragover", (e) => { e.preventDefault(); drop.classList.add("is-over"); });
    drop.addEventListener("dragleave", () => drop.classList.remove("is-over"));
    drop.addEventListener("drop", (e) => { e.preventDefault(); drop.classList.remove("is-over"); if (e.dataTransfer.files[0]) load(kind, e.dataTransfer.files[0]); });
  }
  $("sample").addEventListener("click", sample);
  shelf();
}

// ---- the check ------------------------------------------------------------------------------------------------------
export function check() {
  const { S, t } = A, d = A.data(), n = d.note, out = [], add = (level, text) => out.push({ level, text }), num = (x) => A.n(x);
  const hires = d.people.filter((p) => p.hired), both = hires.filter((p) => p.score !== null && p.result !== null), scored = d.people.some((p) => p.score !== null);
  const unset = S.outcome === "rating" && A.words().some((w) => !Number.isFinite(parseFloat(S.words[w])));
  if (!scored) add("stop", t("k_noscore"));
  if (unset) add("stop", t("k_words"));
  else if (S.results && !n.joined) add("stop", t("k_nojoin"));
  else if (!hires.some((p) => p.result !== null)) add("stop", S.outcome === "stay" && S.until ? t("k_nostay", { d: A.date(S.until) }) : t("k_noresult"));
  else if (both.length < 40) add("look", t("k_few", { n: num(both.length), m: MIN_HIRES }));
  if (scored && hires.length && d.people.filter((p) => !p.hired && p.score !== null).length < MIN_HIRES) add("look", t("k_only"));
  if (S.outcome === "rating" && !S.best1 && A.ready() && A.valid().verdict === "against") add("look", t("k_against"));
  if (n.joined && n.unmatched) add("look", t("k_unmatched", { n: num(n.unmatched) }));
  if (S.outcome === "rating" && n.left_unrated) add("look", t("k_unrated", { n: num(n.left_unrated) }));
  if (n.unread && !unset) add("look", t("k_unread", { n: num(n.unread) }));
  if (n.unscored_hires && scored) add("look", t("k_unscored", { n: num(n.unscored_hires) }));
  if (n.unknown.size) add("look", t("k_unknown", { d: [...n.unknown.keys()].slice(0, 5).join(", ") }));
  if (n.doubles) add("look", t("k_doubles", { n: num(n.doubles) }));
  if (!S.roles.cards.candidate) add("look", t("k_nocandidate"));
  if (d.names.length > 1 && !S.roles.cards.score) {
    const top = d.names.map((c) => S.cards.rows.reduce((m, r) => Math.max(m, mark(r[c]) ?? 0), 0));
    if (Math.max(...top) >= 1.9 * Math.min(...top)) add("look", t("k_scales"));
  }
  for (const h of [...S.cards.headers, ...(S.results?.headers || [])].filter((x) => PERSONAL.test(normalise(x)))) add("look", t("k_personal", { d: h }));
  if (!A.methods().length) add("ok", t("k_nomethod"));
  if (!out.some((x) => x.level !== "ok")) add("ok", t("k_fine"));
  return out;
}

// What follows from a date or a figure being typed: drawn on its own, so the field keeps the cursor.
function after() {
  const { S, t, esc } = A, found = check(), values = [...new Set(A.data().people.filter((p) => p.hired && p.result !== null).map((p) => p.result))].sort((a, b) => a - b);
  $("found").innerHTML = found.map((x) => `<li>${A.pill({ stop: "is-high", look: "is-medium", ok: "is-ok" }[x.level], t(`l_${x.level}`))}<p>${esc(x.text)}</p></li>`).join("");
  $("to-answer").disabled = !A.ready() || found.some((x) => x.level === "stop");
  const show = S.outcome === "rating" && values.length > 1 && values.length <= 60;
  $("good-field").hidden = !show;
  $("good").innerHTML = show ? values.slice(1).map((v) => `<option value="${v}" ${v === A.good() ? "selected" : ""}>${esc(A.rating(v))}</option>`).join("") : "";
}
export function render() {
  const { S, t, esc } = A, box = $("data-steps");
  for (const k of ["cards", "results"]) { $(`name-${k}`).textContent = S[k]?.name || ""; $(`drop-${k}`).classList.toggle("is-done", Boolean(S[k])); }
  $("sample-note").hidden = !S.sample;
  strip.refresh();
  if (!S.cards) { box.innerHTML = ""; return; }
  const R = S.roles, m = A.rm(), marks = [...new Set([...S.use, ...findCriteria(S.cards, R.cards)])].filter((h) => S.cards.headers.includes(h));
  const field = (which, key, none = t("notInFile")) => `<div class="s-field"><label for="r-${which}-${key}">${esc(t(`f_${key}`))}</label><select id="r-${which}-${key}" data-role="${which}.${key}"><option value="">${esc(none)}</option>${S[which].headers.filter(Boolean).map((h) => `<option ${h === R[which][key] ? "selected" : ""}>${esc(h)}</option>`).join("")}</select></div>`;
  const words = S.outcome === "rating" ? A.words() : [];
  box.innerHTML = `
  <div class="s-card"><h2><span class="s-step">2</span>${esc(t("s2"))}</h2><p class="s-sub">${esc(t("s2sub"))}</p>
    ${S.results ? `<h3>${esc(t("h_cards"))}</h3>` : ""}<div class="s-fields">${CARD_FIELDS.filter((f) => !S.results || !OUTCOMES.includes(f.key)).map((f) => field("cards", f.key, f.key === "score" ? t("fromCriteria") : undefined)).join("")}</div>
    ${S.results ? `<h3>${esc(t("h_results"))}</h3><div class="s-fields">${RESULT_FIELDS.map((f) => field("results", f.key)).join("")}</div>` : ""}</div>
  <div class="s-card"><h2><span class="s-step">3</span>${esc(t("s3"))}</h2>${marks.length ? `<p class="s-sub">${esc(t("s3sub"))}</p><div class="picks">${marks.map((h, i) => `<label class="pick"><input type="checkbox" id="c-${i}" data-use="${esc(h)}" ${S.use.includes(h) ? "checked" : ""}><span>${esc(A.label(h))}</span></label>`).join("")}</div>` : `<p class="s-sub">${esc(t("s3none"))}</p>`}</div>
  <div class="s-card"><h2><span class="s-step">4</span>${esc(t("s4"))}</h2><div class="s-fields">
      <div class="s-field"><label for="outcome">${esc(t("outcomeL"))}</label><select id="outcome">${[["rating", "oRating", m.rating], ["stay", "oStay", m.start]].map(([v, l, on]) => `<option value="${v}" ${v === S.outcome ? "selected" : ""} ${on ? "" : "disabled"}>${esc(t(l))}</option>`).join("")}</select></div>
      ${m.start ? `<div class="s-field"><label for="until">${esc(t("untilL"))}</label><input type="date" id="until" value="${esc(S.until)}" max="${A.today()}"></div>` : ""}
      <div class="s-field" id="good-field"><label for="good">${esc(t("goodL"))}</label><select id="good"></select></div></div>
    ${words.length ? `<h3>${esc(t("wordsT"))}</h3><div class="words">${words.map((w, i) => `<label for="w-${i}">${esc(w)}<input type="number" step="any" id="w-${i}" data-word="${esc(w)}" value="${esc(S.words[w] ?? "")}"></label>`).join("")}</div>` : S.outcome === "rating" && m.rating ? `<label class="check"><input type="checkbox" id="best1" ${S.best1 ? "checked" : ""}><span>${esc(t("best1L"))}</span></label>` : ""}</div>
  <div class="s-card"><h2><span class="s-step">5</span>${esc(t("s5"))}</h2><ul class="checks" id="found"></ul></div>
  <div class="run"><button type="button" class="s-btn is-primary" id="to-answer" data-go="answer">${esc(t("go"))}</button></div>`;

  after();
  const again = (id) => { A.changed(); A.render(); $(id)?.focus(); };
  box.querySelectorAll("[data-role]").forEach((s) => s.addEventListener("change", () => {
    const [w, k] = s.dataset.role.split("."), before = findCriteria(S.cards, R.cards);
    S.roles[w][k] = s.value;
    if (w === "cards") { const now = findCriteria(S.cards, R.cards); S.use = now.filter((h) => S.use.includes(h) || !before.includes(h)); if (k === "method") S.method = null; }
    if (k === "rating") S.words = {};
    if (OUTCOMES.includes(k)) { S.until = ""; settle(); }
    again(s.id);
  }));
  box.querySelectorAll("[data-use]").forEach((s) => s.addEventListener("change", () => { const h = s.dataset.use; S.use = s.checked ? S.cards.headers.filter((x) => x === h || S.use.includes(x)) : S.use.filter((x) => x !== h); again(s.id); }));
  box.querySelectorAll("[data-word]").forEach((s) => s.addEventListener("input", () => { S.words[s.dataset.word] = s.value; S.good = null; A.changed(); after(); }));
  $("outcome").addEventListener("change", (e) => { S.outcome = e.target.value; S.good = null; again("outcome"); });
  $("until")?.addEventListener("input", (e) => { S.until = e.target.value; A.changed(); after(); });
  $("good").addEventListener("change", (e) => { S.good = Number(e.target.value); again("good"); });
  $("best1")?.addEventListener("change", (e) => { S.best1 = e.target.checked; S.good = null; again("best1"); });
}
