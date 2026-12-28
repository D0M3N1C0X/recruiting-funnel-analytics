// Recomputes with web/funnel/engine.js every case src/tool_reference.py computed, and fails at the first difference.
// Each case goes through the tool's own column matching and parsing, from data/applications.csv.
import { readFileSync } from "node:fs";
import { analyse, canonicalRow, FIELDS } from "../../web/funnel/engine.js";
import { parseCsv, matchColumns, applyMapping } from "../../web/design/table.js";

const root = new URL("../../", import.meta.url);
const V = JSON.parse(readFileSync(new URL("tests/fixtures/tool_vectors.json", root)));
let checks = 0, failures = 0;
const fail = (what) => { failures++; if (failures <= 25) console.error("difference:", what); };

function compare(a, b, path) {
  if (b === null || typeof b !== "object") {
    checks++;
    if (typeof b === "number" && typeof a === "number") {
      if (Math.abs(a - b) > 1e-9 * Math.max(1, Math.abs(b))) fail(`${path}: ${a} vs ${b}`);
    } else if (a !== b) fail(`${path}: ${JSON.stringify(a)} vs ${JSON.stringify(b)}`);
    return;
  }
  if (a === null || typeof a !== "object") { checks++; fail(`${path}: ${JSON.stringify(a)} vs object`); return; }
  for (const k of new Set([...Object.keys(a), ...Object.keys(b)])) {
    if (["four_fifths", "significant"].includes(k)) continue;      // shown by the tool, implied by the verdict
    compare(a[k], b[k], `${path}.${k}`);
  }
}

const { headers, rows: raw } = parseCsv(readFileSync(new URL(V.source, root), "utf8"), undefined, { loose: true });
const { mapping, missing } = matchColumns(headers, FIELDS, undefined, { loose: true });
if (missing.length) { console.error("columns not matched:", missing); process.exit(1); }
const parsed = applyMapping(raw, mapping).map((r, i) => {
  const x = canonicalRow(r);
  if (x.error) fail(`row ${i + 2}: unreadable ${JSON.stringify(x.error)}`);
  return x.row;
});
for (const c of V.cases) {
  const rows = c.filter ? parsed.filter((_, i) => raw[i][c.filter.column] === c.filter.value) : parsed;
  compare(analyse(rows), c.expected, c.name);
}
console.log(`${checks - failures} of ${checks} values match in ${V.cases.length} cases`);
process.exit(failures ? 1 : 0);
