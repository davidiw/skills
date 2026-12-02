For a one-depot pilot starting next week, I would not test for perfection—I would test for **trustworthiness under messy real-world conditions**.

An intake app with 80% first-pass OCR accuracy can run a great pilot if mistakes are obvious and fast to fix. An app with 98% OCR accuracy that silently drops receipts during a Wi-Fi blip, doubles stock when someone taps **Receive** twice, or leaves the shared tablet showing stale numbers will break Shift 2’s pickup plan on day one.

---

## 1. How to Decide Whether You Can Rely on It

Make the call using two tiers of criteria: **hard integrity gates** (non-negotiable) and **operational viability** (determines whether you need guardrails).

### Hard Go / No-Go Gates (any failure = No-Go until fixed)
1. **Zero silent data loss:** The phone never indicates a receipt succeeded (or dismisses an error silently) when staging never stored it. Failing *loudly* with a clear "Not saved / Pending sync" state is acceptable; failing silently is not.
2. **Zero unrecoverable phantom stock:** Slow Wi-Fi, mid-request drops, or impatient multi-taps on **Receive** never create duplicate inventory on staging or the tablet (or duplicates are immediately visible and removable).
3. **No silent staleness on the shared tablet:** New stock appears on the tablet reliably after reconnect/refresh, *and* the tablet clearly signals when it is offline or showing stale data (e.g., last-synced timestamp or offline banner) rather than pretending to be live.
4. **Edits and recovery actually work:** Volunteer corrections persist cleanly to staging and the tablet, unreadable/missing labels have a working manual-entry path, and a wrong receipt can be corrected or voided afterward.
5. **End-to-end reconciliation matches 100%:** After a simulated rush, physical ground truth = staging database = shared tablet.

### Operational Viability (determines Go vs. Conditional Go)
* **Safe error profile (watch for automation bias):** Track not just how often suggestions are wrong, but how often a volunteer *misses* a plausible wrong value (e.g., `24` cases vs. `24` cans, or a lot code/date parsed as quantity). Plausible wrong numbers are far riskier than obvious gibberish.
* **Shift-2 usability:** Can the shift lead plan pickups from the tablet alone? Watch for **item-name fragmentation** (three deliveries of apples becoming `APPLES GALA 40LB`, `Gala Appl`, and `Apples (40#)`) and **unit ambiguity** (cases vs. lbs vs. individual units).
* **Pace under delivery rush:** Intake + correction time per label must keep up with a real unloading pace (roughly ≤20–30 seconds/label, benchmarked against the shift lead’s current process).
* **Clear offline behavior:** Either offline queueing survives app backgrounding/locking and syncs cleanly later, *or* the app fails fast and clearly so volunteers know immediately to switch to a fallback.

### The Decision
* **Go:** All 5 hard gates pass, Shift 2 planning works cleanly, and speed is acceptable.
* **Conditional Go (Pilot with Guardrails):** All 5 hard gates pass, but there are manageable rough edges (e.g., no offline queue, so volunteers use a clipboard during Wi-Fi drops; or inconsistent item names mitigated by a 5-minute shift-lead cleanup before handoff).
* **No-Go:** Any hard gate fails, or the shift lead says they would not trust the tablet enough to schedule pickups without walking the shelves first.

---

## 2. The Testing Strategy

### Use Your Assets Deliberately
* **2 devices:** Assign one permanently as the **volunteer intake phone** and one as the **shared Shift-2 tablet** (ideally the exact models/OS versions you’ll deploy).
* **Staging service:** Reset to a clean baseline inventory before testing, verify **staging parity** with production (same app build, extraction model, timeouts, and auth/session settings), and ensure you have direct access to staging backend state/logs so you can separate *UI refresh bugs* from *lost writes*.
* **30 representative labels:** Do not burn them ad hoc. Catalog ground truth first and partition them into three jobs:
  * **Labels 1–15 (Accuracy, units & correction UX)** — cover clean labels plus real depot hazards: crumpled/torn, frost/condensation, plastic-wrap glare, faded thermal print, handwritten quantities, multi-item labels, and tricky units (`12x16oz`, `CS`, `EA`, `LB`, dates/lot numbers near quantities).
  * **Labels 16–25 (Wi-Fi drops, interruptions & recovery)** — dedicated to network fault injection, double-taps, backgrounding, and void/edit flows.
  * **Labels 26–30 + 3–5 mixed repeats (Blind rush & Shift-2 dress rehearsal)** — held back untouched so the shift lead encounters them fresh under realistic time pressure.

### Before the Afternoon (60–90 min Solo Prep)
Don’t spend the shift lead’s time on setup.
1. Build a simple ground-truth spreadsheet for all 30 labels: `Label # | Expected Item | Qty | Unit | Difficulty Tag | App Suggestion | Edited? | Time (s) | Staging OK? | Tablet OK? | Notes`.
2. Run a 5-minute smoke test (1 dummy label, phone → staging → tablet) to flush out login, camera-permission, or staging-config issues.
3. Verify you know how to simulate **both** hard offline and "lie-fi" (Wi-Fi connected, zero upstream internet—the most common real depot failure): e.g., connect the phone to a hotspot with cellular data disabled, toggle router WAN, or test in the depot’s actual dead zones (loading dock, walk-in cooler).

