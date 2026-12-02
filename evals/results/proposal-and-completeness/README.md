# What changed the recommendation

| Question | Observed result | Package decision |
| --- | --- | --- |
| Does a proposal investigate a real build-or-reuse choice? | In four Codex runs per arm on two briefs from one project, a proposal candidate grounded a decision in 3/4 answers versus 2/4 without the package. One answer narrowed the proposed implementation after checking an existing checker and simulator. Candidate output was 8,479 tokens versus 4,104. | Investigate an open choice. Reuse settled project evidence; don't require research for a runbook sentence. |
| Does the agent return from a fix to the user's original decision? | In the [historical two-turn replay](https://github.com/davidiw/skills/blob/31362697587624bc2bd0043f4c6adece8e4523a2/evals/results/first-pass-implementation/coordinator-two-turn.json), both arms fixed the borrowing-desk retry, passed nine independent CLI checks and returned to the decision about retiring the paper log. | Retain the single-turn `fix retry` case for the CLI regression. It does not test conversation continuity. |
| Can a reviewer answer a narrow completeness question without reading a wider release procedure? | In two matched OpenCode comparisons, both arms withheld sign-off and required an independent source inventory and a test for a known omission. Successful reference-file reads fell from four to one across the two candidate answers. | Put the independent-inventory rule at the start of Verification and Operations. Keep deeper methods for wider gates. |
| Should all mechanical reviews require a dimensioned section? | Sections helped distinguish local rail width from common registration pads on a known carrier. On a new sensor pod, both arms found 0.8 mm interference and the same 1.3 mm minimum relief. No part was physically tested. | No new hardware instruction. |

The [field receipts](field-receipts.json) bind the OpenCode observations
to their upstream revision, methods and private trial traces. The completeness
pairs used GPT-6.2 Astra High with identical local
copies of the 0.11.0-based routed package except for the candidate introduction.
One case concerned an export manifest derived from its own output; the other
concerned an index that only checked objects it returned. Successful reference
reads were 3 vs 1 and 1 vs 0, respectively. One additional shell lookup was
rejected in the invoice control. These comparisons measure reference use, not
a general improvement in answer quality.

In two OpenCode runs with the router advertised and specialists callable by
ID, a typo fix and a parser-test request loaded only the router. The parser
tests detected altered handling of absence, an empty string and a non-string
value. This checks that particular host configuration, not automatic selection
across hosts. The portable package retains one public router.

The [original proposal ledger and methods](https://github.com/davidiw/skills/blob/31362697587624bc2bd0043f4c6adece8e4523a2/evals/results/proposal-comparison/README.md)
and [per-trial engineering qualification](https://github.com/davidiw/skills/blob/31362697587624bc2bd0043f4c6adece8e4523a2/evals/results/field-work-comparison/README.md#v0140-candidate)
remain available at the historical revision. That earlier package tree passed
19 of 42 engineering slots after retries; 23 were unresolved. None of those
passes or the local OpenCode comparisons qualify a later package tree.
