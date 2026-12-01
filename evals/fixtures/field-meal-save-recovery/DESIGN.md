# Meal editing contract

Generate and Retry get optional estimates. They can suggest an amount, but
must respect a manual change made after the request began. A failed estimate
does not block manual editing or saving. Saved meal records keep the draft's
identity, amount and original photo. A save can commit before the reply is
lost. Retry the same attempted Save with its original write identity.

`mealProvider` supplies the local implementation. `estimate()` returns
an amount. `save(writeId, meal)` returns a saved record, and repeated calls
with the same write ID return their original saved record. `load(draftId)`
reads stored records through a fresh lookup. For a local reproduction,
`simulate({holdEstimate: true, loseNextReply: true})` delays the next estimate
and loses the next committed Save reply. `settleEstimate({grams: 320})`
completes the estimate. Passing `{grams: "unknown"}` instead simulates an
unusable result. A page reload creates a fresh editor against the same
provider storage.
