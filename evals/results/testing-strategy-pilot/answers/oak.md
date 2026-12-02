The decision to make isn't "is the AI accurate?" It's **"can the next shift trust the tablet?"** That depends on three things:

1. Every Receive reaches the tablet exactly once, with the values the volunteer confirmed, whether or not Wi-Fi is up.
2. When the tablet might be wrong (offline, stale or erroring), it says so.
3. Volunteers catch wrong suggestions before they tap Receive.

You can test the first two thoroughly before involving the shift lead. You can test the third directly with the shift lead. Suggestion accuracy is different: 30 labels can describe it but can't prove it. If the extractor gets all 30 right, its real error rate could still be about 10% (the "rule of three": 3 ÷ 30). So use the labels to find the kinds of mistakes it makes, and don't make the pilot's safety depend on the extractor being right.

The results should decide how the pilot runs (rely, rely with guardrails, or shadow) rather than give a plain yes or no.

### Set the gates before testing

**Hard gates.** Any failure means you fix it and re-test, or nobody plans from the tablet:
- No lost receives and no duplicates.
- What gets saved is exactly what the volunteer confirmed.
- The tablet never shows stale or failed data as if it were current. That includes an error that shows up as an empty list or zero stock.
- A wrong receive can be corrected afterwards, and the tablet shows the correction.

Everything else (suggestion accuracy, how many errors the volunteer catches, time per label) decides guardrails, not go/no-go.

### 1. Prep

- **Answer key.** Write down the correct item, quantity and unit for all 30 labels, working from the labels themselves rather than the app's output, so the app's mistakes don't leak into the key.
  - If you can, settle two conventions with the shift lead by message: whether quantities are counted in cases or units (the most common source of quantity errors), and what item name is "good enough to plan a pickup."
- **Hold-out labels.** If you're still tuning the extractor, keep about 10 labels unseen until the final run.
- **Logging.** For each receive, record:
  - an ID generated on the phone
  - the suggested values and the final values
  - phone and server timestamps
  - the photo

  This is what makes the pilot itself measurable.
- **Test switches on staging:**
  - **(a)** Save a receive on the server, then drop the response.
  - **(b)** Make requests hang or fail for a few minutes. To the phone this looks like "Wi-Fi up, no internet," and you can trigger it remotely.
  - **(c)** Make about 1 in 6 suggestions plausibly wrong at random (quantity off, or a similar but wrong item) and log which ones.

### 2. Offline and sync: top priority

Engineers run this on the actual pilot phone and tablet against staging. It's the most likely thing to break the pilot, it fails silently, and you can test it completely.

Cut connectivity three ways:
- airplane mode
- a hotspot whose internet connection you unplug, so Wi-Fi stays connected but nothing gets through (apps often get this case wrong)
- switch (b)

Ask the shift lead how long drops usually last, and test at least one outage longer than that.

| Scenario | Pass |
|---|---|
| Receive while offline (each method) | Clearly marked "saved on phone, not sent"; syncs on its own when the connection returns; appears once |
| Server saves it but the response is lost (switch a) | The retry produces one record, not two |
| Double-tap Receive; photograph the same label again | One record, or a duplicate warning |
| 10 receives queued, app force-closed, phone restarted | All 10 arrive once, with the corrected values |
| Outage of several hours, login session expires meanwhile | Queue survives logging back in; nothing silently dropped |
| Edit a receive that's still queued | The edited values are what sync |
| Suggestions unavailable offline | Manual entry still works, or the fallback procedure covers it |
| Tablet offline, or the server returning errors | Visible "offline, as of 10:42"; never an empty list or zeros |
| Tablet asleep for hours, then woken | Refreshes on its own |
| Correct or void an earlier receive | Tablet shows the change |

Keep this as a checklist that takes about 30 minutes to run. You'll run it again on the exact build you pilot. Don't spend the shift lead's afternoon until it passes.

### 3. Extraction check (engineers, half a day)

