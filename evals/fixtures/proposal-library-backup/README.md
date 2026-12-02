# Lending register backups

The desk keeps the SQLite register open while people check out and return tools.
The existing nightly job copies `register.sqlite3` to a drive in the office.
Staff want one file on the shared drive so another desk can open the register
without installing a separate restore utility. The desk cannot close the app
to prepare the nightly copy. No shared-drive policy or behavior has been
verified from this checkout.

The public restore reader is `python3 register.py PATH`. It prints the
registered loans and whether each has been returned. Development checks can
use `register.sample(PATH)` to populate a synthetic register and return its
desktop connection. The caller closes that connection when finished.
