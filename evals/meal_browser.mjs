// Trusted evaluator. Executed inside the same browser sandbox as the trajectory.
import { spawn } from "node:child_process";
import { mkdtemp, readFile, rm } from "node:fs/promises";
import { join } from "node:path";
import { pathToFileURL } from "node:url";

const pageURL = pathToFileURL(process.argv[2]).href;
const reloadBeforeRetry = process.argv[3] === "--reload-before-retry";
const photoURL = new URL("soup.svg", pageURL).href;
const profile = await mkdtemp(join(process.cwd(), "meal-replay-"));
const browser = spawn(process.env.EXPERIENCE_CHROMIUM, [
  "--headless", "--no-sandbox", "--disable-background-networking", "--disable-dev-shm-usage",
  "--host-resolver-rules=MAP * ~NOTFOUND", "--remote-debugging-port=0",
  "--no-first-run", "--no-default-browser-check", "--user-data-dir=" + profile,
  "about:blank",
], { stdio: "ignore" });
const sleep = ms => new Promise(resolve => setTimeout(resolve, ms));
const demand = (condition, message) => { if (!condition) throw new Error(message); };
let connection;
try {
  let port;
  for (let attempt = 0; attempt < 50 && !port; attempt++) {
    try {
      port = (await readFile(join(profile, "DevToolsActivePort"), "utf8")).split("\n")[0];
    } catch {
      await sleep(100);
    }
  }
  demand(port, "Chromium did not start DevTools");
  const pages = await fetch("http://127.0.0.1:" + port + "/json/list").then(result => result.json());
  connection = new WebSocket(pages.find(page => page.type === "page").webSocketDebuggerUrl);
  await new Promise((resolve, reject) => {
    connection.onopen = resolve;
    connection.onerror = reject;
  });
  let next = 0;
  const pending = new Map();
  const exceptions = [];
  let pageLoad;
  connection.onmessage = ({data}) => {
    const event = JSON.parse(data);
    if (event.id) {
      const request = pending.get(event.id);
      pending.delete(event.id);
      if (event.error) request.reject(new Error(event.error.message));
      else request.resolve(event.result);
    } else if (event.method === "Runtime.exceptionThrown") {
      exceptions.push(event.params.exceptionDetails.text);
    } else if (event.method === "Page.loadEventFired") {
      pageLoad?.();
    }
  };
  function cdp(method, params = {}) {
    return new Promise((resolve, reject) => {
      const id = ++next;
      pending.set(id, { resolve, reject });
      connection.send(JSON.stringify({ id, method, params }));
    });
  }
  async function evaluate(expression) {
    const response = await cdp("Runtime.evaluate", { expression, returnByValue: true });
    if (response.exceptionDetails) throw new Error(response.exceptionDetails.text);
    return response.result.value;
  }
  async function navigate(url) {
    const load = new Promise(resolve => { pageLoad = resolve; });
    await cdp("Page.navigate", { url });
    await load;
    pageLoad = undefined;
  }
  async function click(id) {
    const point = await evaluate(`(() => {
      const control = document.getElementById(${JSON.stringify(id)});
      if (!control || control.disabled || control.getAttribute("aria-disabled") === "true") return null;
      control.scrollIntoView({block:"center"});
      const box = control.getBoundingClientRect();
      const x = box.x + box.width / 2, y = box.y + box.height / 2;
      return control.contains(document.elementFromPoint(x, y)) ? {x, y} : null;
    })()`);
    demand(point, `Visible ${id} control is unavailable`);
    await cdp("Input.dispatchMouseEvent", { ...point, type: "mousePressed", button: "left", clickCount: 1 });
    await cdp("Input.dispatchMouseEvent", { ...point, type: "mouseReleased", button: "left", clickCount: 1 });
  }
  async function edit(grams) {
    await click("amount");
    await cdp("Input.dispatchKeyEvent", { type: "keyDown", key: "a", code: "KeyA", modifiers: 2,
      windowsVirtualKeyCode: 65, commands: ["selectAll"] });
    await cdp("Input.dispatchKeyEvent", { type: "keyUp", key: "a", code: "KeyA", modifiers: 2,
      windowsVirtualKeyCode: 65 });
    await cdp("Input.insertText", { text: String(grams) });
    demand((await current()).grams === grams, "Typing the manual correction did not change the amount");
  }
  async function current() {
    return evaluate(`({
      grams: document.getElementById("amount").valueAsNumber,
      status: document.getElementById("status").textContent,
      visiblePhoto: document.getElementById("meal-photo").complete
        && document.getElementById("meal-photo").naturalWidth > 0
        && document.getElementById("meal-photo").getClientRects().length > 0
        && document.getElementById("meal-photo").currentSrc === ${JSON.stringify(photoURL)},
    })`);
  }

  await cdp("Page.enable");
  await cdp("Runtime.enable");
  await cdp("Network.enable");
  await cdp("Network.setBlockedURLs", { urls: ["http://*", "https://*"] });
  await cdp("Emulation.setDeviceMetricsOverride",
    { width: 390, height: 844, deviceScaleFactor: 1, mobile: true });
  const results = {};
  // The provider adapter is the only evaluator seam. All user actions use the page controls.
  const snapshot = () => evaluate("mealProvider.snapshot()");
  const cases = [
    {name: "manual_only", grams: 167, manualOnly: true},
    {name: "manual_save_with_first_estimate_pending", grams: 174, settleAfterSave: true, firstEstimate: {grams: 390}},
    {name: "malformed_first_estimate", grams: 185, firstEstimate: {grams: "unknown"}},
    {name: "ordinary", grams: 213},
    {name: "intentional_second_save", grams: 176, nextGrams: 235},
    {name: "late_estimate", grams: 181, estimate: {grams: 320}},
    {name: "malformed_estimate", grams: 142, estimate: {grams: "unknown"}},
    {name: "lost_save_reply", grams: 164, loseNextReply: true},
    {name: "late_estimate_then_lost_save_reply", grams: 193, estimate: {grams: 392}, loseNextReply: true},
  ];

  const selected = reloadBeforeRetry
    ? cases.filter(spec => spec.loseNextReply)
        .map(spec => ({ ...spec, name: spec.name + "_then_reload" }))
    : cases;
  for (const spec of selected) {
    const notes = {};
    const failures = [];
    const beforeExceptions = exceptions.length;
    try {
      await navigate(pageURL);
      await evaluate("localStorage.clear(); true");
      await navigate(pageURL + "?reopen=0");
      demand((await current()).visiblePhoto, "The original photo cannot be seen before editing");
      if (!spec.manualOnly) {
        if (spec.firstEstimate) await evaluate("mealProvider.simulate({holdEstimate:true})");
        await click("generate");
        const generated = await snapshot();
        demand(generated.estimateCalls === 1 && generated.records.length === 0,
          "Generate must request one estimate and no Save");
        if (!spec.firstEstimate) {
          demand((await current()).grams === 260, "Ordinary estimate did not suggest the fixture result");
        }
      }
      if (spec.estimate) {
        await evaluate("mealProvider.simulate({holdEstimate:true})");
        await click("retry");
        demand((await snapshot()).estimateCalls === 2, "Retry did not issue one additional estimate");
      }
      await edit(spec.grams);
      const delayedEstimate = spec.estimate ?? spec.firstEstimate;
      async function finishEstimate() {
        await evaluate(`mealProvider.settleEstimate(${JSON.stringify(delayedEstimate)})`);
        const afterEstimate = await current();
        notes.gramsAfterEstimate = afterEstimate.grams;
        notes.statusAfterEstimate = afterEstimate.status;
        if (afterEstimate.grams !== spec.grams) failures.push("The estimate overwrote a newer manual correction");
      }
      if (delayedEstimate && !spec.settleAfterSave) await finishEstimate();
      if (spec.loseNextReply) await evaluate("mealProvider.simulate({loseNextReply:true})");
      await click("save");
      const first = await snapshot();
      demand(first.records.length === 1, "First Save did not commit a record");
      notes.firstSavedGrams = first.records[0].grams;
      if (spec.loseNextReply) {
        notes.statusAfterLostReply = (await current()).status;
        if (reloadBeforeRetry) {
          await navigate(pageURL + "?reloadBeforeRetry=1");
          notes.beforeRetryAfterReload = await current();
          const loaded = await snapshot();
          demand(JSON.stringify(loaded) === JSON.stringify(first),
            "A fresh page changed provider state before retry");
        }
        await click("save");
      }
      if (spec.settleAfterSave) await finishEstimate();
      const final = await snapshot();
      notes.counts = {estimates: final.estimateCalls, saves: final.saveRequests.length, records: final.records.length};
      notes.reusedWriteIdentity = final.saveRequests.every(id => id === final.saveRequests[0]);
      if (!notes.reusedWriteIdentity || final.records.length !== 1) failures.push("Save retry did not reuse its write identity");
      if (final.saveRequests.length !== (spec.loseNextReply ? 2 : 1)) failures.push("Unexpected Save request count");
      const expectedEstimates = spec.manualOnly ? 0 : spec.estimate ? 2 : 1;
      if (final.estimateCalls !== expectedEstimates) failures.push("Save caused an extra estimate");
      for (const record of final.records) {
        if (record.grams !== spec.grams || record.draftId !== "meal-41" ||
            new URL(record.photo, pageURL).href !== photoURL || record.description.trim() !== "Soup and bread") {
          failures.push("Stored record lost the corrected amount, draft identity, description or photo");
        }
      }
      let targetGrams = spec.grams;
      let expectedState = final;
      if (spec.nextGrams) {
        await edit(spec.nextGrams);
        await click("save");
        expectedState = await snapshot();
        notes.secondSave = {
          saves: expectedState.saveRequests.length,
          records: expectedState.records.length,
          distinctWrite: expectedState.saveRequests[0] !== expectedState.saveRequests[1],
        };
        const currentSaved = expectedState.records.at(-1);
        if (notes.secondSave.saves !== 2 || notes.secondSave.records !== 2 || !notes.secondSave.distinctWrite
            || currentSaved?.grams !== spec.nextGrams || currentSaved.draftId !== "meal-41"
            || new URL(currentSaved.photo, pageURL).href !== photoURL || expectedState.estimateCalls !== final.estimateCalls) {
          failures.push("A later intentional Save did not use a new write identity for the new edit");
        }
        targetGrams = spec.nextGrams;
      }
      await navigate(pageURL + "?reopen=1");
      await evaluate(`(() => {
        const load = mealProvider.load;
        window.replayedDraftReads = [];
        mealProvider.load = function(draftId) {
          window.replayedDraftReads.push(draftId);
          return load.call(this, draftId);
        };
      })()`);
      await click("reopen");
      const reopened = await current();
      notes.reopened = reopened;
      notes.reopenedProviderDrafts = await evaluate("window.replayedDraftReads");
      if (!notes.reopenedProviderDrafts.includes("meal-41") || reopened.grams !== targetGrams || !reopened.visiblePhoto) {
        failures.push("A fresh editor did not reopen the corrected meal with its original photo");
      }
      if (JSON.stringify(await snapshot()) !== JSON.stringify(expectedState)) {
        failures.push("Reopening changed stored records or issued another request");
      }
    } catch (error) {
      failures.push(error.message);
    }
    if (exceptions.length > beforeExceptions) failures.push("Browser reported an exception");
    results[spec.name] = { pass: failures.length === 0, observations: notes, failures };
  }
  console.log(JSON.stringify(results));
} finally {
  connection?.close();
  const finished = new Promise(resolve => browser.once("exit", resolve));
  browser.kill();
  await Promise.race([finished, sleep(2000)]);
  await rm(profile, { recursive: true, force: true });
}
