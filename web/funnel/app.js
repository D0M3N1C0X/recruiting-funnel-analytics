// The recruiting funnel check page: read the file, match its columns, run web/funnel/engine.js, show and export the results.
import { createI18n } from "../design/i18n.js";
import { readTable, matchColumns, applyMapping, savedMapping, rememberMapping, download } from "../design/table.js";
import { writeXlsx } from "../design/xlsx.js";
import { FIELDS, canonicalRow, analyse, FOUR_FIFTHS } from "./engine.js";

const T = {
  en: {
    brand: "Interview check", eyebrow: "Recruiting funnel check · from your own ATS export",
    title: "Where are candidates lost, and is selection fair?",
    lead: "Load one row per application. You get the funnel stage by stage, selection rates for women and men, age bands and career breaks at every stage the employer decides, and the yield of each channel.",
    privacy: "Your file stays on this computer: it is read by this page and sent nowhere. Go offline after the page has loaded and it still works.",
    step1: "Your ATS export",
    step1sub: "An Excel or CSV file, one row per application: the furthest stage reached and how it ended are enough. Gender, age band, career break, channel, level and department add the rest.",
    drop: "Choose the file, or drop it here", dropHint: ".xlsx or .csv", sample: "Try it on the example: 34,819 applications",
    template: "Column template", step2: "Check the columns",
    step2sub: "The page matched your columns by name. Correct any it got wrong; the starred ones are needed.",
    run: "Show the results", none: "— not in the file —",
    f_furthest_stage: "Furthest stage reached", f_outcome: "How it ended", f_source: "Channel", f_gender: "Gender",
    f_age_band: "Age band", f_career_break: "Career break", f_level: "Level", f_department: "Department",
    h_furthest_stage: "Applied, CV screen, Phone screen, Interview, Offer, Hired", h_outcome: "Rejected, Withdrew, Not selected, Declined offer, Hired",
    h_gender: "F or M; other values are left out of the comparison", h_age_band: "Under 30, 30-49, 50+, or the age in years",
    h_career_break: "1 or 0, yes or no: a gap of a year or more in the CV",
    errMissing: "These columns are needed: {cols}.", errRead: "The file could not be read: {msg}", errEmpty: "The file has no rows.",
    errRows: "{n} rows could not be read and were left out, for example row {row}: {field} “{value}”.",
    errNone: "No row could be read. The stages and outcomes must use the names in the column hints.",
    kApps: "Applications", kHires: "Hires", kPer: "Applicants per hire", kGaps: "Gaps found",
    funTitle: "The funnel", stage: "Stage", reached: "Reached", wentOn: "Went on", rejected: "Rejected", withdrew: "Withdrew", passRate: "Pass rate",
    fairTitle: "Is selection fair at each stage?", group: "Group", decided: "Decided", rate: "Rate", ratio: "Impact ratio", padj: "p, adjusted", verdict: "Reading",
    v_gap: "Gap", v_watch: "Watch: too few to tell", v_small: "Real but small", v_none: "No gap",
    fairNote: "{n} comparisons; p-values adjusted for their number (Holm). Four-fifths threshold: {ff}.",
    fairNone: "Add a gender, age band or career break column to compare groups.",
    srcTitle: "Channels", channel: "Channel", applicants: "Applicants", hires: "Hires", perHire: "Per hire", cvPass: "CV pass rate",
    lvlTitle: "By level and department", key: "",
    download: "Download the results (Excel)", print: "Print",
    foot: "The calculations are the same as the <a href=\"https://github.com/D0M3N1C0X/recruiting-funnel-analytics\">report's</a>, checked against its Python on every change. Built by Domenico Perroni.",
    xFunnel: "Funnel", xFair: "Fairness", xChannels: "Channels", xLevels: "Levels", xDepartments: "Departments", fileOut: "recruiting-funnel-check",
  },
  it: {
    brand: "Verifica dei colloqui", eyebrow: "Analisi del funnel di selezione · dall'export del tuo ATS",
    title: "Dove si perdono i candidati, e la selezione è equa?",
    lead: "Carica una riga per candidatura. Ottieni il funnel fase per fase, i tassi di selezione per donne e uomini, fasce d'età e interruzioni di carriera in ogni fase in cui decide l'azienda, e la resa di ogni canale.",
    privacy: "Il file resta su questo computer: lo legge questa pagina e non va da nessuna parte. Scollegati dalla rete dopo aver aperto la pagina: funziona lo stesso.",
    step1: "L'export del tuo ATS",
    step1sub: "Un file Excel o CSV, una riga per candidatura: la fase più avanzata raggiunta e come è finita bastano. Genere, fascia d'età, interruzione di carriera, canale, livello e reparto aggiungono il resto.",
    drop: "Scegli il file, o trascinalo qui", dropHint: ".xlsx o .csv", sample: "Prova con l'esempio: 34.819 candidature",
    template: "Modello delle colonne", step2: "Controlla le colonne",
    step2sub: "La pagina ha abbinato le colonne per nome. Correggi quelle sbagliate; quelle con l'asterisco servono.",
    run: "Mostra i risultati", none: "— non presente —",
    f_furthest_stage: "Fase più avanzata", f_outcome: "Esito", f_source: "Canale", f_gender: "Genere",
    f_age_band: "Fascia d'età", f_career_break: "Interruzione di carriera", f_level: "Livello", f_department: "Reparto",
    h_furthest_stage: "Applied, CV screen, Phone screen, Interview, Offer, Hired", h_outcome: "Rejected, Withdrew, Not selected, Declined offer, Hired",
    h_gender: "F o M; gli altri valori restano fuori dal confronto", h_age_band: "Under 30, 30-49, 50+, o l'età in anni",
    h_career_break: "1 o 0, sì o no: una pausa di almeno un anno nel CV",
    errMissing: "Servono queste colonne: {cols}.", errRead: "Il file non si legge: {msg}", errEmpty: "Il file non ha righe.",
    errRows: "{n} righe non si leggono e sono state escluse, per esempio la riga {row}: {field} «{value}».",
    errNone: "Nessuna riga leggibile. Fasi ed esiti devono usare i nomi indicati sotto le colonne.",
    kApps: "Candidature", kHires: "Assunzioni", kPer: "Candidati per assunzione", kGaps: "Divari trovati",
    funTitle: "Il funnel", stage: "Fase", reached: "Raggiunta da", wentOn: "Proseguono", rejected: "Scartati", withdrew: "Ritirati", passRate: "Tasso di passaggio",
    fairTitle: "La selezione è equa in ogni fase?", group: "Gruppo", decided: "Decisi", rate: "Tasso", ratio: "Rapporto d'impatto", padj: "p, corretto", verdict: "Lettura",
    v_gap: "Divario", v_watch: "Da osservare: troppo pochi", v_small: "Reale ma piccolo", v_none: "Nessun divario",
    fairNote: "{n} confronti; p-value corretti per il loro numero (Holm). Soglia dei quattro quinti: {ff}.",
    fairNone: "Aggiungi una colonna di genere, fascia d'età o interruzione di carriera per confrontare i gruppi.",
    srcTitle: "Canali", channel: "Canale", applicants: "Candidati", hires: "Assunti", perHire: "Per assunzione", cvPass: "Passa lo screening CV",
    lvlTitle: "Per livello e reparto", key: "",
    download: "Scarica i risultati (Excel)", print: "Stampa",
    foot: "I calcoli sono gli stessi del <a href=\"https://github.com/D0M3N1C0X/recruiting-funnel-analytics\">rapporto</a>, verificati contro il suo Python a ogni modifica. Realizzato da Domenico Perroni.",
    xFunnel: "Funnel", xFair: "Equità", xChannels: "Canali", xLevels: "Livelli", xDepartments: "Reparti", fileOut: "analisi-funnel",
  },
};
// The static text of the page in Italian (the English is in the HTML itself).
Object.assign(T.it, {
  funSub: "Dei candidati che hanno raggiunto ogni fase, quanti sono andati avanti, sono stati scartati o si sono ritirati. I ritiri sono la perdita su cui il recruiting può agire.",
  fairSub: "Tasso di selezione = proseguono ÷ (proseguono + scartati); chi si è ritirato ha deciso da sé ed è escluso. Ogni gruppo è confrontato con il più alto della sua fase.",
  rulesTitle: "Un segnale è un motivo per guardare, non una conclusione",
  rule1: "Sotto i quattro quinti e oltre il caso: guarda prima quella fase - chi decide, con quali criteri, con quale strumento.",
  rule2: "Sotto i quattro quinti ma entro il caso: troppo pochi candidati per dirlo; continua a osservare mentre i numeri crescono.",
  rule3: "La pagina non vede che cosa portano i candidati. Un divario può avere una ragione; va comunque trovata e messa per iscritto.",
  rule4: "Se uno strumento ordina o filtra le candidature, è un sistema di IA ad alto rischio per l'AI Act (allegato III, 4(a)), e il datore di lavoro deve sorvegliarlo durante l'uso. Questa analisi è quella sorveglianza.",
  srcSub: "Candidati per assunzione e quota che supera lo screening dei CV: quanto lavoro di screening costa ogni canale ai recruiter.",
});
T.it.jobSearch = "Cerchi lavoro? Lo stesso funnel per le tue candidature";
for (const k of ["jobSearch", "funSub", "fairSub", "rulesTitle", "rule1", "rule2", "rule3", "rule4", "srcSub"]) {
  T.en[k] ??= document.querySelector(`[data-i18n="${k}"]`)?.textContent ?? "";
}

