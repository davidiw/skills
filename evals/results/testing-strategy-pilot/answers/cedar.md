Here's the practical testing strategy I'd use for this one-afternoon pilot:

## Pilot Testing Strategy

### 1. **Pre-Pilot Setup (30 minutes)**
- Load the 30 representative labels into a "test deck" with expected answers known
- Set up both devices—one for intake camera, one for shared tablet view
- Verify staging service connection; note which API endpoints it exposes
- Confirm you have permission to test offline behavior and see logs

### 2. **Core Recognition Accuracy Test (2 hours)**
**What to do:**
Scan all 30 labels through the app without corrections first, recording:
- Match rate (% correctly identified)
- Average confidence scores
- Most common misreads

**Decision threshold:** If less than 70% of items are correctly identified on first pass, volunteers will spend too much time correcting. This is a go/no-go flag.

### 3. **Correction & Receive Workflow Test (1 hour)**
For the ~20% that needed corrections:
- Track time per correction
- Note if corrections save or require extra taps
- Verify "Receive" commits data and shows it on the tablet within reasonable time (<15 seconds)

**Why this matters:** A slow receive button creates bottlenecks in real intake.

### 4. **Offline/Wi-Fi Resilience Test (30 minutes)**
**Critical test cases:**
- Cut Wi-Fi mid-scan → does it still process or error?
- Scan while online, then cut connection before "Receive" → does data persist?
- What happens if staging service is unavailable entirely?

**Record:** Any data loss, manual re-entry requirements, timeout messages.

### 5. **Realistic Throughput Test (1-2 hours)**
With the shift lead and volunteers:
- Process a realistic batch of ~40-50 labels (including repeats/edge cases)
- Track: total time, corrections per package, throughput rate (packages/hour)
- Note if devices can handle the load without lag

### 6. **Tablet Handoff Verification**
After receiving items:
- Does pickup plan update on the shared tablet?
- Is quantity data accurate and legible for next-shift volunteers?

## Decision Framework

I'd recommend using the pilot if **all three** conditions are met:

| Condition | Threshold | Why it matters |
|-----------|-----------|----------------|
| Recognition accuracy | ≥70% on first pass | Too many corrections = volunteer frustration |
| Correction speed | ≤5 sec average per correction | Slow correction kills throughput |
| Offline resilience | Data persists without re-entry | Wi-Fi drops during intake |

**If one fails:** You can still pilot with known limitations but need a manual fallback (e.g., paper log, phone calls).

**If two fail:** Don't run the pilot—fix those issues first.

## What This Strategy Actually Tells You

This approach gives you three concrete answers:
1. **Can volunteers complete intake fast enough for real-world throughput?**
2. **Will they lose data when Wi-Fi behaves (as it always does)?**
3. **Does the shared tablet show accurate, readable pickup info?**

You'll spend roughly 4-5 hours total, which fits in one afternoon with the shift lead. The 30 labels give you statistical confidence without needing hundreds of tests.

Would you like me to expand on any of these tests or discuss what fallback procedures to prepare?