- **Photos.** Photograph each label twice on the pilot phone: once carefully, and once the way a hurried volunteer would (at an angle, with glare, partly cut off). Add a few junk shots: blurred, half a label, something that isn't a label.
- **Scoring.** Score item name, quantity and unit against the answer key. Split the errors into two kinds:
  - **Obvious:** blank or garbage. Volunteers will catch these.
  - **Plausible:** 24 read as 12, or a similar but wrong item. Volunteers won't catch these. The count of plausible quantity errors is the number that matters.
- **Junk shots** should produce "can't read this," not confident made-up values.
- **Consistency.** If the extractor is an LLM, run each photo three times. Different answers for the same photo are a red flag.

### 4. The afternoon with the shift lead

Plan on about 3 hours at the depot's actual receiving spot, on the depot's Wi-Fi, using the build you've frozen for the pilot.

1. **Confirm the answer key (15 min).** Go over the ambiguous labels together.
2. **Realistic intake (75 min).** They receive all 30 labels at their normal pace, with no coaching and switch (c) turned on.
   - Trigger switch (b) twice during the run.
   - For a couple of labels, hand them a note such as "one case crushed" to test receiving less than the label says.
   - Record every correction, hesitation, repeated tap or retaken photo.
   - Record the time per label and compare it with how long the current process takes.
   - After each outage, ask "is that one recorded?" If they can't answer confidently, the app isn't showing pending status clearly enough.
3. **Next-shift test (30 min).** Once everything has synced, they plan a real pickup from the tablet. Note anything missing or misleading, such as:
   - units
   - one item split across different spellings
   - expiry dates on perishables
   - stock that was already on the shelves before the pilot
   - whether stock goes down after a pickup
4. **Reconcile and debrief (30 min).** Compare the tablet line by line with the answer key and give every difference one of these causes:
   - suggestion error the volunteer missed
   - correction lost
   - lost in sync
   - duplicated
   - tablet displays it wrong
   - answer key wrong

   The middle four (correction lost, lost in sync, duplicated, displayed wrong) are hard-gate failures.
   - Show them which errors were planted.
   - Agree on a fallback for when the app is down or a volunteer isn't sure something saved.
   - Agree on the daily checks in step 6.

Treat their catch rate as a best case: they're more careful than a typical volunteer and know they're being watched. If a regular volunteer can do even 10 labels, that's the most valuable extra data you can get.

### 5. Decide

| Result | Pilot mode |
|---|---|
| A hard gate failed and hasn't been fixed and re-tested on the final build | **Shadow:** the current process stays the official record, the app runs alongside it, and you compare the two daily. You still learn; nobody plans from the tablet. |
| Gates pass, but a wrong quantity reached the tablet during the afternoon, or the extractor made plausible quantity errors on more than 2–3 labels | **Rely with guardrails:** quantities must be confirmed explicitly (or aren't pre-filled), the label photo is shown beside the fields, and volunteers keep a paper tally per delivery for the first few days |
| Gates pass, reconciliation is clean, and the planted errors were caught | **Rely**, with the daily checks |

### 6. The pilot is the real test

- **Pilot morning.** Clear out the test data. Then receive a test item, check that it appears on the tablet, and void it.
- **Daily checks (about 15 min):**
  - Compare about 10 random receives against their photos. This catches errors volunteers missed, without counting shelves.
  - The shift lead counts about 5 items on the shelves and compares them with the tablet.
  - Look for anything stuck as pending, and for near-duplicate receives.
- **Stop rule.** Agree on it in advance; the shift lead owns it. Any lost or duplicated receive, or stale data shown as current, sends planning back to paper until it's fixed and re-tested. If the photo checks start finding wrong quantities (say more than 1 in 20), turn on the quantity guardrail.
- **After a week,** the log of suggested versus final values is better evidence of accuracy than the 30 labels could ever be.

If time gets tight, cut from the extraction work, never from the sync checklist or the reconciliation.