const i18n = createI18n(T, "en");
const $ = (id) => document.getElementById(id);
const esc = (s) => String(s ?? "").replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
let table = null, mapping = {}, result = null;
const still = matchMedia("(prefers-reduced-motion: reduce)").matches;
const reveal = (id) => $(id).scrollIntoView({ behavior: still ? "auto" : "smooth", block: "start" });
function message(id, text) { const el = $(id); el.textContent = text || ""; el.classList.toggle("is-shown", !!text); }

async function load(file) {
  message("errore", "");
  let read;
  try { read = await readTable(file, { fields: FIELDS, loose: true }); } catch (err) { message("errore", i18n.t("errRead", { msg: err.message })); return; }
  if (!read.rows.length) { message("errore", i18n.t("errEmpty")); return; }
  table = read;
  $("file-name").textContent = file.name;
  $("drop").classList.add("is-done");
  mapping = matchColumns(table.headers, FIELDS, savedMapping("funnel", table.headers), { loose: true }).mapping;
  drawMapping();
  $("colonne").style.display = "block";
  $("risultati").style.display = "none";
  reveal("colonne");
}

function drawMapping() {
  const opts = (sel) => `<option value="">${esc(i18n.t("none"))}</option>` +
    table.headers.map((h) => `<option${h === sel ? " selected" : ""}>${esc(h)}</option>`).join("");
  $("mappa").innerHTML = FIELDS.map((f) => {
    const hint = T[i18n.lang][`h_${f.key}`];
    return `<div class="s-map-row${f.required && !mapping[f.key] ? " is-missing" : ""}">
      <label class="need" for="m-${f.key}">${esc(i18n.t(`f_${f.key}`))}${f.required ? " *" : ""}${hint ? `<small>${esc(hint)}</small>` : ""}</label>
      <select class="s-select" id="m-${f.key}" data-key="${f.key}">${opts(mapping[f.key])}</select></div>`;
  }).join("");
  $("mappa").querySelectorAll("select").forEach((s) => s.addEventListener("change", () => {
    mapping[s.dataset.key] = s.value || undefined;
    drawMapping();
  }));
}

