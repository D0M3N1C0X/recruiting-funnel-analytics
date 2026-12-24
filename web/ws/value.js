// Section 5: what the interview is worth against what it costs, from figures the person can change. The results are drawn
// apart from the fields, so a field keeps the cursor while its figures change.
import { money } from "../charts.js";

const TYPICAL = 0.42;
export const more = (A) => { const v = A.byRating(), V = A.S.value; return v.link !== null && v.zbar > 0 && v.link < TYPICAL - 0.02 ? (TYPICAL - v.link) * v.zbar * ((V.low + V.high) / 2) * V.pay : null; };
function results(A) {
  const { t, esc, $ } = A, v = A.byRating(), w = A.worth(), extra = more(A);
  const why = v.link === null ? t(v.verdict === "few" ? "vaRating" : "v_flat") : v.u === null ? t("vaNone") : t("vaAgainst");
  $("v-out").innerHTML = `${w ? `<div class="s-kpis">${[[t("kWorth"), A.money(w.value), t("kWorthSub", { a: A.money(w.lo), b: A.money(w.hi) }), true], [t("kCost"), A.money(w.cost), t("kCostSub", { n: A.n(A.perHire(), 1) })], [t("kEven"), A.n(w.even, 2), t("kEvenSub", { a: A.n(w.even_low, 2), b: A.n(w.even_high, 2) })], [t("kYear"), A.money((w.value - w.cost) * A.pace()), t("kYearSub", { n: A.n(A.pace()) })]].map(([k, x, s, on]) => `<div class="s-kpi ${on ? "is-lead" : ""}"><div class="k">${esc(k)}</div><div class="v">${esc(x)}</div><small>${esc(s)}</small></div>`).join("")}</div>
  <div class="s-card"><h2>${esc(t("vaChart"))}</h2><p class="s-sub">${esc(t("vaChartSub"))}</p>${money({ lo: w.lo, value: w.value, hi: w.hi, cost: w.cost, costLabel: `${t("vaCost")}: ${A.money(w.cost)}`, fmt: (x) => A.money(x), title: t("vaChart"), esc })}
    ${w.lo < 0 ? `<p class="warn">${esc(t("vaUnsure"))}</p>` : ""}${extra ? `<p>${esc(t("vaIf", { x: A.money(extra) }))}</p>` : ""}<p class="note">${esc(t("vaNote"))}</p></div>` : `<div class="s-card empty"><p>${esc(why)}</p></div>`}`;
}
export function render(A) {
  const { t, esc, $ } = A, V = A.S.value;
  const field = (k, value, label, unit, help, step, max) => `<div class="s-field"><label for="v-${k}">${esc(label)}</label><span class="unit"><input type="number" id="v-${k}" data-k="${k}" value="${value}" min="0" ${max ? `max="${max}"` : ""} step="${step}"><span>${unit}</span></span>${help ? `<small>${esc(help)}</small>` : ""}</div>`;
  $("view-value").innerHTML = `<h1 class="view-title">${esc(t("vaTitle"))}</h1><p class="view-sub">${esc(t("vaSub"))}</p>${A.picker()}
  <div class="s-card"><div class="s-fields by-three">${field("pay", V.pay, t("iPay"), "€", "", 500)}${field("low", Math.round(V.low * 100), t("iLow"), "%", t("iLowH"), 1, 100)}${field("high", Math.round(V.high * 100), t("iHigh"), "%", t("iLowH"), 1, 100)}${field("hours", V.hours, t("iHours"), "h", t("iHoursH"), 0.25)}${field("hourly", V.hourly, t("iHourly"), "€", "", 1)}${field("year", A.pace(), t("iYear"), "", "", 1)}</div></div>
  <div id="v-out"></div>`;
  results(A);
  A.wirePicker();
  $("view-value").querySelectorAll("[data-k]").forEach((s) => s.addEventListener("input", () => {
    const k = s.dataset.k, x = Number(s.value);
    if (s.value === "" || !(x >= 0)) return;
    if (k === "year") A.S.pace = Math.round(x) || null;
    else if (k === "low" || k === "high") V[k] = Math.min(1, x / 100);
    else V[k] = x;
    A.changed(); results(A);
  }));
}
