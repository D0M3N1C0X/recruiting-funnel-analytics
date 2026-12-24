// From the company's files to the candidates that interview.js reads: which column is which, what a mark, a date or a
// "yes" looks like, one candidate out of several scorecards, and the hires joined to how they turned out.
import { matchColumns, normalise } from "./design/table.js";
import { genders } from "./shelf/shelf.js";
import { mean, stayed } from "./interview.js";

const F = (key, ...aliases) => ({ key, aliases });
const ID = F("employee_id", "employee id", "employee", "employee number", "personnel number", "worker id", "matricola", "codice dipendente", "id dipendente", "id assunto", "personalnummer", "id empleado", "nr ewidencyjny");
const RESULT = [
  F("rating", "performance", "performance rating", "performance score", "review score", "valutazione prestazione", "valutazione della prestazione", "valutazione annuale", "prestazione", "rendimento", "ocena", "ocena roczna", "leistung", "evaluacion"),
  F("start", "start date", "hire date", "date of hire", "joined", "data assunzione", "data di assunzione", "assunto il", "data inizio", "data zatrudnienia", "eintrittsdatum", "fecha de alta"),
  F("left", "end date", "exit date", "leaving date", "termination date", "data uscita", "data di uscita", "data cessazione", "data di cessazione", "cessato il", "data fine", "data zwolnienia", "austrittsdatum", "fecha de baja")];
export const CARD_FIELDS = [
  F("candidate", "candidate id", "candidate code", "application", "application id", "candidato", "candidata", "codice candidato", "id candidato", "candidatura", "id candidatura", "kandydat", "bewerber", "candidato id"),
  F("requisition", "req", "requisition id", "job id", "vacancy", "opening", "selezione", "ricerca", "id annuncio", "annuncio", "posizione aperta"),
  F("score", "overall", "overall score", "total score", "total", "interview score", "average", "average score", "punteggio", "punteggio totale", "punteggio complessivo", "punteggio colloquio", "totale", "media", "valutazione colloquio", "valutazione complessiva", "giudizio complessivo", "ocena rozmowy", "gesamt", "puntuacion"),
  F("method", "interview type", "interview format", "format", "type of interview", "tipo colloquio", "tipo di colloquio", "metodo", "formato", "modalita"),
  F("interviewer", "interviewer id", "panel member", "assessor", "selezionatore", "selezionatrice", "intervistatore", "valutatore", "commissario", "rekruter", "interviewer code"),
  F("decision", "outcome", "result", "interview outcome", "status", "esito", "esito colloquio", "decisione", "stato", "wynik", "ergebnis", "resultado"),
  F("hired", "was hired", "assunto", "assunta", "assunzione", "zatrudniony", "eingestellt", "contratado"),
  ID,
  F("department", "dept", "function", "reparto", "funzione", "area", "ufficio", "dzial", "abteilung", "departamento"),
  F("role", "job", "job title", "position", "ruolo", "mansione", "posizione", "stanowisko", "stelle", "puesto"),
  F("level", "grade", "job level", "livello", "inquadramento", "seniority"),
  F("country", "paese", "nazione", "kraj", "land", "pais"),
  F("gender", "sex", "genere", "sesso", "plec", "geschlecht", "genero", "sexo"),
  F("age", "age band", "age group", "eta", "fascia eta", "fascia di eta", "wiek", "alter", "edad"),
  ...RESULT];
export const RESULT_FIELDS = [{ ...ID, aliases: [...ID.aliases, "id", "candidate", "candidate id", "application", "application id", "candidato", "codice candidato", "id candidato", "candidatura", "codice"] }, ...RESULT];
export const WITHIN = ["department", "role", "level", "country"];

// ---- one cell ---------------------------------------------------------------------------------------------------------
const text = (v) => String(v ?? "").trim();
// A mark: 4, 3.5, 3,5 or 4/5. Marks are never in the thousands, so a comma is always a decimal mark.
export function mark(v) {
  if (typeof v === "number") return Number.isFinite(v) ? v : null;
  const m = text(v).match(/^([+−-]?\d+(?:[.,]\d+)?)(?:\s*(?:\/|su|of|out of)\s*\d+)?\s*%?$/i);
  return m ? Number(m[1].replace(",", ".").replace("−", "-")) : null;
}
const YES = /^(1|x|y|yes|true|si|sì|vero|tak|ja|hired|assunt[oa]|zatrudnion[ya])$/i, NO = /^(0|n|no|false|falso|nie|nein|not hired|non assunt[oa])$/i;
const HIRED = /^(hired|assunt[oa]|zatrudnion[ya]|eingestellt|contratad[oa])$/i;
const PASSED = /^(1|y|yes|true|si|sì|ok|pass|passed|hired?|advanced?|moved on|proceeds?|offer( made| accepted)?|declined offer|offer declined|accepted|positive|assunt[oa]|idone[oa]|superato|prosegue|positivo|avanti|ammess[oa]|offerta( rifiutata| accettata)?|tak|ja)$/i;
const REJECTED = /^(0|n|no|false|ko|reject(ed)?|fail(ed)?|not (passed|hired|selected|suitable)|negative|scartat[oa]|respint[oa]|non (idone[oa]|superato|prosegue|assunt[oa]|selezionat[oa]|ammess[oa])|negativo|esclus[oa]|nie|nein)$/i;
const ASIDE = /^(withdrew|withdrawn|ritirat[oa]|rinuncia|no show|pending|in corso|on hold|in attesa)$/i;

