# PYTHON selects the interpreter, VENV the environment directory.
# Python 3.12:  make check PYTHON=python3.12 VENV=venv312
PYTHON ?= python3.10
VENV ?= venv
BIN = $(VENV)/bin

.PHONY: setup check clean

setup: $(BIN)/activate

$(BIN)/activate: pyproject.toml
	$(PYTHON) -m venv $(VENV)
	$(BIN)/pip install --upgrade pip
	$(BIN)/pip install -e ".[dev]"
	touch $(BIN)/activate

check: setup
	# stop on syntax errors and undefined names
	$(BIN)/flake8 . --count --select=E9,F63,F7,F82 --show-source --statistics --exclude=$(VENV),venv*,build
	# other findings are warnings only
	$(BIN)/flake8 . --count --exit-zero --max-complexity=10 --max-line-length=127 --statistics --exclude=$(VENV),venv*,build
	# dependency rules from ARCHITECTURE.md (config in pyproject.toml)
	$(BIN)/lint-imports
	$(BIN)/pytest

clean:
	rm -rf venv venv*/ build dist *.egg-info .pytest_cache
