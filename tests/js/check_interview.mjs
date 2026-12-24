// The Interview check's JavaScript gives Python's answers: on the example files, read as the page reads them, and on
// small invented companies.
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import * as I from "../../web/interview.js";
import { parseCsv } from "../../web/design/table.js";
import { CARD_FIELDS, RESULT_FIELDS, findCriteria, guessColumns, mark, read } from "../../web/read.js";

const at = (p) => new URL(`../../${p}`, import.meta.url), V = JSON.parse(readFileSync(at("tests/fixtures/interview_vectors.json"), "utf8"));
let compared = 0;
function same(a, b, where) {
  if (b === null || typeof b !== "object") {
    compared++;
    if (typeof b === "number") assert.ok(typeof a === "number" && Math.abs(a - b) <= 1e-9 * Math.max(1, Math.abs(b)), `${where}: ${a} is not ${b}`);
    else assert.equal(a, b, where);
  } else { assert.deepEqual(Object.keys(a).sort(), Object.keys(b).sort(), where); for (const k of Object.keys(b)) same(a[k], b[k], `${where}.${k}`); }
}
function analyse(people, sheets, names, columns) {
  const methods = [...new Set(people.map((p) => p.method))].sort(), out = {};
  for (const m of methods) {
    const mine = people.filter((p) => p.method === m), v = I.validity(mine), good = I.goodFrom(mine.filter((p) => p.hired && p.result != null).map((p) => p.result));
    out[m] = { validity: v, within: { department: I.validity(mine, "department"), level: I.validity(mine, "level") }, criteria: I.criteria(mine, names), good, thirds: good === null ? [] : I.thirds(mine, good),
      agreement: I.agreement(sheets.filter((s) => s.method === m)), worth: I.worth(v, 38000, 0.2, 0.4, 1.5, 55, mine.length / Math.max(1, v.hires)) };
  }
  const v = methods.map((m) => out[m].validity);
  return { methods: out, difference: v.length > 1 ? I.difference(v[0], v[1]) : null, passing: I.passing(people, columns), alike: I.alike(people, columns) };
}

const file = (name, fields) => parseCsv(readFileSync(at(name), "utf8"), fields), cards = file("data/interview_cards.csv", CARD_FIELDS), results = file("data/hire_results.csv", RESULT_FIELDS);
const roles = { cards: guessColumns(cards, CARD_FIELDS), results: guessColumns(results, RESULT_FIELDS) }, use = findCriteria(cards, roles.cards);
assert.deepEqual(use, ["problem_solving", "role_knowledge", "working_with_others", "communication", "motivation"]);
const got = read({ cards, results, roles, use, words: {}, outcome: "rating", until: "2026-06-30" });
const people = got.people.map((p) => ({ ...p, gender: { women: "F", men: "M" }[p.gender] ?? "", age_band: p.age }));
same(analyse(people, got.cards, got.names, ["gender", "age_band"]), V.example, "example");
for (const c of V.cases) same(analyse(c.people, c.sheets, c.criteria, ["gender", "age_band"]), c.expected, c.name);
for (const [r, u, n] of V.needed) assert.equal(I.needed(r, u), n);
for (const [a, b, u, n] of V.needed_two) assert.equal(I.neededTwo(a, b, u), n);
for (const [s, l, until, x] of V.stayed) assert.equal(I.stayed(s, l, until), x, `${s} ${l} ${until}`);

// what people type
for (const [v, x] of [["3,5", 3.5], ["4/5", 4], ["4 su 5", 4], ["80%", 80], [2, 2], ["", null], ["buono", null], ["B2", null]]) assert.equal(mark(v), x, String(v));
const small = (text, more = {}) => { const f = parseCsv(text, CARD_FIELDS), r = guessColumns(f, CARD_FIELDS); return read({ cards: f, results: null, roles: { cards: r, results: {} }, use: findCriteria(f, r), words: {}, outcome: "rating", until: "2026-06-30", ...more }); };
const it = small("Codice candidato;Selezionatore;Ascolto;Metodo di lavoro;Esito;Valutazione prestazione;Data assunzione;Data uscita\nA;x;4;3;Assunto;Ottimo;02/01/2025;\nA;y;2;3;Assunto;Ottimo;02/01/2025;\nB;x;5;4;Assunto;Scarso;13/01/2025;20/05/2025\nC;x;1;1,5;Scartato;;;\nD;x;3;3;Boh;;;\n", { words: { Ottimo: "4", Scarso: "1" } });
assert.deepEqual(it.people.map((p) => [p.score, p.hired, p.passed, p.rating, p.stay]), [[3, true, true, 4, 1], [4.5, true, true, 1, 0], [1.25, false, false, null, null], [3, false, null, null, null]]);
assert.deepEqual([...it.note.unknown.keys()], ["Boh"]);
console.log(`Interview check: ${compared.toLocaleString("en-GB")} values equal to Python's`);
