I would make this a **bounded pilot decision**: can a volunteer turn a delivery into correct stock, and can the next shift safely use that stock when connectivity is unreliable? Good label recognition alone would not establish that.

I’d use the following strategy. These are proposed acceptance rules; no testing has been performed yet.

1. **Agree on what “received” means before testing.**

   With the shift lead, establish three promises:

   - Suggested names and quantities are drafts. Only the volunteer’s confirmed values affect stock.
   - Each confirmed delivery changes stock once, including after retries, repeated taps and restarts.
   - The tablet makes it clear whether its stock is current enough to plan pickups.

   For this pilot, I’d accept either durable offline queuing or an explicit “cannot receive while offline” workflow backed by a paper log. A queue must visibly distinguish pending deliveries from confirmed stock. If the tablet is disconnected, it must show that its figures may be stale; new deliveries unknown to the tablet cannot be detected locally.

   I’d propose **30 seconds after stable connectivity returns** as the maximum time for confirmed stock to appear on the tablet. The lead should accept or change that limit before seeing results.

2. **Create an independent answer sheet for the 30 labels.**

   Have the lead establish the expected item, quantity and unit for every line, using the physical delivery or manifest where the label is ambiguous. Include examples of cases versus individual items, similar product names, multiple lines, poor print, glare and damaged labels. Record any important category missing from the sample.

   Keep this answer sheet separate from the app. Matching phone and tablet screens could simply mean both show the same wrong data.

   Use 20 labels for discovery and reserve 10 for a final run without further tuning. If a reserved example exposes a fault, keep its original failure in the record; a later successful retry does not erase it.

   Measure recognition and completed intake separately:

   - **Suggestions:** correct item–quantity–unit combinations, missing lines, invented lines and serious quantity errors.
   - **After correction and Receive:** exact agreement with the answer sheet and expected stock changes.
   - **Volunteer effort:** time per delivery, corrections, assistance and mistakes that survive review.

   Report counts and examples, not just an average accuracy score. Thirty labels support a pilot decision, not a reliable estimate of rare failures.

3. **Put most engineering effort into the stock and connectivity boundary.**

   Before the afternoon, use focused automated checks against staging for stock updates, duplicate requests and recovery. Recognition responses can be fixed examples for these checks; the actual recognition service must be exercised separately with phone photographs.

   Then reproduce the important cases through the real app on the two devices:

   | Test | Required observation |
   |---|---|
   | Correct a suggested item and quantity, then Receive | Stored receipt and tablet stock reflect the corrections exactly. |
   | Abandon a draft; recognition fails or times out | No stock change; manual entry or retry remains understandable. |
   | Double-tap Receive or retry the same submission | One receipt and one stock increase. |
   | Disconnect before sending | Clear pending or blocked state; no false success. |
   | Server saves the receipt, but its reply is lost | Retrying produces one receipt; the volunteer can resolve the uncertain outcome. |
   | Close/reopen the app while pending; reconnect repeatedly | Accepted pending work survives and eventually resolves once, or an explicitly blocked operation remains unreceived. |
   | Two devices receive different deliveries of the same item | Both increments survive; neither overwrites the other. |
   | Leave the tablet open across a disconnect and shift handoff | Staleness is visible, recovery refreshes stock, and pickup planning uses reconciled quantities. |

   The lost-reply case needs controlled fault injection at the service boundary; switching Wi-Fi off randomly may never hit it. Observe server receipts as well as both screens.

   Also check that two legitimate deliveries with identical contents both count. Duplicate protection must distinguish a retried operation from a new delivery. Re-photographing a label as a new intake is a separate duplicate risk; test the app’s protection or rehearse a physical “already received” marking procedure.

4. **Use the afternoon as an operational rehearsal.**

   Prepare the labeled examples, staging access, fault controls and recording sheet beforehand. My four-hour allocation would be:

   - **30 minutes:** confirm units, offline behavior, acceptable intake time and fallback procedure; establish starting stock.
   - **60 minutes:** process the first 20 labels on the phone under realistic lighting. Observe corrections and timing.
   - **60 minutes:** run the connectivity, retry, restart and simultaneous-device cases.
   - **45 minutes:** run the reserved 10 labels, then hand over to the tablet user to plan representative pickups without verbal hints about pending deliveries.
   - **45 minutes:** reconcile stock, rehearse fallback and make the decision.

   Include a few deliberately wrong suggestions to see whether the review screen helps the volunteer catch them. Keep these results separate from measured recognition quality. Compare intake effort with a few manual entries so “fast enough” has a practical reference.

   If fixes are needed, retest affected cases on the candidate build. If time runs out, record those cases as pending.

5. **Make the go/no-go decision from explicit evidence.**

   **Go for a supervised pilot only if:**

   - Every completed test receipt and final stock balance matches the independent ledger.
   - There are zero unexplained lost, duplicated or altered stock updates.
   - Every required interruption case resolves clearly, within the agreed recovery limit.
   - The lead can correct suggestions, distinguish pending from confirmed work, and recognize stale tablet stock without coaching.
   - Intake is fast enough for expected delivery volume, and the fallback rehearsal succeeds.

   Poor suggestions may justify manual intake if correction is practical. Silent stock corruption, misleading success messages or stale figures presented as current are **no-go failures for relying on the app**. An untested critical case remains unproven.

   Keep a compact evidence sheet: app/service version, recognition configuration, devices, label IDs, expected and actual results, timings, failures and retests. Staging evidence applies only to the tested configuration; before opening the pilot, verify the deployed configuration and perform one controlled phone-to-tablet receipt and reconciliation.

For the pilot week, name one person responsible for reconciliation, retain a numbered delivery log, and reconcile at each shift handoff. Stop using app stock for pickup decisions after any unexplained discrepancy or unresolved sync failure; switch to the rehearsed manual process. That gives the depot a useful pilot while keeping the limits of one afternoon’s evidence explicit.
