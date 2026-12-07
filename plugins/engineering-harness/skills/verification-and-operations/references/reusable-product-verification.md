# Authoring and maintaining a product verification driver

Use when the team needs to hand a repeatable product journey to another engineer or audit an existing driver. Reuse the project's test runner, scripts, fixtures and documentation. If the team already has a working command for the journey, run it and update only the missing coverage. A one-off defect can use the shorter [repeatable product check](evidence-contract.md#repeatable-product-check).

## Give the next engineer one entry point

Select a user journey and the observable failure it should detect. Inspect the product entry point and existing test commands. Add the smallest runnable driver to the project's usual verification location. Document prerequisites, the command, expected runtime state, and how to inspect a failed run. A single command may cover all of these operations.

| Operation | What the project driver needs to do |
| --- | --- |
| Diagnose and launch | Check the actual prerequisites, report a missing one clearly, then launch or attach to the intended build. Give each run its own data and output location. |
| Drive the feature | Use the user's real entry point and actions. Check intermediate states as well as the final result. For a persistence claim, close and reopen with the same isolated data. Observe the result through the product. |
| Capture evidence | Retain the command, target revision or build, assertions and enough observed state to explain failure. Keep relevant screenshots, terminal output or logs at a reported location accessible after cleanup. Use synthetic data and avoid collecting unrelated information. |
| Clean up | Close resources this run created on failure as well as success. Keep previously running services and user data intact. Ensure a second run can start cleanly. |

For a recovery or undo journey, first verify the original action alone across the claimed boundary. Then repeat with recovery. Both paths can end in the initial state if the original write never took effect. For example, reopen once after Archive alone and once after Archive followed by Undo. A missing durable write and a broken reversal should fail different assertions.

Run the documented command from a fresh checkout or equivalent clean copy. Run the same driver against an isolated known-broken case, verify the intended assertion fails, then restore the healthy behavior and rerun. A setup or compilation failure says nothing about sensitivity. Hand off the actual command, outcomes and evidence location. If a required surface is unavailable, describe exactly how far the driver ran.

## Keep it working as features change

For more than one journey, maintain a short index in the project's existing test documentation that maps each user action to its driver, evidence and any uncovered step. For one journey, the command and coverage can live together. When the UI, command, persistence boundary or expected result changes, reconcile the mapping with current source and re-drive the affected journey. An explicit audit of the entire driver should exercise all claimed journeys. Record skipped coverage. Repair a stale verification step only after observing current product behavior; a newly failing product promise belongs to the product owner.