---

### The Afternoon with the Shift Lead (~3.5 Hours)

#### Block 1: Calibration & Baseline Intake (45 min — Labels 1–15, stable Wi-Fi)
* **10 min calibration:** Have the shift lead validate your ground-truth sheet on ambiguous labels—specifically **unit conventions** (cases vs. individual items) and how Shift 2 expects items to be named.
* **35 min realistic intake:** Give the shift lead only the 2-minute briefing a real volunteer will get, then have *them* photograph, correct, and receive Labels 1–15 standing up, handheld, under depot-like lighting/glare—not flat on a bright desk.
* **Observe silently and log:**
  * Extraction errors vs. **missed errors** (did they tap Receive on a bad suggestion?).
  * Correction friction: Do edits stick, or does re-focus/OCR overwrite them? Does the keyboard cover **Receive**? Can you change units cleanly?
  * Time per label and any moments of hesitation.
  * Include 1 deliberately unreadable/no-label box to test manual entry.

#### Block 2: Wi-Fi Chaos, Interruptions & Data Integrity (60 min — Labels 16–25)
After **every** scenario below, perform a three-way check: **Phone UI ↔ Staging Backend ↔ Shared Tablet**.

1. **Offline before photo:** Turn phone Wi-Fi off, try to intake a label. Does it queue cleanly, offer manual entry, or show a clear error (vs. spinning forever)?
2. **Drop during suggestion:** Take photo on Wi-Fi, cut Wi-Fi while suggestions are loading. Does it time out cleanly and let the volunteer enter manually without losing context?
3. **Mid-flight drop on Receive + impatient multi-tap:** Tap **Receive** and immediately cut Wi-Fi (or use lie-fi). Tap **Receive** 3–4 times, hit Back, tap again. Check staging for duplicates or silent drops.
4. **Lie-fi / dead zone:** Test 2–3 labels on a Wi-Fi network with no internet route (or in the depot’s actual weak-signal corner). Many apps check "is Wi-Fi on?" and hang or drop data silently here.
5. **Offline queue durability:** Queue 3 labels offline (if supported), lock the phone, background or force-close the app, wait 5 minutes, restore Wi-Fi. Verify all 3 sync **once each**, in full, and check whether the UI clearly distinguished "Pending" from "Synced."
6. **Tablet drop, sleep & shift gap:** Put the tablet to sleep and cut its Wi-Fi while the phone receives 3 labels. Wait 15–20 minutes, wake the tablet, restore Wi-Fi. Does it stay signed in? Does it auto-refresh, require a manual pull-to-refresh, or silently display stale stock?
7. **Post-receive mistake & recovery:** Deliberately receive `20` instead of `2` (or the wrong item). Have the shift lead find and fix/void it, and confirm the tablet updates accurately.

#### Block 3: Blind Shift-Handoff Dress Rehearsal (45 min — Labels 26–30 + repeats)
* Run a 10–15 minute realistic delivery rush: 8–10 labels in quick succession on the phone, including one unplanned Wi-Fi drop, one mid-entry phone lock (simulating moving a pallet), and one messy/unlabeled box. Keep a private paper tally as ground truth.
* Hand the **shared tablet** (woken from sleep) to the shift lead as "Shift 2." Ask them to **build 2–3 real pickup plans** using *only* the tablet—no looking at the labels or your tally.
* Compare their pickup plan against ground truth. Listen closely for friction around duplicate/fragmented item names, missing units, or uncertainty about whether totals are current.

#### Block 4: Reconciliation & Go/No-Go Debrief (30 min)
* Reconcile **all 30 labels** across your ground-truth sheet, staging records, and the tablet. Every discrepancy must be explained—no hand-waving.
* Sort findings into:
  * **Must fix before pilot** (hard-gate failures)
  * **Operational guardrail** (workaround for Week 1)
  * **Post-pilot backlog** (polish)
* Make the Go / Conditional Go / No-Go call together with the shift lead.

---

## 3. What to Explicitly Skip (and Two Launch-Week Safeguards)

**Skip for now:** Automated UI test suites, high-concurrency load testing (one depot is human-paced), wide OS/browser matrices, and deep security testing (just check shared-device session expiry and ensure volunteers can’t accidentally wipe inventory).

**Add two cheap launch-week safeguards if you decide to Go:**
1. **Day-before production smoke test on site (15 min):** Staging won’t catch depot firewall rules, captive portals, production API keys, or different ML model endpoints. Receive and void 2 test labels on the actual production app, actual depot Wi-Fi, and actual pilot devices the day before launch.
2. **Days 1–2 safety net & rollback trigger:** Have volunteers drop physical delivery labels (or sticky notes) into a bin for the first 2 days so the shift lead can do a 5-minute spot-reconciliation against the tablet before Shift 2—and define an explicit trigger to fall back to paper (e.g., *if intake stalls a delivery line or two discrepancies show up in one shift, switch to the clipboard immediately and log the bug*).
