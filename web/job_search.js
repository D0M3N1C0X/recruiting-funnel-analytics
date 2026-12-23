// The job-search funnel: a line-by-line twin of src/job_search.py. tests/js/check_job_search.mjs recomputes every
// case src/job_search.py wrote to tests/fixtures/job_search_vectors.json and fails at the first difference.
export const STAGES = ["shortlisted", "drafted", "ready", "submitted", "screening", "interview", "offer"];
const SENT = STAGES.indexOf("submitted");
export const FUNNEL = ["submitted", "screening", "interview"];
export const OUTCOMES = ["open", "offer", "rejected", "withdrawn", "ghosted"];
const CLOSED = new Set(["rejected", "withdrawn", "ghosted"]);
export const DIMENSIONS = ["channel", "source", "country", "track"];
export const MIN_GROUP = 10, LONG_WAIT_DAYS = 30, ALPHA = 0.05;
const Z95 = 1.959963984540054;

const STAGE_OF = new Map([
  ...STAGES.map((s) => [s, s]),
  ["saved", "shortlisted"], ["wishlist", "shortlisted"], ["salvata", "shortlisted"],
  ["draft", "drafted"], ["bozza", "drafted"], ["pronta", "ready"],
  ["applied", "submitted"], ["sent", "submitted"], ["inviata", "submitted"],
  ["phone screen", "screening"], ["recruiter call", "screening"], ["assessment", "screening"],
  ["interviewing", "interview"], ["colloquio", "interview"],
  ["hired", "offer"], ["accepted", "offer"], ["offerta", "offer"],
]);
const OUTCOME_OF = new Map([
  ...OUTCOMES.map((o) => [o, o]),
  ["", "open"], ["pending", "open"], ["active", "open"], ["in corso", "open"], ["aperta", "open"],
  ["hired", "offer"], ["accepted", "offer"], ["offerta", "offer"],
  ["scartata", "rejected"], ["respinta", "rejected"],
  ["withdrew", "withdrawn"], ["ritirata", "withdrawn"],
  ["no reply", "ghosted"], ["no response", "ghosted"], ["nessuna risposta", "ghosted"],
]);

export const FIELDS = [
  { key: "furthest_stage", required: true, aliases: ["stage", "status", "stato", "fase"] },
  { key: "outcome", aliases: ["result", "esito"] },
  { key: "channel", aliases: ["applied_via", "canale"] },
  { key: "source", aliases: ["board", "site", "fonte"] },
  { key: "country", aliases: ["paese", "nazione"] },
  { key: "track", aliases: ["role_family", "profilo", "ruolo"] },
  { key: "submitted_at", aliases: ["applied_at", "applied_on", "date_applied", "data_invio"] },
  { key: "first_reply_at", aliases: ["replied_at", "first_response", "data_risposta"] },
];

const norm = (v) => String(v ?? "").trim().toLowerCase().replace(/\s+/g, " ");
const text = (v) => { const s = v == null ? null : String(v).trim(); return s || null; };
// A date as whole days since 1970, or null: YYYY-MM-DD, or the day-first 04/06/2026 that Excel in Europe writes when it
// saves a CSV. A time after the date is ignored, as in Python.
function day(v) {
  const s = String(v ?? "").trim(), m = /^(\d{4})-(\d{2})-(\d{2})/.exec(s), e = /^(\d{1,2})[./-](\d{1,2})[./-](\d{4})(?!\d)/.exec(s);
  if (!m && !e) return null;
  const [y, mo, d] = (m ? [m[1], m[2], m[3]] : [e[3], e[2], e[1]]).map(Number);
  const t = Date.UTC(y, mo - 1, d);
  const back = new Date(t);
  if (back.getUTCFullYear() !== y || back.getUTCMonth() !== mo - 1 || back.getUTCDate() !== d) return null;
  return t / 86400000;
}
const isoDay = (n) => new Date(n * 86400000).toISOString().slice(0, 10);

// -> { row } or { error: { field, value } }
export function canonicalRow(r) {
  const rawStage = r.furthest_stage, rawOutcome = r.outcome;
  let stage = STAGE_OF.get(norm(rawStage)) ?? null, outcome = null, assumed = false;
  if (rawOutcome == null) {
    const o = OUTCOME_OF.get(norm(rawStage));
    if (stage === null && CLOSED.has(o)) { stage = "submitted"; outcome = o; assumed = true; }
    else if (stage !== null) outcome = stage === "offer" ? "offer" : "open";
  } else {
    outcome = OUTCOME_OF.get(norm(rawOutcome)) ?? null;
    if (outcome === null) return { error: { field: "outcome", value: rawOutcome } };
    if (stage === null && norm(rawStage) === "" && CLOSED.has(outcome)) { stage = "submitted"; assumed = true; }
  }
  if (stage === null) return { error: { field: "furthest_stage", value: rawStage } };
  if (outcome === "offer") stage = "offer";
  const row = { stage, outcome, assumed, submitted_at: day(r.submitted_at), first_reply_at: day(r.first_reply_at) };
  for (const d of DIMENSIONS) row[d] = text(r[d]);
  return { row };
}

const i = (stage) => STAGES.indexOf(stage);

export function wilson(k, n) {
  if (n === 0) return [null, null];
  const p = k / n, z2 = Z95 * Z95;
  const centre = (p + z2 / (2 * n)) / (1 + z2 / n);
  const half = Z95 * Math.sqrt(p * (1 - p) / n + z2 / (4 * n * n)) / (1 + z2 / n);
  return [centre - half, centre + half];
}