function run() {
  message("errore", ""); message("avviso", "");
  const missing = FIELDS.filter((f) => f.required && !mapping[f.key]).map((f) => i18n.t(`f_${f.key}`));
  if (missing.length) { message("avviso", i18n.t("errMissing", { cols: missing.join(", ") })); return; }
  rememberMapping("funnel", table.headers, mapping, { device: true });
  const used = Object.fromEntries(Object.entries(mapping).filter(([, h]) => h));
  const rows = [], bad = [];
  applyMapping(table.rows, used).forEach((raw, i) => {
    const x = canonicalRow(raw);
    if (x.row) rows.push(x.row); else bad.push([i + 2, x.error.field, x.error.value]);
  });
  if (!rows.length) { message("avviso", i18n.t("errNone")); return; }
  if (bad.length) message("avviso", i18n.t("errRows", { n: bad.length, row: bad[0][0], field: i18n.t(`f_${bad[0][1]}`), value: bad[0][2] ?? "" }));
  result = analyse(rows);
  draw();
  $("risultati").style.display = "block";
  reveal("risultati");
}

const pct = (x, d = 1) => (x == null ? "–" : i18n.percent(x, d));
const num = (x, d = 0) => (x == null ? "–" : i18n.number(x, d));
const verdictKey = (v) => (v.startsWith("Gap") ? "v_gap" : v.startsWith("Below") ? "v_watch" : v.startsWith("Beyond") ? "v_small" : "v_none");
const pill = { v_gap: "is-high", v_watch: "is-medium", v_small: "is-medium", v_none: "is-ok" };
const head = (cells, left = 1) => `<thead><tr>${cells.map((c, i) => `<th${i >= left ? ' class="num"' : ""}>${esc(c)}</th>`).join("")}</tr></thead>`;

