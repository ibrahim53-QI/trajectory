// Run through backend/tests/browser_goals.py so every write uses the disposable server.
import assert from "node:assert/strict";
import { chromium } from "playwright-core";

const [, , phase, marker] = process.argv;
assert.match(marker, /^trajectory_test_[a-f0-9]{32}$/);
const api = "http://127.0.0.1:8000";
const web = "http://127.0.0.1:3000";
const browser = await chromium.launch({ channel: "chrome", headless: true });
try {
  const mobile = phase === "restart";
  const page = await browser.newPage({
    viewport: mobile ? { width: 390, height: 844 } : { width: 1366, height: 900 },
    reducedMotion: mobile ? "reduce" : "no-preference",
    serviceWorkers: "block",
  });
  page.setDefaultTimeout(10000);
  const errors = [];
  page.on("pageerror", (error) => errors.push(error.message));
  const button = (name) => page.getByRole("button", { name, exact: true });
  const visible = (label) => page.getByText(label, { exact: true }).waitFor();
  const card = page.getByRole("region", { name: "Career goal" });
  let firstRead = true;
  let failSave = phase === "create";
  let failSkills = !mobile;
  let malformedGoals = !mobile;
  const catalog = page.getByRole("region", { name: "Explore career roles" });
  const catalogSkill = (name) => catalog.getByText(name, { exact: true }).waitFor();
  const role = (name) => catalog.getByRole("button", { name, exact: true });
  await page.route("**/*", async (route) => {
    const request = route.request();
    const { origin, pathname } = new URL(request.url());
    if (origin === web) return route.continue();
    if (origin !== api || !pathname.startsWith("/api/v1/")) return route.abort();
    if (request.method() === "GET" && pathname.startsWith("/api/v1/roles")) {
      if (failSkills && pathname.endsWith("/skills")) {
        failSkills = false;
        return route.fulfill({ status: 503, json: { detail: "Database unavailable" } });
      }
      return route.continue();
    }
    if (!pathname.startsWith("/api/v1/goals")) return route.abort();
    // Refuse to exercise another API even if the default port was already occupied.
    const schema = await (await fetch(api + "/openapi.json")).json();
    assert.equal(schema.info.title, marker);
    if (firstRead && request.method() === "GET") {
      firstRead = false;
      await visible("Loading career goal…");
      if (!mobile) return route.abort();
    }
    if (request.method() === "POST") {
      await visible("Saving…");
      assert.equal(await button("Saving…").isDisabled(), true);
      if (failSave) {
        failSave = false;
        return route.abort();
      }
    }
    if (malformedGoals && request.method() === "GET") {
      malformedGoals = false;
      return route.fulfill({ json: { unexpected: true } });
    }
    return route.continue();
  });
  await page.goto(web, { waitUntil: "domcontentloaded" });
  if (!mobile) {
    await catalog.getByText(/Database unavailable/).waitFor();
    await button("Retry skills").click();
    await catalogSkill("HTTP APIs");
    await card.getByText(/Could not reach/).waitFor();
    await button("Retry").click();
    await card.getByText(/Unexpected goals response/).waitFor();
    await button("Retry").click();
    await button("Configure career goal").click();
    await button("Save goal").click();
    assert.equal(await page.locator("form:invalid").count(), 1);
    await page.getByLabel("Goal title").fill("Ship a portfolio");
    await page.getByLabel("Target role").fill("Backend engineer");
    await page.getByLabel("Hours per week").fill("6.5");
    await page.getByLabel("Target date").fill("2099-05-01");
    await page.getByLabel("Description (optional)").fill("Design a useful API.");
    await button("Save goal").click();
    await page.getByRole("alert").waitFor();
    assert.equal(await page.getByLabel("Goal title").inputValue(), "Ship a portfolio");
    await button("Save goal").click();
    await visible("Career goal saved.");
    await page.reload();
    await visible("Ship a portfolio");
    await visible("Backend engineer");
    await visible("Design a useful API.");
    assert.match(await card.innerText(), /6.5 hours/);
    assert.equal(await card.locator("time").getAttribute("datetime"), "2099-05-01");
    await button("Edit goal").focus();
    await page.keyboard.press("Enter");
    await page.getByLabel("Goal title").fill("Launch my API");
    await page.getByRole("combobox", { name: "Status" }).selectOption("paused");
    await button("Save changes").click();
    await visible("Changes saved.");
    await visible("PAUSED");
    await role("Data Analyst").click();
    await catalogSkill("Data visualization");
    await catalog.getByText(/high priority/i).first().waitFor();
    await button("Use as target role").click();
    assert.equal(await page.getByLabel("Target role").inputValue(), "Data Analyst");
    await button("Cancel").click();
    await visible("Backend engineer");
    await button("Use as target role").click();
    await button("Save changes").click();
    await visible("Linked to your current goal");
    await page.reload();
    await visible("Linked to your current goal");
    await catalogSkill("Data visualization");
    await card.getByText("Data Analyst").waitFor();
    console.log("PASS loading, read failure, retry, validation, save failure, creation, refresh, keyboard edit and pause");
  } else {
    await visible("Launch my API");
    await visible("Linked to your current goal");
    await catalogSkill("Data visualization");
    await visible("PAUSED");
    await button("Edit goal").click();
    await page.getByRole("combobox", { name: "Status" }).selectOption("active");
    await button("Save changes").click();
    await visible("ACTIVE");
    await button("Edit goal").click();
    await page.getByRole("combobox", { name: "Status" }).selectOption("completed");
    await button("Complete goal").click();
    await visible("COMPLETED");
    await button("Set a new goal").click();
    await page.getByLabel("Goal title").fill("Second goal");
    await page.getByLabel("Target role").fill("Data engineer");
    await page.getByLabel("Hours per week").fill("5");
    await page.getByLabel("Target date").fill("2099-06-01");
    await button("Save goal").click();
    await visible("Second goal");
    await button("Edit goal").click();
    await page.getByRole("combobox", { name: "Status" }).selectOption("archived");
    await button("Archive goal").click();
    await visible("ARCHIVED");
    await page.reload();
    await visible("Second goal");
    await visible("ARCHIVED");
    await button("Set a new goal").waitFor();
    await page.getByText("Previous goals (1)").click();
    await visible("Launch my API");
    page.once("dialog", (dialog) => dialog.dismiss());
    await button("Delete goal").click();
    await visible("Second goal");
    page.once("dialog", (dialog) => dialog.accept());
    await button("Delete previous goal").click();
    await page.getByText("Launch my API").waitFor({ state: "detached" });
    page.once("dialog", (dialog) => dialog.accept());
    await button("Delete goal").click();
    await button("Configure career goal").waitFor();
    await page.reload();
    await button("Configure career goal").waitFor();
    await role("Frontend Engineer").click();
    await catalogSkill("Web accessibility");
    await button("Use as target role").click();
    await page.getByLabel("Goal title").fill("Accessible site");
    await page.getByLabel("Hours per week").fill("4");
    await page.getByLabel("Target date").fill("2099-05-01");
    await button("Save goal").click();
    await visible("Linked to your current goal");
    await page.reload();
    await catalogSkill("Web accessibility");
    await visible("Linked to your current goal");
    await visible("Accessible site");
    assert.equal(await page.evaluate(() => document.documentElement.scrollWidth <= window.innerWidth), true);
    console.log("PASS restarts, narrow layout, reduced motion, resume, completion, replacement, archive, history, deletion and role selection");
  }
  assert.deepEqual(errors, []);
} finally {
  await browser.close();
}
