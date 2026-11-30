import os

import pytest

TESTS_DIR = os.path.dirname(os.path.abspath(__file__))


@pytest.fixture(autouse=True, scope="session")
def run_in_tests_dir():
    """The tests use test data paths relative to the tests folder."""
    previous = os.getcwd()
    os.chdir(TESTS_DIR)
    yield
    os.chdir(previous)
