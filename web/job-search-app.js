// The job-search funnel page: read the tracker, match its columns, run web/job_search.js, show and export the results.
import { createI18n } from "./design/i18n.js";
import { readTable, matchColumns, applyMapping, savedMapping, rememberMapping, download } from "./design/table.js";
import { writeXlsx } from "./design/xlsx.js";
import { FIELDS, canonicalRow, analyse, MIN_GROUP, LONG_WAIT_DAYS } from "./job_search.js";

const en = {
  none: "— not in the file —",
  f_furthest_stage: "How far it got", f_outcome: "How it ended", f_channel: "How you applied", f_source: "Where the posting was",
  f_country: "Country", f_track: "Role family", f_submitted_at: "Date sent", f_first_reply_at: "Date of the first answer",
  h_furthest_stage: "shortlisted, drafted, ready, submitted, screening, interview, offer (or a single status column)",
  h_outcome: "open, offer, rejected, withdrawn, ghosted",
  h_submitted_at: "YYYY-MM-DD or DD/MM/YYYY; a time after the date is ignored", h_first_reply_at: "the employer's first answer, a rejection included",
  errMissing: "This column is needed: {cols}.", errRead: "The file could not be read: {msg}", errEmpty: "The file has no rows.",
  errRows: "{n} rows could not be read and were left out, for example row {row}: {field} “{value}”.",
  errNone: "No row could be read. The stages and outcomes must use the names in the column hints.",
  kSent: "Applications sent", kReply: "Answered", kInterview: "Interviews", kOffer: "Offers",
  kReplySub: "{k} of {n} settled", kInterviewSub: "{rate} of those sent", kOfferSub: "{rate} of those sent",
  nAsOf: "Read as of {date}, the latest date in the file.",
  nPreparing: "{n} applications are still being prepared and {m} were dropped before sending; they are left out of the funnel.",
  nWaiting: "{n} sent applications are waiting for a first answer; {m} of them for {days} days or more, which in practice is a silence.",
  nGhosted: "{n} were marked as never answered.",
  nDays: "Half the answers came within {d} days of sending ({n} answers with both dates).",
  nAssumed: "{n} rows had only a closed status (rejected, withdrawn, no answer) and no stage: they are counted as stopped right after sending.",
  stage: "Step", reached: "Reached", wentOn: "Went on", rejected: "Turned down", ghosted: "No answer", withdrew: "Withdrawn", open: "Still open", passRate: "Rate, settled",
  s_submitted: "Sent", s_screening: "Screening", s_interview: "Interview",
  d_channel: "How you applied", d_source: "Where the posting was", d_country: "Country", d_track: "Role family",
  value: "Value", sent: "Sent", replyRate: "Answered", interviews: "Interviews", interviewRate: "Interview rate", rest: "The rest", days: "Days to answer", reading: "Reading",
  r_higher: "More interviews", r_lower: "Fewer interviews", r_no_clear_difference: "No clear difference", r_too_few: "Too few to tell",
  grpNone: "Add a channel, source, country or role column to compare them.",
  grpNote: "Fewer than {min} applications on either side is too few to test. Fisher's exact test, Holm adjustment, 5%.",
  xFunnel: "Funnel", xSummary: "Summary", fileOut: "job-search-funnel", pValue: "p", pAdj: "p, adjusted",
};
const it = {
  brand: "Recruiting funnel analytics", eyebrow: "Il funnel di chi cerca lavoro · lo stesso funnel, dalla parte del candidato",
  title: "Dove si fermano le mie candidature, e che cosa porta a un colloquio?",
  lead: "Carica il tuo registro delle candidature, una riga per candidatura. Ottieni il funnel dall'invio all'offerta, quanto spesso e quanto in fretta rispondono le aziende, e quali canali, paesi e ruoli portano ai colloqui, con un test che distingue una differenza vera dalla fortuna. L'export di <a href=\"https://github.com/D0M3N1C0X/job-search-agent\">job-search-agent</a> (<code>jsa export</code>) si carica così com'è.",
  privacy: "Il file resta su questo computer: lo legge questa pagina e non va da nessuna parte. Scollegati dalla rete dopo aver aperto la pagina: funziona lo stesso.",
  step1: "Il tuo registro delle candidature",
  step1sub: "Un file Excel o CSV, una riga per candidatura. Basta una colonna di stato; meglio ancora la fase raggiunta e l'esito, separati. Canale, sito dell'annuncio, paese, ruolo e le date di invio e della prima risposta aggiungono il resto.",
  drop: "Scegli il file, o trascinalo qui", dropHint: ".xlsx o .csv", sample: "Prova con una ricerca sintetica: 200 candidature",
  template: "Modello delle colonne", step2: "Controlla le colonne",
  step2sub: "La pagina ha abbinato le colonne per nome. Correggi quelle sbagliate; quella con l'asterisco serve.",
  run: "Mostra i risultati", none: "— non presente —",
  f_furthest_stage: "Fin dove è arrivata", f_outcome: "Esito", f_channel: "Come ti sei candidato", f_source: "Dove era l'annuncio",
  f_country: "Paese", f_track: "Famiglia di ruoli", f_submitted_at: "Data di invio", f_first_reply_at: "Data della prima risposta",
  h_furthest_stage: "shortlisted, drafted, ready, submitted, screening, interview, offer (o un'unica colonna di stato)",
  h_outcome: "open, offer, rejected, withdrawn, ghosted",
  h_submitted_at: "AAAA-MM-GG o GG/MM/AAAA; l'ora dopo la data è ignorata", h_first_reply_at: "la prima risposta dell'azienda, anche un no",
  errMissing: "Serve questa colonna: {cols}.", errRead: "Il file non si legge: {msg}", errEmpty: "Il file non ha righe.",
  errRows: "{n} righe non si leggono e sono state escluse, per esempio la riga {row}: {field} «{value}».",
  errNone: "Nessuna riga leggibile. Fasi ed esiti devono usare i nomi indicati sotto le colonne.",
  kSent: "Candidature inviate", kReply: "Con risposta", kInterview: "Colloqui", kOffer: "Offerte",
  kReplySub: "{k} su {n} concluse", kInterviewSub: "{rate} delle inviate", kOfferSub: "{rate} delle inviate",
  aboutTitle: "Prima dei numeri",
  nAsOf: "Letto alla data del {date}, la più recente nel file.",
  nPreparing: "{n} candidature sono ancora in preparazione e {m} sono state lasciate prima dell'invio; restano fuori dal funnel.",
  nWaiting: "{n} candidature inviate aspettano una prima risposta; {m} da {days} giorni o più, che in pratica è un silenzio.",
  nGhosted: "{n} sono segnate come mai risposte.",
  nDays: "Metà delle risposte è arrivata entro {d} giorni dall'invio ({n} risposte con entrambe le date).",
  nAssumed: "{n} righe avevano solo uno stato di chiusura (scartata, ritirata, nessuna risposta) e nessuna fase: contano come ferme subito dopo l'invio.",
  funTitle: "Il funnel",
  funSub: "Delle candidature arrivate a ogni passo, quante sono andate avanti, sono state scartate, non hanno avuto risposta, sono state ritirate o sono ancora aperte. Il tasso conta solo quelle concluse: una candidatura in attesa non è ancora andata male.",
  stage: "Passo", reached: "Arrivate", wentOn: "Proseguono", rejected: "Scartate", ghosted: "Senza risposta", withdrew: "Ritirate", open: "Aperte", passRate: "Tasso, concluse",
  s_submitted: "Inviata", s_screening: "Primo contatto", s_interview: "Colloquio",
  grpTitle: "Che cosa porta a un colloquio?",
  grpSub: "Ogni canale, sito, paese e ruolo confrontato con tutti gli altri. L'intervallo è dove si trova plausibilmente il tasso di colloqui (95%); la lettura viene da un test esatto, corretto per quanti valori si confrontano.",
  d_channel: "Come ti sei candidato", d_source: "Dove era l'annuncio", d_country: "Paese", d_track: "Famiglia di ruoli",
  value: "Valore", sent: "Inviate", replyRate: "Con risposta", interviews: "Colloqui", interviewRate: "Tasso di colloqui", rest: "Gli altri", days: "Giorni alla risposta", reading: "Lettura",
  r_higher: "Più colloqui", r_lower: "Meno colloqui", r_no_clear_difference: "Nessuna differenza chiara", r_too_few: "Troppo poche",
  grpNone: "Aggiungi una colonna di canale, sito, paese o ruolo per confrontarli.",
  grpNote: "Con meno di {min} candidature da una delle due parti il test non si fa. Test esatto di Fisher, correzione di Holm, 5%.",
  rulesTitle: "Una differenza è un motivo per provare qualcosa, non una prova",
  rule1: "Più o meno colloqui degli altri: la differenza è più grande di quanto spieghi la fortuna. Metti più tempo dove è più alta; chiediti che cosa cambia dove è più bassa.",
  rule2: "Nessuna differenza chiara: i numeri finora non distinguono i due. Non vuol dire che una differenza non ci sia.",
  rule3: "Troppo poche: meno di dieci candidature da una parte. Continua e riguarda più avanti.",
  rule4: "La pagina vede solo il file. Un canale può rendere perché lo usi per i ruoli più adatti a te; il test non lo vede, tu sì.",
  download: "Scarica i risultati (Excel)", print: "Stampa",
  foot: "I calcoli sono verificati contro un gemello Python a ogni modifica, come il resto di <a href=\"https://github.com/D0M3N1C0X/recruiting-funnel-analytics\">recruiting-funnel-analytics</a>. Per le aziende: <a href=\"funnel/\">l'analisi del funnel da un export ATS</a>. Realizzato da Domenico Perroni.",
  xFunnel: "Funnel", xSummary: "Sintesi", fileOut: "funnel-ricerca-lavoro", pValue: "p", pAdj: "p, corretto",
};
// The static English text is in the HTML itself.
document.querySelectorAll("[data-i18n]").forEach((el) => { en[el.dataset.i18n] ??= el.textContent; });
document.querySelectorAll("[data-i18n-html]").forEach((el) => { en[el.dataset.i18nHtml] ??= el.innerHTML.trim(); });

