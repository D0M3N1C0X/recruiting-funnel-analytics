// The staff list kept on this device by another HR tool: here it brings only codes, dates and a rating.
import { expect, test } from "@playwright/test";

const PASSWORD = "a long password";
const cards = ["Candidate code;Overall score;Outcome;Employee ID", ...Array.from({ length: 50 }, (_, i) => `C${i};${1 + (i % 25) / 6};${i % 25 >= 13 ? "Hired" : "Rejected"};${i % 25 >= 13 ? `ZX${i}` : ""}`)].join("\r\n");
async function keep(page, ids) {
  await page.goto("./?lang=en");
  await page.evaluate(async ([password, withIds]) => {
    const { keep } = await import("./shelf/shelf.js");
    const headers = [...(withIds ? ["Employee ID"] : []), "Department", "Hire date", "Exit date", "Performance rating", "Salary"];
    const rows = Array.from({ length: 50 }, (_, i) => ({ "Employee ID": `ZX${i}`, Department: "Sales", "Hire date": `2024-0${1 + (i % 9)}-01`, "Exit date": i % 9 ? "" : "2024-12-01", "Performance rating": 1 + Math.floor((i % 25) / 6), Salary: 30000 }));
    await keep({ name: "staff.xlsx", company: "Rossi", table: { headers, rows, decimalComma: false }, mapping: withIds ? { employee_id: "Employee ID" } : {}, extra: ["Performance rating"], answers: { snapshot: "2026-11-30" } }, password);
  }, [PASSWORD, ids]);
  await page.reload();
  await expect(page.locator("#shelf")).toHaveAttribute("data-state", "kept");
  await page.locator("#file-cards").setInputFiles({ name: "cards.csv", mimeType: "text/csv", buffer: Buffer.from(cards) });
  await page.locator("#shelf [data-shelf=use]").click();
  await page.locator("#shelf-pass").fill(PASSWORD);
  await page.locator("#shelf-ok").click();
}

test("the staff list gives the results", async ({ page }) => {
  await keep(page, true);
  await expect(page.locator("#shelf")).toHaveAttribute("data-state", "here");
  await expect(page.locator("#name-results")).toHaveText("staff.xlsx");
  await expect(page.locator("#until")).toHaveValue("2026-11-30");
  await expect(page.locator("#r-results-rating")).toHaveValue("Performance rating");
  expect(await page.locator("#r-results-rating option").allTextContents()).not.toContain("Salary");
  await page.locator(".run [data-go]").click();
  await expect(page.locator("#view-answer .verdict")).toContainText("Yes");
});

test("a list without employee codes cannot be matched, and the page says so", async ({ page }) => {
  await keep(page, false);
  await expect(page.locator("#error")).toContainText("no employee codes");
  await expect(page.locator("#name-results")).toHaveText("");
});