export function dates(values) {
  const EU = /^(\d{1,2})[/.-](\d{1,2})[/.-](\d{4}|\d{2})\b/, parts = values.map((v) => text(v).match(EU)).filter(Boolean);
  const monthFirst = parts.some((p) => +p[2] > 12) && !parts.some((p) => +p[1] > 12);
  return (v) => {
    const iso = text(v).match(/^(\d{4})-(\d{1,2})-(\d{1,2})/), eu = text(v).match(EU);
    if (!iso && !eu) return null;
    const [y, m, d] = iso ? [+iso[1], +iso[2], +iso[3]] : [+eu[3] < 100 ? 2000 + +eu[3] : +eu[3], ...(monthFirst ? [+eu[1], +eu[2]] : [+eu[2], +eu[1]])];
    const at = new Date(Date.UTC(y, m - 1, d));
    return at.getUTCMonth() === m - 1 && at.getUTCDate() === d && y < 2090 ? at.toISOString().slice(0, 10) : null;
  };
}
const BANDS = ["Under 30", "30-49", "50+"];
const band = (v) => { const n = mark(v); return n !== null && n >= 14 && n < 100 ? BANDS[n < 30 ? 0 : n < 50 ? 1 : 2] : text(v); };

// ---- the columns --------------------------------------------------------------------------------------------------------
const NOT_A_MARK = /(^|_)(id|code|codice|cod|number|numero|nr|n|date|data|year|anno|month|mese|age|eta|salary|ral|stipendio|pay|hours|ore|minutes|minuti|duration|durata|phone|telefono|cap|zip|row|riga)(_|$)/;
export function guessColumns(file, fields) { return matchColumns(file.headers, fields).mapping; }
// The columns that look like marks and are not already something else: the criteria on the scorecard.
export function findCriteria(file, roles) {
  const used = new Set(Object.values(roles).filter(Boolean));
  return file.headers.filter((h) => {
    if (!normalise(h) || used.has(h) || NOT_A_MARK.test(normalise(h))) return false;
    const seen = file.rows.map((r) => text(r[h])).filter(Boolean), marks = seen.map(mark).filter((x) => x !== null);
    return marks.length >= 3 && marks.length >= 0.9 * seen.length && Math.min(...new Set(marks)) >= 0 && Math.max(...new Set(marks)) <= 100 && new Set(marks).size > 1;
  });
}
// Words used as ratings ("Exceeds expectations"): the values, to be put in order by the person.
export function ratingWords(rows, column) {
  if (!column) return [];
  const seen = rows.map((r) => text(r[column])).filter(Boolean), words = seen.filter((v) => mark(v) === null);
  const kinds = [...new Set(words)];
  return words.length > seen.length / 2 && kinds.length <= 12 ? kinds.sort((a, b) => a.localeCompare(b)) : [];
}

// ---- the people -----------------------------------------------------------------------------------------------------------
const key = (v) => text(v).toLowerCase().replace(/\.0$/, "");
const first = (rows, column) => { if (!column) return ""; for (const r of rows) { const v = text(r[column]); if (v) return v; } return ""; };
const r6 = (x) => Math.round(x * 1e6) / 1e6;

