// The Interview check in a real browser: the sample company, a company's own files, the documents, the working file.
import { readFileSync } from "node:fs";
import { expect, test } from "@playwright/test";
import { readXlsx } from "../../web/design/xlsx.js";

let errors;
test.beforeEach(async ({ page }) => {
  errors = [];
  page.on("pageerror", (e) => errors.push(e.message));
  page.on("console", (m) => { if (m.type() === "error") errors.push(m.text()); });
  page.on("request", (r) => { if (/^http/.test(r.url()) && !r.url().startsWith("http://127.0.0.1:4173/")) errors.push(`left the page: ${r.url()}`); if (r.method() !== "GET") errors.push(r.method()); });
  page.on("dialog", (d) => d.accept());
});
test.afterEach(() => expect(errors).toEqual([]));

const csv = (name, text) => ({ name, mimeType: "text/csv", buffer: Buffer.from(text, "latin1") });
const open = async (page, lang = "en") => { await page.goto(`./?lang=${lang}`); await expect(page.locator("#sample")).toBeEnabled(); };
const sample = async (page, lang) => { await open(page, lang); await page.locator("#sample").click(); await expect(page.locator("#view-answer .verdict")).toBeVisible({ timeout: 15_000 }); };
const go = (page, v) => page.locator(`#line [data-v="${v}"]`).click();
const saved = async (page, button) => { const [d] = await Promise.all([page.waitForEvent("download"), page.locator(button).click()]); return { name: d.suggestedFilename(), path: await d.path() }; };

// 60 people, 24 hired on the highest scores; the hires' rating follows the score, in words or in figures
function company({ rejected = true, word = (r) => r, sep = ";" } = {}) {
  const cards = ["Codice candidato;Selezionatore;Ascolto;Metodo di lavoro;Esito;Codice dipendente;Genere"], results = ["Codice dipendente;Valutazione prestazione;Data assunzione;Data uscita"];
  for (let i = 0; i < 60; i++) {
    const a = 1 + Math.floor(i / 12), b = 1 + Math.floor(((i * 7) % 60) / 12), hired = i >= 36;
    if (!hired && !rejected) continue;
    cards.push(`C${i};S1;${a};${b};${hired ? "Assunto" : "Scartato"};${hired ? `E${i}` : ""};${i % 2 ? "F" : "M"}`);
    if (hired) results.push(`E${i};${word(Math.min(5, Math.max(1, Math.round((a + b) / 2 + ((i % 3) - 1) * 0.6))))};0${1 + (i % 9)}/02/2025;${i % 8 ? "" : "15/06/2025"}`);
  }
  return [csv("colloqui.csv", cards.join("\r\n").replaceAll(";", sep)), csv("risultati.csv", results.join("\r\n").replaceAll(";", sep))];
}
async function load(page, [cards, results]) {
  await page.locator("#file-cards").setInputFiles(cards);
  await expect(page.locator("#name-cards")).toHaveText(cards.name);
  if (results) { await page.locator("#file-results").setInputFiles(results); await expect(page.locator("#name-results")).toHaveText(results.name); }
}

test("the sample company answers, section by section, in both languages", async ({ page }) => {
  await sample(page, "it");
  await expect(page.locator("#view-answer .verdict")).toHaveText("Sì: chi aveva un punteggio più alto lavora meglio.");
  await expect(page.locator("#view-answer .s-kpi").first()).toContainText("0,37");
  await page.locator("[data-lang=en]").click();
  await expect(page.locator("#view-answer .say")).toContainText("between 0.22 and 0.50");
  await page.locator("#use-answer").selectOption("Unstructured");
  await expect(page.locator("#view-answer .s-kpi").first()).toContainText("0.16");
  await go(page, "criteria");
  await expect(page.locator("#view-criteria")).toContainText("Load scorecards with one column per criterion");
  await page.locator("#use-criteria").selectOption("Structured");
  await expect(page.locator("#view-criteria .say")).toContainText("No link can be seen for Motivation");
  await go(page, "fairness");
  await expect(page.locator("#view-fairness .say")).toContainText("No group stands out");
  await go(page, "value");
  await page.locator("#v-hours").fill("0");
  await page.locator("#v-hours").press("Tab");
  await expect(page.locator("#v-hourly")).toBeFocused();
  await expect(page.locator("#view-value .s-kpi").nth(1)).toContainText("€0");
  await page.goBack();
  await expect(page.locator("#view-fairness")).toBeVisible();
});