const T = { en, it };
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
  mapping = matchColumns(table.headers, FIELDS, savedMapping("job-search", table.headers), { loose: true }).mapping;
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
  rememberMapping("job-search", table.headers, mapping, { device: true });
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

const pct = (x, d = 0) => (x == null ? "–" : i18n.percent(x, d));
const num = (x, d = 0) => (x == null ? "–" : i18n.number(x, d));
const pill = { r_higher: "is-ok", r_lower: "is-high", r_no_clear_difference: "is-medium", r_too_few: "is-medium" };
const head = (cells, left = 1) => `<thead><tr>${cells.map((c, i) => `<th${i >= left ? ' class="num"' : ""}>${esc(c)}</th>`).join("")}</tr></thead>`;
const date = (iso) => (iso ? new Date(`${iso}T00:00:00Z`).toLocaleDateString(i18n.lang === "it" ? "it-IT" : "en-GB", { day: "numeric", month: "long", year: "numeric", timeZone: "UTC" }) : "");

function draw() {
  const r = result, s = r.summary, t = i18n.t;
  $("kpis").innerHTML = [
    [t("kSent"), num(s.sent), ""],
    [t("kReply"), pct(s.reply_rate), t("kReplySub", { k: num(s.heard_back), n: num(s.settled) })],
    [t("kInterview"), num(s.interviews), t("kInterviewSub", { rate: pct(s.interview_rate, 1) })],
    [t("kOffer"), num(s.offers), t("kOfferSub", { rate: pct(s.sent ? s.offers / s.sent : null, 1) })],
  ].map(([k, v, sub]) => `<div class="s-kpi"><div class="k">${esc(k)}</div><div class="v">${esc(v)}</div>${sub ? `<div class="k">${esc(sub)}</div>` : ""}</div>`).join("");

  const notes = [];
  if (r.as_of) notes.push(t("nAsOf", { date: date(r.as_of) }));
  if (r.preparing || r.dropped_before_sending) notes.push(t("nPreparing", { n: num(r.preparing), m: num(r.dropped_before_sending) }));
  if (r.waiting) notes.push(t("nWaiting", { n: num(r.waiting), m: num(r.long_wait), days: LONG_WAIT_DAYS }));
  if (r.ghosted) notes.push(t("nGhosted", { n: num(r.ghosted) }));
  if (r.reply_days.count) notes.push(t("nDays", { d: num(r.reply_days.median, r.reply_days.median % 1 ? 1 : 0), n: num(r.reply_days.count) }));
  if (r.assumed) notes.push(t("nAssumed", { n: num(r.assumed) }));
  $("notes").innerHTML = notes.map((n) => `<li>${esc(n)}</li>`).join("");

  $("tab-fun").innerHTML = head([t("stage"), t("reached"), t("wentOn"), t("rejected"), t("ghosted"), t("withdrew"), t("open"), t("passRate")]) + "<tbody>" +
    r.stages.map((x) => `<tr><td>${esc(t(`s_${x.stage}`))}</td><td class="num">${num(x.reached)}</td><td class="num">${num(x.went_on)}</td>
      <td class="num">${num(x.rejected)}</td><td class="num">${num(x.ghosted)}</td><td class="num">${num(x.withdrew)}</td>
      <td class="num">${num(x.open)}</td><td class="num">${pct(x.pass_rate)}</td></tr>`).join("") + "</tbody>";

  const dims = Object.entries(r.groups);
  $("groups").innerHTML = dims.length ? dims.map(([dim, rows]) => `<div class="dim"><h3>${esc(t(`d_${dim}`))}</h3>
    <div class="s-table-wrap" tabindex="0" role="region" aria-label="${esc(t(`d_${dim}`))}"><table class="s-table">` +
    head([t("value"), t("sent"), t("replyRate"), t("interviews"), t("interviewRate"), t("rest"), t("days"), t("reading")]) + "<tbody>" +
    rows.map((g) => { const k = `r_${g.reading}`; return `<tr><td>${esc(g.key)}</td><td class="num">${num(g.sent)}</td>
      <td class="num">${pct(g.reply_rate)}</td><td class="num">${num(g.interviews)}</td>
      <td class="num">${pct(g.interview_rate)} <span class="range">${pct(g.ci_low)}–${pct(g.ci_high)}</span></td>
      <td class="num">${pct(g.rest_rate)}</td><td class="num">${num(g.reply_days_median, g.reply_days_median % 1 ? 1 : 0)}</td>
      <td class="num"><span class="s-pill ${pill[k]}">${esc(t(k))}</span></td></tr>`; }).join("") + "</tbody></table></div></div>").join("") +
    `<p class="note">${esc(t("grpNote", { min: MIN_GROUP }))}</p>`
    : `<p class="note">${esc(t("grpNone"))}</p>`;
}

