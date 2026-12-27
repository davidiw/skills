# Archive inventory

The cache maps a scope tuple (tenant, region, family) to a set of names.
Each call processes one provider page for that scope, updates the cache
and returns (new_checkpoint, missing). Observed names accumulate until the
absence decision. A complete, verified traversal from the beginning in
one uninterrupted pass can retire missing names. Finishing after recovery
from a saved cursor is only a suffix. That entire pass can add observations
but cannot retire anything, even if several pages arrive after restart.
Subsequent fresh passes can retire names normally. Never affect other scopes.
A failed verification, wrong binding or expired checkpoint returns (None,
set()) without mutations. Only the logs family can resume after interruption.

Call scan with state=None for a fresh traversal. Otherwise state is
the previous checkpoint and resumed indicates whether this call restored
it from storage. Each checkpoint includes scope as a list, principal,
revision, until and cursor. Additional JSON fields are supported. It expires
24 hours after the first page, at now >= until. All times are in hours.
An outgoing cursor of None ends the pass. A valid record from the old
scheduler can lack added fields. It cannot establish complete coverage.