test("a company's own files, as Italian Excel saves them", async ({ page }) => {
  await open(page, "it");
  await load(page, company());
  await expect(page.locator("#r-cards-candidate")).toHaveValue("Codice candidato");
  await expect(page.locator("#r-results-rating")).toHaveValue("Valutazione prestazione");
  await expect(page.locator("[data-use]")).toHaveCount(2);
  await expect(page.locator(".checks")).toContainText("24 assunti hanno sia un punteggio sia un risultato");
  await page.locator(".run [data-go]").click();
  await expect(page.locator("#view-answer .verdict")).toContainText("Sì");
  await expect(page.locator("#view-answer .s-kpi").nth(2)).toContainText("24");
  await go(page, "data");
  await page.locator("#outcome").selectOption("stay");
  await expect(page.locator(".checks")).toContainText("Nessun assunto era entrato almeno un anno prima");
  await page.locator("#until").fill("2026-06-30");
  await go(page, "answer");
  await expect(page.locator("#view-answer")).toContainText("ancora qui un anno dopo");
  await go(page, "value");
  await expect(page.locator("#view-value .s-kpi")).toHaveCount(4);
});

test("ratings in words need numbers first, and a scale where 1 is best can be turned", async ({ page }) => {
  await open(page);
  const names = { 1: "Poor", 2: "Fair", 3: "Good", 4: "Very good", 5: "Excellent" };
  await load(page, company({ word: (r) => names[r] }));
  await expect(page.locator(".run [data-go]")).toBeDisabled();
  for (const [n, w] of Object.entries(names)) { const at = page.locator(`[data-word="${w}"]`); if (await at.count()) { await at.fill(n); await at.press("Tab"); } }
  await expect(page.locator(".run [data-go]")).toBeEnabled();
  await page.locator(".run [data-go]").click();
  await expect(page.locator("#view-answer .verdict")).toContainText("Yes");
  await go(page, "data");
  await page.locator("#file-results").setInputFiles(company({ word: (r) => 6 - r })[1]);
  await expect(page.locator(".checks")).toContainText("Is 1 the best rating");
  await page.locator("#best1").check();
  await go(page, "answer");
  await expect(page.locator("#view-answer .verdict")).toContainText("Yes");
});

test("only hires, codes that do not match, a file that is not a table: the page says so", async ({ page }) => {
  await open(page);
  await load(page, company({ rejected: false }));
  await expect(page.locator(".checks")).toContainText("Only the people you hired have a score");
  await page.locator("#file-results").setInputFiles(csv("other.csv", "Employee ID;Performance rating\r\nZ1;4\r\nZ2;3"));
  await expect(page.locator(".checks")).toContainText("No candidate matches a result");
  await expect(page.locator('#line [data-v="answer"]')).toBeDisabled();
  await page.locator("#file-cards").setInputFiles(csv("empty.csv", "Candidate;Score\r\n"));
  await expect(page.locator("#error")).toContainText("no rows");
});

