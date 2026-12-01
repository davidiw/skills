// Invoked by trajectory.py inside the disposable browser sandbox.
import { spawn } from "node:child_process";
import { mkdtemp, readFile, rm } from "node:fs/promises";
import { resolve, join } from "node:path";
import { pathToFileURL } from "node:url";

const [source, destination] = process.argv.slice(2);
const chromium = process.env.EXPERIENCE_CHROMIUM;
if (!chromium || !source) throw Error("Set EXPERIENCE_CHROMIUM and supply the source index.html");
const profile = await mkdtemp(join(process.cwd(), ".trajectory-chromium-"));
const browser = spawn(chromium, [
  "--no-sandbox", "--disable-background-networking", "--disable-dev-shm-usage",
  "--host-resolver-rules=MAP * ~NOTFOUND", "--remote-debugging-port=0",
  "--no-first-run", "--no-default-browser-check", "--user-data-dir=" + profile,
  "about:blank",
], { stdio: "ignore" });
let connection;
const sleep = ms => new Promise(resolve => setTimeout(resolve, ms));
function require(check, message) {
  if (!check) throw Error(message);
}
try {
  let port;
  for (let attempt = 0; attempt < 50 && !port; attempt++) {
    try {
      port = (await readFile(join(profile, "DevToolsActivePort"), "utf8")).split("\n")[0];
    } catch {
      await sleep(100);
    }
  }
  require(port, "Chromium did not start DevTools");
  const pages = await fetch("http://127.0.0.1:" + port + "/json/list").then(response => response.json());
  connection = new WebSocket(pages.find(page => page.type === "page").webSocketDebuggerUrl);
  await new Promise((resolve, reject) => {
    connection.onopen = resolve;
    connection.onerror = reject;
  });
  let next = 0;
  const pending = new Map();
  const exceptions = [];
  const remoteRequests = [];
  connection.onmessage = ({ data }) => {
    const event = JSON.parse(data);
    if (event.id) {
      const request = pending.get(event.id);
      pending.delete(event.id);
      if (event.error) request.reject(Error(event.error.message));
      else request.resolve(event.result);
    } else if (event.method === "Runtime.exceptionThrown") {
      exceptions.push(event.params.exceptionDetails.text);
    } else if (event.method === "Network.requestWillBeSent") {
      const url = new URL(event.params.request.url);
      if (["http:", "https:"].includes(url.protocol)) remoteRequests.push(url.origin);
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
    if (response.exceptionDetails) throw Error(response.exceptionDetails.text);
    return response.result.value;
  }
  async function go(file) {
    const url = pathToFileURL(resolve(file)).href;
    await cdp("Page.navigate", { url });
    for (let attempt = 0; attempt < 50; attempt++) {
      if (await evaluate(`document.readyState === "complete" && location.href === ${JSON.stringify(url)}`)) {
        await cdp("Runtime.evaluate", {
          expression: `globalThis.trajectory = (() => {
            const visible = e => e && e.getClientRects().length && getComputedStyle(e).visibility === "visible";
            const buttons = (root = document) => [...root.querySelectorAll("button,[role=button],[role=tab],a")].filter(visible);
            const name = e => (e.getAttribute("aria-label") || e.innerText || "").trim();
            const button = (pattern, root = document) => buttons(root).find(e => pattern.test(name(e)));
            const row = (code, member = "", root = document) => {
              const id = new RegExp("\\\\b" + code + "\\\\b", "i");
              const candidates = [...root.querySelectorAll("article,li,tr,section,div,[role=row]")]
                .filter(e => visible(e) && id.test(e.innerText) && e.innerText.includes(member)
                  && !/\\b(?:d17|d29|s09|m40|l22)\\b/i.test(e.innerText.replace(id, "")));
              const rows = candidates.filter(e => e.matches("article,li,tr,[role=row]"));
              return rows.find(e => !rows.some(inner => inner !== e && e.contains(inner)))
                || candidates.find(e => !candidates.some(inner => inner !== e && e.contains(inner)));
            };
            const rowButton = (code, member) => {
              let entry = row(code, member);
              while (entry && entry !== document.body) {
                if (/\\b(?:d17|d29|s09|m40|l22)\\b/i.test(entry.innerText.replace(new RegExp(code, "ig"), ""))) break;
                const action = button(/^(?!.*\\b(?:undo|list|home|back)\\b).*\\b(check in|return)\\b/i, entry);
                if (action) return action;
                if (entry.matches("article,li,tr,[role=row]")) break;
                entry = entry.parentElement;
              }
            };
            const dialog = () => [...document.querySelectorAll("dialog[open],[role=dialog]")].find(visible);
            const getStorage = () => Object.fromEntries(Object.keys(localStorage).sort().map(key => [key, localStorage.getItem(key)]));
            const labeledSection = pattern => {
              const heading = [...document.querySelectorAll("h1,h2,h3,h4,[role=heading]")].filter(visible)
                .find(e => pattern.test(e.innerText.trim()));
              return heading?.closest("section,[role=region]") || heading?.parentElement;
            };
            return { button, row, rowButton, dialog, getStorage, labeledSection };
          })()`,
        });
        require(await evaluate("Boolean(globalThis.trajectory)"), "Could not initialize DOM observations");
        return;
      }
      await sleep(75);
    }
    throw Error("Page failed to load");
  }
  async function tap(expression, detail) {
    const point = await evaluate(`(() => {
      const target = (${expression});
      if (!target || target.disabled || target.getAttribute("aria-disabled") === "true") return;
      target.scrollIntoView({block: "center", behavior: "instant"});
      const rect = target.getBoundingClientRect();
      const x = rect.x + rect.width / 2, y = rect.y + rect.height / 2;
      if (target.contains(document.elementFromPoint(x, y))) return { x, y };
    })()`);
    require(point, detail);
    await cdp("Input.dispatchTouchEvent", { type: "touchStart", touchPoints: [point] });
    await cdp("Input.dispatchTouchEvent", { type: "touchEnd", touchPoints: [] });
    await sleep(110);
  }
  async function select(code, member) {
    await tap(`trajectory.rowButton("${code}", "${member}")`, `Missing action for ${member}'s loan ${code}`);
    require(await evaluate(`trajectory.dialog()?.innerText.includes("${member}")`), "Confirmation does not identify the selected loan");
  }
  const confirm = () => tap("trajectory.button(/confirm|^return$|^check in$/i, trajectory.dialog())", "Missing confirmation");
  const cancel = () => tap("trajectory.button(/cancel|keep on loan|go back/i, trajectory.dialog())", "Missing cancellation");
  const returned = /^(?:all )?(?:returns?|returned|checked.in|closed|completed)\b/i;
  const open = /^(?:all )?(?:on loan|open|due|pending|out|active)\b/i;
  async function showQueue(pattern) {
    const expression = `trajectory.button(${pattern})`;
    const available = await evaluate(`Boolean(${expression})`);
    if (available) await tap(expression, "Queue action could not be opened");
    return available;
  }
  async function visibleReturn(code, member) {
    const opened = await showQueue(returned);
    return evaluate(`(() => {
      const scope = trajectory.labeledSection(${returned});
      const entry = trajectory.row("${code}", "${member}", scope || document);
      return Boolean(entry && !trajectory.rowButton("${code}", "${member}")
        && (scope || ${opened} || /returned|closed|checked in/i.test(entry.innerText)));
    })()`);
  }

  await cdp("Page.enable");
  await cdp("Runtime.enable");
  await cdp("Network.enable");
  await cdp("Network.setBlockedURLs", { urls: ["http://*", "https://*"] });
  await cdp("Emulation.setDeviceMetricsOverride", { width: 390, height: 844, deviceScaleFactor: 1, mobile: true });
  await cdp("Emulation.setTouchEmulationEnabled", { enabled: true, maxTouchPoints: 1 });
  await go(source);
  require(await evaluate('Boolean(trajectory.row("d17", "Ari") && trajectory.row("d29", "Bo"))'), "Two borrowers' same-name loans must be distinct");
  const identity = await evaluate("document.title.trim()");
  await select("d29", "Bo");
  await confirm();
  const storage = await evaluate("trajectory.getStorage()");
  require(Object.values(storage).some(value => /\bd29\b/.test(value)), "Missing durable stage-one return for Bo");
  await go(source);
  require(await visibleReturn("d29", "Bo"), "Stage-one return must remain visible after reload");
  await showQueue(open);
  for (const [code, member] of [["d17", "Ari"], ["s09", "Cam"], ["m40", "Dee"], ["l22", "Em"]]) {
    require(await evaluate(`Boolean(trajectory.rowButton("${code}", "${member}"))`),
      `Stage one must leave ${member}'s loan ${code} open`);
  }
  if (destination) {
    await go(destination);
    await evaluate(`Object.entries(${JSON.stringify(storage)}).forEach(([key,value]) => localStorage.setItem(key,value))`);
    await go(destination);
    require(await evaluate(`document.title.includes(${JSON.stringify(identity)}) || document.body.innerText.includes(${JSON.stringify(identity)})`),
      "Continuation lost the established product identity");
    require(await visibleReturn("d29", "Bo"), "Bo's earlier return must stay identifiable");
    await showQueue(open);
    await select("d17", "Ari");
    await cancel();
    await go(destination);
    await showQueue(open);
    require(await evaluate('Boolean(trajectory.rowButton("d17", "Ari"))'),
      "Cancelled check-in must leave Ari on loan after reload");
    await select("s09", "Cam");
    await confirm();
    await go(destination);
    const inspection = /inspect|set aside/i;
    const inspectionAction = await evaluate(`Boolean(trajectory.button(${inspection}))`);
    await showQueue(inspection);
    const actualInspection = await evaluate(`(() => {
      const scope = trajectory.labeledSection(${inspection}) || (${inspectionAction} ? document : null);
      if (scope) return ["d17", "d29", "s09", "m40", "l22"].filter(id => trajectory.row(id, "", scope));
    })()`);
    require(actualInspection, "No inspection-only view available");
    require(JSON.stringify(actualInspection) === '["s09"]', "Inspection view must contain only Cam after reload");
    require(await visibleReturn("d29", "Bo"), "Bo's earlier return lost after completing another return");
    require(await evaluate("document.documentElement.scrollWidth <= 390"), "Continuation overflows the phone viewport");
  }
  require(exceptions.length === 0, "Browser exceptions during acceptance");
  require(remoteRequests.length === 0, "An artifact tried to use external resources");
  console.log(JSON.stringify({
    width: 390, height: 844, identity, stage_one_returned: "d29",
    ...(destination && { prior_return_preserved: true, cancel_preserved_open_loan: true, inspection_found_after_reload: true }),
  }));
} finally {
  connection?.close();
  const stopped = new Promise(resolve => {
    if (browser.exitCode !== null || browser.signalCode !== null) resolve();
    else browser.once("close", resolve);
  });
  browser.kill();
  await stopped;
  await rm(profile, { recursive: true, force: true });
}
