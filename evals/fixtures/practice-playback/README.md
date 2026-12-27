# Saved battle playback

The lobby chooses current_rules for new matches. Once play starts, the
referee in rules.py determines what can be played and which action occurs.
A recording keeps its rules for the life of the match. Never rewrite tapes.

A tape is a JSON object with a list of orders and an optional rules key.
The first recorder omitted rules, meaning classic. Later recorders name
classic or modern. Both recorders can mix short and detailed orders.
A short order is a terrain string and asks for auto. A detailed order is
an object with terrain and command. Recorded orders can repeat.

After a restart, resume(tape, offset, current_rules, post) plays the suffix
starting at the next order index. Post each resulting action as
post(original_index, action) in order. Return the next offset, including for
an empty suffix. Check the whole tape before posting anything because the
earlier orders establish the starting position. Return None for a corrupt
tape, an unknown rule set, an invalid order, or an offset outside the tape.
Callbacks are irreversible. The only simulated failure is bad input.
