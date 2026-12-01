# Agent instructions: vocabulary-lib

Python library with the quiz logic of the vocabulary app (word lists, learning
progress, quiz rounds, wrong-answer options, CSV/JSON conversion). Read the
workspace rules in `../AGENTS.md` first. Working branch: `feature/restructuring`
(never merged into `main`). Known shortcuts: `TECHNICAL_DEBT.md`.

## Commands

- `make setup`: create `venv/` (Python version from `requires-python` in `pyproject.toml`, 3.12) and install the package editable with dev tools.
- `make check`: flake8 (fails on syntax errors/undefined names, other findings are warnings) and pytest on all tests; exit code 0 = pass.
- Dependency rules are the allow-list table "Dependency rules" in `ARCHITECTURE.md`. There is no automatic check, so check imports you add against the table; a change of the table is a contract change.
- CI (`.github/workflows/test.yml`) runs `make check` with the version from `pyproject.toml`; the lib is tested on one Python version only (Step 11 moves lib and srv to 3.12 together).

## Layout

- `vocabulary/models.py`: data classes (`WordList`, `Flashcard`, `QuizEntry`, ...).
- `vocabulary/learningprogress.py`: pure logic for progress codes, picking words, submitting answers.
- `vocabulary/alternatives.py`: wrong-answer options by n-gram similarity.
- `vocabulary/wordlistquiz.py`: public quiz API (`create_quiz_round`, `submit_answers`, `get_learning_progress`, `reset_learning_progress`).
- `vocabulary/dataaccess.py`: Excel/CSV/JSON/pickle reading and writing (`build_word_list_csv`, `save_word_list_learning_progress_json`, ...).
- `vocabulary/vocabulary.py`, `vocabulary/stateless.py`: legacy, no contract, no new users.
- `tests/`: unit tests (pytest, unittest style), test data in `tests/testdata/`; `tests/conftest.py` makes them independent of the working directory. `tests/contract/` will hold contract tests later; it is protected, do not edit.

## Conventions

- PEP 8; keep pure logic separate from I/O.
- The srv copies this library's source and uses `vocabulary.wordlistquiz`, `vocabulary.WordList`, `vocabulary.dataaccess.build_word_list_csv` and `save_word_list_learning_progress_json`; keep them stable.
