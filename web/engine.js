// The recruiting funnel check: a line-by-line twin of src/funnel.py, src/fairness.py and the yield part of
// src/sources.py. tests/js/check_engine.mjs recomputes every case src/tool_reference.py computed and fails at the
// first difference.
export const STAGES = ["Applied", "CV screen", "Phone screen", "Interview", "Offer", "Hired"];
export const DECIDED_AT = ["CV screen", "Phone screen", "Interview"];
export const AGE_BANDS = ["Under 30", "30-49", "50+"];
export const DIMENSIONS = { gender: ["F", "M"], age_band: AGE_BANDS, career_break: [0, 1] };
export const LABELS = { F: "Women", M: "Men", 0: "No career break", 1: "Career break", "Under 30": "Under 30", "30-49": "30-49", "50+": "50+" };
export const FOUR_FIFTHS = 0.8, ALPHA = 0.05;
const REJECTED = new Set(["Rejected", "Not selected"]);
const WITHDREW = new Set(["Withdrew", "Declined offer"]);
export const OUTCOMES = ["Rejected", "Withdrew", "Not selected", "Declined offer", "Hired"];

export const FIELDS = [
  { key: "furthest_stage", required: true, aliases: ["stage", "last_stage", "current_stage", "fase", "fase_raggiunta", "etap"] },
  { key: "outcome", required: true, aliases: ["status", "result", "disposition", "esito", "stato", "wynik"] },
  { key: "source", aliases: ["channel", "candidate_source", "fonte", "canale", "zrodlo"] },
  { key: "gender", aliases: ["sex", "genere", "sesso", "plec"] },
  { key: "age_band", aliases: ["age_group", "fascia_eta", "eta", "age"] },
  { key: "career_break", aliases: ["cv_gap", "gap", "interruzione_carriera", "pausa"] },
  { key: "level", aliases: ["job_level", "grade", "livello"] },
  { key: "department", aliases: ["dept", "function", "reparto", "funzione"] },
];

// ---------------------------------------------------------------- reading one row of an export
const norm = (s) => String(s ?? "").trim().toLowerCase();
const STAGE_OF = new Map(STAGES.map((s) => [norm(s), s]));
const OUTCOME_OF = new Map(OUTCOMES.map((s) => [norm(s), s]));
const GENDER_OF = new Map([["f", "F"], ["female", "F"], ["woman", "F"], ["donna", "F"], ["m", "M"], ["male", "M"], ["man", "M"], ["uomo", "M"]]);
const BREAK_OF = new Map([["1", 1], ["yes", 1], ["true", 1], ["si", 1], ["sì", 1], ["0", 0], ["no", 0], ["false", 0], ["", null]]);

export function ageBand(v) {
  const s = String(v ?? "").trim();
  if (AGE_BANDS.includes(s)) return s;
  const n = Number(s);
  if (s !== "" && Number.isFinite(n)) return n < 30 ? "Under 30" : n < 50 ? "30-49" : "50+";
  return null;
}

// -> { row } or { error: { field, value } }
export function canonicalRow(r) {
  const stage = STAGE_OF.get(norm(r.furthest_stage));
  if (!stage) return { error: { field: "furthest_stage", value: r.furthest_stage } };
  const outcome = OUTCOME_OF.get(norm(r.outcome));
  if (!outcome) return { error: { field: "outcome", value: r.outcome } };
  return { row: {
    furthest_stage: stage, outcome,
    source: r.source == null ? null : String(r.source).trim() || null,
    gender: GENDER_OF.get(norm(r.gender)) ?? (r.gender == null ? null : String(r.gender).trim() || null),
    age_band: r.age_band == null ? null : ageBand(r.age_band),
    career_break: r.career_break == null ? null : (BREAK_OF.get(norm(r.career_break)) ?? null),
    level: r.level == null ? null : String(r.level).trim() || null,
    department: r.department == null ? null : String(r.department).trim() || null,
  } };
}

// ---------------------------------------------------------------- statistics
export function erfc(x) {
  // complementary error function to near machine precision: series for small x, continued fraction beyond
  const z = Math.abs(x);
  let r;
  if (z < 2.5) {
    let sum = z, term = z, k = 0;
    while (Math.abs(term) > 1e-17 * Math.abs(sum)) { k++; term *= -z * z / k; sum += term / (2 * k + 1); }
    r = 1 - 2 / Math.sqrt(Math.PI) * sum;
  } else {
    let f = 0;
    for (let k = 60; k >= 1; k--) f = (k / 2) / (z + f);
    r = Math.exp(-z * z) / Math.sqrt(Math.PI) / (z + f);
  }
  return x < 0 ? 2 - r : r;
}

