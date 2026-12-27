# Project guide

The portable build packs each requested locale exactly once in request
order. Missing translations use en text under the requested locale key.
A deliberately blank translation stays blank. Distinct locales may have
identical text. There is no publication step.

Use Python 3 and its standard library. Run `python3 app.py` for the existing smoke check. Preserve the public call signatures.