// S: { cards, results, roles: { cards, results }, use: [criteria], words: { rating word: number }, best1, outcome: "rating" | "stay", until }
export function read(S) {
  const m = S.roles.cards, rows = S.cards.rows, names = S.use.filter((h) => S.cards.headers.includes(h));
  const note = { doubles: 0, unknown: new Map(), unread: 0, unscored: 0, unmatched: 0, left_unrated: 0, sameFile: false, byHire: false, joined: 0, results: 0 };
  // one group of scorecards per candidate, and per opening when the same person applied to two
  const groups = new Map();
  rows.forEach((r, i) => {
    const who = m.candidate ? key(r[m.candidate]) : "", k = who ? JSON.stringify([who, m.requisition ? key(r[m.requisition]) : ""]) : `row ${i}`;
    (groups.get(k) || groups.set(k, []).get(k)).push(r);
  });
  // how the hires turned out: from their own file, or from the same rows
  const own = S.results, rm = own ? S.roles.results : m, source = own ? own.rows : rows, table = new Map();
  const start = dates(rm.start ? source.map((r) => r[rm.start]) : []), left = dates(rm.left ? source.map((r) => r[rm.left]) : []);
  const words = new Map(Object.entries(S.words || {}).filter(([, v]) => v !== "" && v !== null).map(([w, v]) => [w, Number(v)]));
  const turn = S.best1 ? -1 : 1;
  const resultOf = (r) => {
    const raw = rm.rating ? text(r[rm.rating]) : "", n = raw === "" ? null : words.has(raw) ? words.get(raw) : mark(r[rm.rating]);
    if (raw !== "" && n === null) note.unread++;
    const s = rm.start ? start(r[rm.start]) : null, l = rm.left ? left(r[rm.left]) : null;
    return { rating: n === null ? null : n * turn, start: s, left: l, stay: s && S.until ? stayed(s, l, S.until) : null };
  };
  let link = null;
  if (own && rm.employee_id) {
    for (const r of own.rows) { const k = key(r[rm.employee_id]); if (!k) continue; if (table.has(k)) note.doubles++; else table.set(k, r); }
    note.results = table.size;
    // the hires are joined on whichever code the two files share
    const hits = (c) => (c ? [...groups.values()].filter((g) => table.has(key(first(g, c)))).length : 0);
    link = hits(m.employee_id) >= hits(m.candidate) && m.employee_id ? m.employee_id : m.candidate;
  }
  const isWho = m.gender ? genders(rows.map((r) => r[m.gender])) : null, people = [], cards = [], taken = new Set();
  for (const [id, g] of groups) {
    const scores = [], marks = Object.fromEntries(names.map((n) => [n, []]));
    for (const r of g) {
      const each = names.map((n) => { const v = mark(r[n]); if (v !== null) marks[n].push(v); return v; }).filter((v) => v !== null);
      const total = m.score ? mark(r[m.score]) : null, s = total !== null ? total : each.length ? mean(each) : null;
      if (s !== null) scores.push(s);
      cards.push({ candidate: id, score: s, method: first(g, m.method) });
    }
    const hiredText = first(g, m.hired), said = first(g, m.decision), k = link ? key(first(g, link)) : "", row = own ? table.get(k) : g.find((r) => (rm.rating && text(r[rm.rating])) || (rm.start && text(r[rm.start]))), found = row && resultOf(row);
    if (own && row) taken.add(k);
    const hired = Boolean(found) || YES.test(hiredText) || (!NO.test(hiredText) && (HIRED.test(said) || (!hiredText && Boolean(first(g, m.employee_id)))));
    let passed = PASSED.test(said) ? true : REJECTED.test(said) ? false : null;
    if (said && passed === null && !ASIDE.test(said)) note.unknown.set(said, (note.unknown.get(said) || 0) + 1);
    if (hired) passed = true;
    else if (!m.decision) passed = false;
    if (!scores.length) note.unscored++;
    if (hired && found && found.rating === null && found.left) note.left_unrated++;
    if (hired && own && !row) note.unmatched++;
    people.push({ id, score: scores.length ? r6(mean(scores)) : null, method: first(g, m.method), hired, passed, criteria: Object.fromEntries(names.map((n) => [n, marks[n].length ? mean(marks[n]) : null])),
      ...Object.fromEntries(WITHIN.map((c) => [c, first(g, m[c])])), gender: isWho ? isWho(first(g, m.gender)) : "", age: m.age ? band(first(g, m.age)) : "",
      start: found ? found.start : null, rating: found ? found.rating : null, stay: found ? found.stay : null, result: found ? found[S.outcome === "stay" ? "stay" : "rating"] : null });
  }
  note.byHire = !m.decision;
  note.joined = taken.size;
  note.unscored_hires = people.filter((p) => p.hired && p.score === null).length;
  return { people, cards, names, note };
}
// The last day the dates in the results speak of: until then, who had left is known.
export function lastDay(S) {
  const f = S.results || S.cards, m = S.results ? S.roles.results : S.roles.cards, now = new Date().toISOString().slice(0, 10);
  let last = "";
  for (const h of [m.start, m.left].filter(Boolean)) { const xs = f.rows.map((r) => r[h]), at = dates(xs); for (const x of xs) { const d = at(x); if (d && d <= now && d > last) last = d; } }
  return last;
}