function draw() {
  const r = result, t = i18n.t;
  const gaps = r.screen.filter((x) => x.verdict.startsWith("Gap")).length;
  $("kpis").innerHTML = [[t("kApps"), num(r.n)], [t("kHires"), num(r.hires)], [t("kPer"), r.hires ? num(r.n / r.hires, 1) : "–"],
    [t("kGaps"), r.screen.length ? String(gaps) : "–"]]
    .map(([k, v]) => `<div class="s-kpi"><div class="k">${esc(k)}</div><div class="v">${esc(v)}</div></div>`).join("");

  $("tab-fun").innerHTML = head([t("stage"), t("reached"), t("wentOn"), t("rejected"), t("withdrew"), t("passRate")]) + "<tbody>" +
    r.stages.map((s) => `<tr><td>${esc(s.stage)}</td><td class="num">${num(s.reached)}</td><td class="num">${num(s.went_on)}</td>
      <td class="num">${num(s.rejected)}</td><td class="num">${num(s.withdrew)}</td><td class="num">${pct(s.pass_rate)}</td></tr>`).join("") + "</tbody>";

  if (r.screen.length) {
    $("tab-fair").innerHTML = head([t("stage"), t("group"), t("decided"), t("rate"), t("ratio"), t("padj"), t("verdict")], 2) + "<tbody>" +
      r.screen.map((x) => { const k = verdictKey(x.verdict); return `<tr><td>${esc(x.stage)}</td><td>${esc(x.group)}</td>
        <td class="num">${num(x.decided)}</td><td class="num">${pct(x.rate)}</td><td class="num">${num(x.impact_ratio, 2)}</td>
        <td class="num">${x.p_adjusted == null ? "–" : x.p_adjusted < 0.001 ? "<0.001" : num(x.p_adjusted, 3)}</td>
        <td class="num"><span class="s-pill ${pill[k]}">${esc(t(k))}</span></td></tr>`; }).join("") + "</tbody>";
    $("fair-note").textContent = t("fairNote", { n: r.screen.filter((x) => x.p !== null).length, ff: pct(FOUR_FIFTHS, 0) });
  } else { $("tab-fair").innerHTML = ""; $("fair-note").textContent = t("fairNone"); }

  const yt = (rows, label) => head([label, t("applicants"), t("hires"), t("perHire"), t("cvPass")]) + "<tbody>" +
    rows.map((y) => `<tr><td>${esc(y.key)}</td><td class="num">${num(y.applicants)}</td><td class="num">${num(y.hires)}</td>
      <td class="num">${num(y.per_hire, 1)}</td><td class="num">${pct(y.cv_pass_rate)}</td></tr>`).join("") + "</tbody>";
  $("sez-src").style.display = r.sources.length ? "" : "none";
  $("tab-src").innerHTML = yt(r.sources, t("channel"));
  $("sez-lvl").style.display = r.levels.length || r.departments.length ? "" : "none";
  $("tab-lvl").innerHTML = (r.levels.length ? yt(r.levels, t("f_level")) : "") + (r.departments.length ? yt(r.departments, t("f_department")) : "");
}