function exportXlsx() {
  const r = result, s = r.summary, t = i18n.t;
  const sheets = [
    { name: t("xSummary"), widths: [28, 14], rows: [[t("kSent"), s.sent], [t("kReply"), s.reply_rate], [t("kInterview"), s.interviews],
      [t("interviewRate"), s.interview_rate], [t("kOffer"), s.offers], [t("days"), r.reply_days.median]] },
    { name: t("xFunnel"), widths: [16, 10, 10, 12, 12, 12, 12, 14], rows: [
      [t("stage"), t("reached"), t("wentOn"), t("rejected"), t("ghosted"), t("withdrew"), t("open"), t("passRate")],
      ...r.stages.map((x) => [t(`s_${x.stage}`), x.reached, x.went_on, x.rejected, x.ghosted, x.withdrew, x.open, x.pass_rate])] },
  ];
  for (const [dim, rows] of Object.entries(r.groups)) {
    sheets.push({ name: t(`d_${dim}`).slice(0, 31), widths: [20, 8, 12, 10, 14, 10, 10, 10, 10, 12, 22], rows: [
      [t("value"), t("sent"), t("replyRate"), t("interviews"), t("interviewRate"), "95% low", "95% high", t("rest"), t("pValue"), t("pAdj"), t("reading")],
      ...rows.map((g) => [g.key, g.sent, g.reply_rate, g.interviews, g.interview_rate, g.ci_low, g.ci_high, g.rest_rate, g.p, g.p_adjusted, t(`r_${g.reading}`)])] });
  }
  download(writeXlsx(sheets), `${t("fileOut")}.xlsx`, "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet");
}

$("file").addEventListener("change", (e) => e.target.files[0] && load(e.target.files[0]));
const drop = $("drop");
drop.addEventListener("dragover", (e) => { e.preventDefault(); drop.classList.add("is-over"); });
drop.addEventListener("dragleave", () => drop.classList.remove("is-over"));
drop.addEventListener("drop", (e) => { e.preventDefault(); drop.classList.remove("is-over"); if (e.dataTransfer.files[0]) load(e.dataTransfer.files[0]); });
$("esempio").addEventListener("click", async () => {
  const res = await fetch("sample_job_search.csv");
  if (!res.ok) { message("errore", i18n.t("errRead", { msg: res.status })); return; }
  load(new File([await res.text()], "sample_job_search.csv", { type: "text/csv" }));
});
$("calcola").addEventListener("click", run);
$("scarica").addEventListener("click", exportXlsx);
$("stampa").addEventListener("click", () => window.print());
i18n.apply();
i18n.onChange(() => { if (table) drawMapping(); if (result) draw(); });
