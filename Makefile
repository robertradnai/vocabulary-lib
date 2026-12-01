# PYTHON selects the interpreter, VENV the environment directory.
# The version comes from requires-python in pyproject.toml (single source of truth);
# sed, not tomllib, because CI's python3 may be older than the target.
PY_VERSION := $(shell sed -n 's/^requires-python *= *"==\([0-9]*\.[0-9]*\).*/\1/p' pyproject.toml)
$(if $(PY_VERSION),,$(error requires-python not found in pyproject.toml))
PYTHON ?= python$(PY_VERSION)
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
	$(BIN)/pytest

clean:
	rm -rf venv venv*/ build dist *.egg-info .pytest_cache