function exportXlsx() {
  const r = result, t = i18n.t;
  const yRows = (rows, label) => [[label, t("applicants"), t("hires"), t("perHire"), t("cvPass")],
    ...rows.map((y) => [y.key, y.applicants, y.hires, y.per_hire, y.cv_pass_rate])];
  const sheets = [
    { name: t("xFunnel"), widths: [16, 12, 12, 12, 12, 12], rows: [[t("stage"), t("reached"), t("wentOn"), t("rejected"), t("withdrew"), t("passRate")],
      ...r.stages.map((s) => [s.stage, s.reached, s.went_on, s.rejected, s.withdrew, s.pass_rate])] },
  ];
  if (r.screen.length) sheets.push({ name: t("xFair"), widths: [14, 16, 16, 10, 10, 12, 12, 12, 26], rows: [
    [t("stage"), "Dimension", t("group"), t("decided"), t("rate"), t("ratio"), "p", t("padj"), t("verdict")],
    ...r.screen.map((x) => [x.stage, x.dimension, x.group, x.decided, x.rate, x.impact_ratio, x.p, x.p_adjusted, t(verdictKey(x.verdict))])] });
  if (r.sources.length) sheets.push({ name: t("xChannels"), widths: [16, 12, 10, 12, 14], rows: yRows(r.sources, t("channel")) });
  if (r.levels.length) sheets.push({ name: t("xLevels"), widths: [16, 12, 10, 12, 14], rows: yRows(r.levels, t("f_level")) });
  if (r.departments.length) sheets.push({ name: t("xDepartments"), widths: [20, 12, 10, 12, 14], rows: yRows(r.departments, t("f_department")) });
  download(writeXlsx(sheets), `${t("fileOut")}.xlsx`, "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet");
}

$("file").addEventListener("change", (e) => e.target.files[0] && load(e.target.files[0]));
const drop = $("drop");
drop.addEventListener("dragover", (e) => { e.preventDefault(); drop.classList.add("is-over"); });
drop.addEventListener("dragleave", () => drop.classList.remove("is-over"));
drop.addEventListener("drop", (e) => { e.preventDefault(); drop.classList.remove("is-over"); if (e.dataTransfer.files[0]) load(e.dataTransfer.files[0]); });
$("esempio").addEventListener("click", async () => {
  const res = await fetch("sample_applications.csv");
  if (!res.ok) { message("errore", i18n.t("errRead", { msg: res.status })); return; }
  load(new File([await res.text()], "sample_applications.csv", { type: "text/csv" }));
});
$("calcola").addEventListener("click", run);
$("scarica").addEventListener("click", exportXlsx);
$("stampa").addEventListener("click", () => window.print());
i18n.apply();
i18n.onChange(() => { if (table) drawMapping(); if (result) draw(); });
