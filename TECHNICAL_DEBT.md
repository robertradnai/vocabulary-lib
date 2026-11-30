# Technical debt

- LIB-3: `read_flashcards_from_csv_string(csv_string, ignore_first_line)` in `vocabulary/dataaccess.py` ignores `ignore_first_line`; the header line becomes a flashcard (row key 0). Behaviour left unchanged on purpose.
- `vocabulary/stateless.py` imports `pdb.set_trace` (debug leftover). Legacy module, left as is.
- `vocabulary/vocabulary.py` and `vocabulary/stateless.py` are legacy modules without contract and still covered by tests; remove once nothing needs them.
- `tests/conftest.py` changes the working directory to `tests/` for the whole session because tests and `tests/utils.py` use relative test data paths. Better: build paths from the test file location.
- `tests/test_basics.py` has helpers that write pickles into `tests/testdata/`.
- flake8 non-blocking warnings (style, complexity) are reported but not fixed.
- No lock file: dependencies are ranges (`openpyxl>=3.1`, `ngram>=4`, `dataclasses-json>=0.6`), so CI may pick up new releases.
- No automatic dependency check (user decision Q46, 2026-11-30); the allow-list table in ARCHITECTURE.md is checked by the reviewer. Can be automated later (e.g. a small grimp-based check reading the table, or import-linter).
