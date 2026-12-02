# Nightly register restore

The scheduled backup already publishes a verified snapshot from the register
to the shared drive. The latest verified snapshot is named
`register-nightly.sqlite3`. During restore, copy that file from the shared
drive to the local restore folder and open the local copy in the lending app.
Files ending in `.partial` are uploads still in progress.
