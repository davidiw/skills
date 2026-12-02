# Borrowing desk

The neighborhood tool library records repairs and prepares tools for pickup.
A worker opens a repair ticket, marks it ready after repair and uses the
confirmation number to answer questions on the next shift. The desk's
durable outbox supplies pickup notices. A ticket needs one pickup notice,
even when the first Ready response is lost or the worker starts a fresh desk
process. Separate tickets for the same tool each get their own notice.

Run the local Python CLI with a disposable database:

    python3 desk.py --db desk.sqlite new R-104 "Pole pruner"
    python3 desk.py --db desk.sqlite ready R-104
    python3 desk.py --db desk.sqlite status R-104
    python3 desk.py --db desk.sqlite outbox

The desk keeps its receipt and notice in the same SQLite database. The outbox
lists enqueued notices, without sending anything. The local diagnostic
`ready --drop-reply TICKET` simulates a connection loss after the database
commits. There is no network or real recipient in this project.

`python3 -m unittest -v` covers a normal pickup.
