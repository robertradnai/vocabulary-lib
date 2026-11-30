# Technical debt

- LIB-3: `read_flashcards_from_csv_string(csv_string, ignore_first_line)` in `vocabulary/dataaccess.py` ignores `ignore_first_line`; the header line becomes a flashcard (row key 0). Behaviour left unchanged on purpose.
- `vocabulary/stateless.py` imports `pdb.set_trace` (debug leftover). Legacy module, left as is.
- `vocabulary/vocabulary.py` and `vocabulary/stateless.py` are legacy modules without contract and still covered by tests; remove once nothing needs them.
- `tests/conftest.py` changes the working directory to `tests/` for the whole session because tests and `tests/utils.py` use relative test data paths. Better: build paths from the test file location.
- `tests/test_basics.py` has helpers that write pickles into `tests/testdata/`.
- flake8 non-blocking warnings (style, complexity) are reported but not fixed.
- No lock file: dependencies are ranges (`openpyxl>=3.1`, `ngram>=4`, `dataclasses-json>=0.6`), so CI may pick up new releases.
- import-linter approximations of the ARCHITECTURE.md dependency rules: (a) "may use" is not enforced, only "must not use" (the allowed externals are expressed as forbidden lists of the other externals: ngram, openpyxl, dataclasses_json, flask, sqlalchemy, requests); other third-party packages are not listed. (b) "the network" is covered by `requests` only, not by standard-library modules (`urllib`, `socket`), which import-linter does not see. (c) `from vocabulary import X` in a component counts as use of the package root, which re-exports `WordList`; indirect chains through the root are caught for modules the importer must not use.
