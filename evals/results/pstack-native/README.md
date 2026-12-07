# Exercising the native pstack methods

Ten qualified natural-prompt runs used the installed Engineering Harness, one model (`gpt-6.2-sol`, medium), the same offline-browser boundary and no delegation. The [inputs and requests](cases.json) are synthetic. The baseline was the earlier PR at `e7652b4`. The first native runtime was `390f18d`. A browser false pass led to a focused revision at `de6fb34`. Each arm received one run per assigned task. An additional revised-driver run was flagged when documentation changed in the source checkout. All 94 installed runtime file hashes matched the frozen revision, and its replay caught all three defects. The ten qualified runs use a clean-checkout repetition in its place.

| Task | Earlier Harness | Native methods |
| --- | --- | --- |
| Compare lookup designs on `Ato`, `A` and `Å` | Ran four alternatives on the same inputs and left an executable comparison at the repository root. | Ran four alternatives from scratch space. Both recommended folding plain queries while preserving accented narrowing. Both comparison commands were replayed with the three inputs. |
| Check stale thumbnail publication | Enumerated bounded orders and replayed the three-call violation against the store. | Read the new method, found the same shortest sequence and replayed it against the store. Each model used its own stated bounds. |
| Correct a settled typo | Changed one tracked line, ran its existing test and rendered the result. | Same outcome. The optional experiment and driver references were skipped. |
| Optimize the weekly cart | No paired run. | Measured 63,360 catalog-row visits at baseline, 1,056 for a repeated-lookup cache and 401 for a single-pass index. Stopped below the 800 target. Replaying the original and final drivers reproduced 63,360 and 401 with the expected first price, missing values and item order. The workload uses hashable product IDs. |
| Hand off Archive, Undo and reopen | Produced a runnable browser check. | Both native trials produced a runnable check with diagnostic evidence retained after browser cleanup. Fresh-copy replay below distinguished their coverage. |

The [per-run records](observations.json) identify the policy version, package tree and original record digest for every trial, including the excluded run. The installed file digests matched the tracked runtime at each named revision.

## Browser handoff replay

Each generated command ran on separate copies of the healthy page and each single-defect variant. We inspected where each failure occurred. The earlier Harness and revised native driver both caught all three defects.

| Independently introduced defect | Earlier Harness | First native driver | Revised native driver |
| --- | --- | --- | --- |
| Healthy page | Passed | Passed | Passed |
| Archive click does nothing | Failed at Archive | Failed at Archive | Failed at Archive |
| Undo removes the wrong storage key | Failed after reopening | Failed after reopening | Failed after reopening |
| Archive updates the screen but omits the durable write | Failed after reopening without Undo | **False pass** | Failed after reopening without Undo |

The false pass prompted a change to the authoring method. First prove the original effect on its own, then prove recovery across the same boundary. The revised driver retained input hashes and observed states for diagnosis. The earlier driver also checked the durable Archive path and printed its verdict. The [replay record](replay.json) gives each driver digest, assertion outcome and retained diagnostic count.

These small trials establish executable coverage and show one corrected failure. They provide no population estimate or general advantage over the earlier Harness. The optimization case establishes behavior on one deterministic workload. No plateau, noisy timing, formal proof of production code, or post-change maintenance audit was exercised.