export function twoProportionP(k1, n1, k2, n2) {
  if (Math.min(n1, n2) === 0) return null;
  const p = (k1 + k2) / (n1 + n2);
  const se = Math.sqrt(p * (1 - p) * (1 / n1 + 1 / n2));
  return se === 0 ? null : erfc(Math.abs(k1 / n1 - k2 / n2) / se / Math.SQRT2);
}

export function holm(ps) {
  const order = ps.map((_, i) => i).sort((a, b) => ps[a] - ps[b] || a - b);
  const adj = new Array(ps.length).fill(0);
  let running = 0;
  order.forEach((i, rank) => { running = Math.max(running, Math.min(1, (ps.length - rank) * ps[i])); adj[i] = running; });
  return adj;
}

// ---------------------------------------------------------------- the analysis
const idx = Object.fromEntries(STAGES.map((s, i) => [s, i]));

export function stages(rows) {
  const reached = STAGES.map((_, i) => rows.filter((r) => idx[r.furthest_stage] >= i).length);
  return STAGES.slice(0, -1).map((s, i) => {
    const here = rows.filter((r) => r.furthest_stage === s);
    return { stage: s, reached: reached[i], went_on: reached[i + 1],
      rejected: here.filter((r) => REJECTED.has(r.outcome)).length,
      withdrew: here.filter((r) => WITHDREW.has(r.outcome)).length,
      pass_rate: reached[i] ? reached[i + 1] / reached[i] : null };
  });
}

// One entry per candidate and stage the employer decided on: passed or rejected; withdrawals left out.
export function decisions(rows) {
  const out = [];
  for (const s of DECIDED_AT) {
    const i = idx[s];
    for (const r of rows) {
      const f = idx[r.furthest_stage];
      if (f < i) continue;
      const passed = f > i;
      if (passed || !WITHDREW.has(r.outcome)) out.push({ r, stage: s, passed: passed ? 1 : 0 });
    }
  }
  return out;
}

export function screen(rows) {
  const d = decisions(rows);
  const out = [];
  for (const s of DECIDED_AT) {
    const ds = d.filter((x) => x.stage === s);
    for (const [dim, groups] of Object.entries(DIMENSIONS)) {
      const g = groups.map((grp) => {
        const m = ds.filter((x) => x.r[dim] === grp);
        const sum = m.reduce((a, x) => a + x.passed, 0);
        return { grp, sum, count: m.length, rate: m.length ? sum / m.length : null };
      });
      const valid = g.filter((x) => x.rate !== null);
      if (!valid.length) continue;
      const top = valid.reduce((a, b) => (b.rate > a.rate ? b : a));
      for (const x of g) {
        out.push({ stage: s, dimension: dim, group: LABELS[x.grp], decided: x.count, passed: x.sum, rate: x.rate,
          reference: LABELS[top.grp], impact_ratio: x.rate === null ? null : x.rate / top.rate,
          p: x === top || x.rate === null ? null : twoProportionP(x.sum, x.count, top.sum, top.count) });
      }
    }
  }
  const tested = out.filter((t) => t.p !== null);
  holm(tested.map((t) => t.p)).forEach((a, k) => { tested[k].p_adjusted = a; });
  for (const t of out) {
    if (t.p === null) t.p_adjusted = null;
    const ff = t.impact_ratio !== null && t.impact_ratio < FOUR_FIFTHS;
    const sig = t.p_adjusted !== null && t.p_adjusted < ALPHA;
    t.four_fifths = ff; t.significant = sig;
    t.verdict = ff && sig ? "Gap: below four-fifths and beyond chance" : ff ? "Below four-fifths, within chance"
      : sig ? "Beyond chance, above four-fifths" : "No gap";
  }
  return out;
}

// Applicants, hires, applicants per hire and the CV screen pass rate, by a column (source, level, department).
export function yields(rows, by) {
  const keys = [...new Set(rows.map((r) => r[by]).filter((v) => v !== null))].sort();
  return keys.map((k) => {
    const a = rows.filter((r) => r[by] === k);
    const hires = a.filter((r) => r.outcome === "Hired").length;
    const passed = a.filter((r) => idx[r.furthest_stage] > 1).length;
    const rejected = a.filter((r) => r.furthest_stage === "CV screen" && r.outcome === "Rejected").length;
    return { key: k, applicants: a.length, hires, per_hire: hires ? a.length / hires : null,
      cv_pass_rate: passed + rejected ? passed / (passed + rejected) : null };
  });
}

export function analyse(rows) {
  const has = (f) => rows.some((r) => r[f] !== null && r[f] !== undefined);
  return {
    n: rows.length, hires: rows.filter((r) => r.outcome === "Hired").length,
    stages: stages(rows), screen: screen(rows),
    sources: has("source") ? yields(rows, "source") : [],
    levels: has("level") ? yields(rows, "level") : [],
    departments: has("department") ? yields(rows, "department") : [],
  };
}