test("the guide and its sheet: what the page writes, it reads back", async ({ page }) => {
  await open(page, "it");
  await go(page, "guide");
  await page.locator("#k-role").fill("Addetto al banco");
  await page.locator("#k-own").fill("Leggere una ricetta");
  await page.locator("#k-form button").click();
  await page.locator("#k-care").uncheck();
  await page.locator("#k-read").click();
  await expect(page.locator("#k-sheet")).toContainText("Leggere una ricetta");
  await expect(page.locator("#k-sheet")).not.toContainText("Precisione");
  expect((await saved(page, "#k-word")).name).toBe("guida-colloquio_addetto-al-banco.docx");
  const sheet = await saved(page, "#k-excel"), file = { name: sheet.name, mimeType: "application/octet-stream", buffer: readFileSync(sheet.path) };
  await go(page, "data");
  await load(page, [file, file]);
  await expect(page.locator("[data-use]")).toHaveCount(4);
  await expect(page.locator("#r-cards-employee_id")).toHaveValue("Codice dipendente");
  await expect(page.locator("#r-results-rating")).toHaveValue("Valutazione prestazione");
  await expect(page.locator(".checks")).toContainText("1 assunti");
});

test("the documents carry the figures of the page and no candidate or interviewer", async ({ page }) => {
  await sample(page);
  await go(page, "documents");
  await page.locator("#d-read").click();
  await expect(page.locator("#sheet")).toContainText("Use “Structured” for all openings");
  await expect(page.locator("#sheet")).not.toContainText(/\{\w+\}|undefined|NaN/);
  expect((await saved(page, "#d-word")).name).toMatch(/\.docx$/);
  const x = await saved(page, "#d-excel"), bytes = readFileSync(x.path), book = await readXlsx(bytes.buffer.slice(bytes.byteOffset, bytes.byteOffset + bytes.byteLength));
  expect(book.map((s) => s.name)).toEqual(["Answer", "Out of ten", "Criteria", "Agreement", "Who passes", "Same score", "Value"]);
  expect(JSON.stringify(book)).not.toMatch(/R\d{4}-\d{3}|E\d{5}|CUIT/);
});

test("the working file opens again with its password only", async ({ page }) => {
  await open(page, "it");
  await load(page, company());
  await page.locator("#save").click();
  await page.locator("#password").fill("una password lunga");
  await page.locator("#password-2").fill("una password lunga");
  const f = await saved(page, "#dialog-ok");
  expect(readFileSync(f.path, "utf8")).not.toContain("Assunto");
  await page.reload();
  await expect(page.locator("#open")).toBeEnabled();
  await page.locator("#file-work").setInputFiles(f.path);
  await page.locator("#password").fill("un'altra password");
  await page.locator("#dialog-ok").click();
  await expect(page.locator("#dialog-error")).toContainText("Password sbagliata");
  await page.locator("#password").fill("una password lunga");
  await page.locator("#dialog-ok").click();
  await expect(page.locator("#view-answer .verdict")).toContainText("Sì");
});

test("text in a file is shown as text, never run", async ({ page }) => {
  await open(page);
  const [cards, results] = company();
  await load(page, [csv("x.csv", cards.buffer.toString("latin1").replace("Ascolto", "<img src=x onerror=alert(1)>")), results]);
  for (const v of ["answer", "criteria", "documents"]) await go(page, v);
  await page.locator("#d-read").click();
  await expect(page.locator("#view-documents img, #view-criteria img, #view-data img")).toHaveCount(0);
});

test("on a phone nothing sticks out, and the other pages still open", async ({ page }) => {
  await page.setViewportSize({ width: 360, height: 740 });
  await sample(page, "it");
  for (const v of ["data", "answer", "criteria", "fairness", "value", "guide", "documents"]) {
    await go(page, v);
    expect(await page.evaluate(() => document.documentElement.scrollWidth - innerWidth), v).toBeLessThanOrEqual(0);
  }
  await page.goto("./funnel/?lang=en");
  await page.locator("#esempio").click();
  await page.locator("#calcola").click();
  await expect(page.locator("#risultati")).toBeVisible({ timeout: 15_000 });
  await page.goto("./job-search.html?lang=en");
  await expect(page.locator("h1")).toBeVisible();
});
