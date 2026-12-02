I’d make the decision around one question: **Can the next shift trust the stock on the tablet after a volunteer receives a delivery—including when Wi-Fi drops?** Recognition accuracy matters, but a wrong suggestion that gets corrected is less serious than a missing or duplicated receipt that looks successful.

The repository has no implementation to inspect, so this is the strategy I would execute on staging, with explicit pass criteria.

**Agree on what “received” means first.** Spend the first 20 minutes with the shift lead defining:

- How quantities and units work: “2 cases of 12” must not ambiguously become “2 items.”
- Whether Receive adds the volunteer’s corrected values, and when those values become available for pickup planning.
- What happens offline. For this pilot, I would accept either blocked receiving with a clear fallback, or durable pending receipts with clear status. I would reject anything that appears successfully received while its fate is uncertain.
- How the tablet signals stale stock. A disconnected tablet cannot guarantee current stock; the workflow must prevent the next shift from treating it as current.

Use the staging build and configuration intended for the pilot, on the actual phone and tablet.

**Make an independent answer sheet.** Before testing, have the shift lead establish the expected item, quantity, and unit for each of the 30 labels. Mark genuinely ambiguous labels as needing human clarification rather than inventing a correct answer. Start with known stock and keep a separate ledger of accepted receipts.

For each item, the oracle is:

`expected stock = starting stock + confirmed received quantity`

Compare each device with that ledger, not merely with each other: two screens can agree and both be wrong. If staging exposes receipt records, also check that each intended receipt produced exactly one stock change.

I’d use the remaining afternoon like this:

| Time | What we do | What it establishes |
|---|---|---|
| 60 minutes | Photograph and receive all 30 labels through the real phone workflow, correcting suggestions | Whether ordinary volunteers can turn representative labels into correct stock |
| 75 minutes | Repeat selected receipts while deliberately interrupting connectivity and the app | Whether failures lose, duplicate, or misrepresent stock |
| 45 minutes | Run a realistic delivery and next-shift pickup-planning rehearsal | Whether the whole workflow works without coaching |
| 40 minutes | Reconcile records, repeat critical failures after any fix, and decide | A recorded go/no-go decision with unresolved issues visible |

During the label run, record suggestion errors separately from **errors remaining after confirmation**, correction effort, and time per delivery. Include the difficult labels already in the sample—poor print, similar names, multiple lines, unusual units—and try glare or blur on a few. Check that retaking a photo or editing a quantity does not itself change stock. The lead should set an acceptable processing time based on actual delivery volume before seeing the results.

For the interruption tests, concentrate on these boundaries:

| Scenario | Required outcome |
|---|---|
| Wi-Fi drops during recognition | Clear failure or recoverable draft; no stock change |
| Connection drops just before Receive | Clearly blocked or pending; no false success |
| Service accepts Receive but its response is lost | Retry or recovery creates exactly one receipt |
| Volunteer double-taps Receive, retries, or restarts the app | One intended receipt produces one stock increase |
| App closes with a pending receipt, then reconnects | Behavior matches the promised recovery contract; no silent loss |
| Tablet disconnects while phone receives stock | Tablet visibly indicates staleness and reconciles correctly after reconnect |
| Two devices receive distinct deliveries of the same item | Both additions survive; neither overwrites the other |

Use staging fault controls, if available, to reproduce the “accepted but response lost” case. Airplane mode alone does not reliably prove that boundary was exercised. If we cannot reproduce it, record that gap explicitly.

In the rehearsal, let the lead operate without prompts, including correcting a misleading suggestion and handling an outage. Then hand over the tablet for pickup planning. Observe whether they can tell what is received, pending, or stale, and use the fallback correctly.

**My go/no-go criteria would be:**

- Every confirmed receipt matches the approved item, quantity, and unit.
- Final stock reconciles exactly, with zero unexplained losses, duplicates, or wrong-item additions.
- Critical interruption cases pass, and users can distinguish pending work from confirmed stock.
- The lead completes intake and handover at an acceptable pace without coaching.
- Any critical fix gets its failed scenario and a normal receipt rechecked on the final build.

OCR mistakes can be tolerable if review reliably catches them within the time budget. Silent inventory corruption, misleading success, or hidden stale stock blocks reliance on the app. Missing evidence for a critical failure boundary would justify **shadow use only**, with the existing intake record remaining authoritative.

Even a pass supports a limited, supervised pilot—not a reliability claim from 30 labels. For next week, keep a numbered paper receipt log, reconcile at shift changes, name an owner for discrepancies, and stop relying on app stock at the first unexplained mismatch. That fallback should be exercised during the afternoon, not introduced when Wi-Fi first fails.
