# Agent instructions: vocabulary-lib

Python library with the quiz logic of the vocabulary app (word lists, learning
progress, quiz rounds, wrong-answer options, CSV/JSON conversion). Read the
workspace rules in `../AGENTS.md` first. Working branch: `feature/restructuring`
(never merged into `main`). Known shortcuts: `TECHNICAL_DEBT.md`.

## Commands

- `make setup`: create `venv/` (Python from `.python-version`, 3.10) and install the package editable with dev tools.
- `make check`: flake8 (fails on syntax errors/undefined names, other findings are warnings), `lint-imports` (import-linter, dependency rules) and pytest on all tests; exit code 0 = pass.
- `venv/bin/lint-imports`: only the dependency rules. The contracts in `pyproject.toml` (`[tool.importlinter]`) mirror the "Dependency rules" table in `ARCHITECTURE.md` and change only together with it (contract change).
- `make check PYTHON=python3.12 VENV=venv312`: the same on Python 3.12 in a separate venv. CI runs both versions (`.github/workflows/test.yml`).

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
