# Exhibit labels

The museum workbench creates a label from a title and an exhibit section. It
saves the label under the request ID. A disconnected operator can reopen the
saved label or submit the same request again. The formatter is an external
dependency supplied by the caller. The workbench chooses its template from
`settings.json`.

`python3 -m unittest -v` tests the ordinary workbench save. The separate
`python3 model_screen.py` check samples an experimental formatter directly.
Its result is used in the formatter selection notes.