const heard = (r) => i(r.stage) > SENT || r.outcome === "rejected";
const waiting = (r) => r.stage === "submitted" && r.outcome === "open";
function days(r) {
  if (r.submitted_at === null || r.first_reply_at === null) return null;
  const d = r.first_reply_at - r.submitted_at;
  return d >= 0 ? d : null;
}
function median(xs) {
  if (!xs.length) return null;
  const s = [...xs].sort((a, b) => a - b), m = s.length >> 1;
  return s.length % 2 ? s[m] : (s[m - 1] + s[m]) / 2;
}
const rate = (k, n) => (n ? k / n : null);
const count = (xs, f) => xs.reduce((a, x) => a + (f(x) ? 1 : 0), 0);
const replyDays = (rows) => rows.map(days).filter((d) => d !== null);

function summary(sent) {
  const h = count(sent, heard), settled = sent.length - count(sent, waiting);
  const interviews = count(sent, (r) => i(r.stage) >= i("interview"));
  const [low, high] = wilson(interviews, sent.length);
  return { sent: sent.length, heard_back: h, settled, reply_rate: rate(h, settled),
    interviews, interview_rate: rate(interviews, sent.length), ci_low: low, ci_high: high,
    offers: count(sent, (r) => r.stage === "offer"), reply_days_median: median(replyDays(sent)) };
}

export function stages(sent) {
  return FUNNEL.map((s) => {
    const reached = sent.filter((r) => i(r.stage) >= i(s));
    const here = reached.filter((r) => r.stage === s);
    const wentOn = reached.length - here.length;
    const n = Object.fromEntries(OUTCOMES.map((o) => [o, count(here, (r) => r.outcome === o)]));
    return { stage: s, reached: reached.length, went_on: wentOn, rejected: n.rejected, ghosted: n.ghosted,
      withdrew: n.withdrawn, open: n.open, pass_rate: rate(wentOn, reached.length - n.open - n.withdrawn) };
  });
}

const logFactorial = (n) => { let s = 0; for (let k = 2; k <= n; k++) s += Math.log(k); return s; };

export function fisher(k1, n1, k2, n2) {
  const k = k1 + k2, n = n1 + n2;
  const base = logFactorial(k) + logFactorial(n - k) + logFactorial(n1) + logFactorial(n2) - logFactorial(n);
  const p = (x) => Math.exp(base - logFactorial(x) - logFactorial(k - x) - logFactorial(n1 - x) - logFactorial(n2 - k + x));
  const observed = p(k1);
  let sum = 0;
  for (let x = Math.max(0, k - n2); x <= Math.min(k, n1); x++) { const q = p(x); if (q <= observed * (1 + 1e-7)) sum += q; }
  return Math.min(1, sum);
}

export function holm(ps) {
  const order = ps.map((_, k) => k).sort((a, b) => ps[a] - ps[b] || a - b);
  const adj = new Array(ps.length).fill(0);
  let running = 0;
  order.forEach((k, rank) => { running = Math.max(running, Math.min(1, (ps.length - rank) * ps[k])); adj[k] = running; });
  return adj;
}

const byCodePoint = (a, b) => (a < b ? -1 : a > b ? 1 : 0);

export function groups(sent, dim) {
  const known = sent.filter((r) => r[dim] !== null);
  const out = [...new Set(known.map((r) => r[dim]))].sort(byCodePoint).map((key) => {
    const mine = known.filter((r) => r[dim] === key), rest = known.filter((r) => r[dim] !== key);
    const g = { key, ...summary(mine) };
    const kRest = count(rest, (r) => i(r.stage) >= i("interview"));
    g.rest_rate = rate(kRest, rest.length);
    const tested = mine.length >= MIN_GROUP && rest.length >= MIN_GROUP;
    g.p = tested ? fisher(g.interviews, mine.length, kRest, rest.length) : null;
    return g;
  });
  const tested = out.filter((g) => g.p !== null);
  holm(tested.map((g) => g.p)).forEach((a, k) => { tested[k].p_adjusted = a; });
  for (const g of out) {
    if (g.p_adjusted === undefined) g.p_adjusted = null;
    g.reading = g.p === null ? "too_few" : g.p_adjusted < ALPHA ? (g.interview_rate > g.rest_rate ? "higher" : "lower")
      : "no_clear_difference";
  }
  return out;
}

export function analyse(rows) {
  const sent = rows.filter((r) => i(r.stage) >= SENT), before = rows.filter((r) => i(r.stage) < SENT);
  const dates = rows.flatMap((r) => [r.submitted_at, r.first_reply_at]).filter((d) => d !== null);
  const asOf = dates.length ? Math.max(...dates) : null;
  const longWait = count(sent, (r) => waiting(r) && r.first_reply_at === null && r.submitted_at !== null
    && asOf !== null && asOf - r.submitted_at >= LONG_WAIT_DAYS);
  const d = replyDays(sent);
  const g = {};
  for (const dim of DIMENSIONS) if (sent.some((r) => r[dim] !== null)) g[dim] = groups(sent, dim);
  return {
    n: rows.length, assumed: count(rows, (r) => r.assumed),
    preparing: count(before, (r) => r.outcome === "open"),
    dropped_before_sending: count(before, (r) => r.outcome !== "open"),
    as_of: asOf === null ? null : isoDay(asOf),
    summary: summary(sent),
    waiting: count(sent, waiting), long_wait: longWait, ghosted: count(sent, (r) => r.outcome === "ghosted"),
    reply_days: { count: d.length, median: median(d) },
    stages: stages(sent), groups: g,
  };
}
