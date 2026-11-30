"""Guards that the acceptance tables in ARCHITECTURE.md and the contract tests stay in sync."""
import ast
import re
from collections import Counter
from pathlib import Path

CONTRACT_DIR = Path(__file__).resolve().parent
ARCHITECTURE_MD = CONTRACT_DIR.parent.parent / "ARCHITECTURE.md"

ROW_LINE = re.compile(r"^\|\s*(LIB-[A-Z]+-[0-9]+)\s*\|")
ROW_TEST_NAME = re.compile(r"^test_lib_[a-z]+_[0-9]+$")


def acceptance_row_ids():
    ids = []
    for line in ARCHITECTURE_MD.read_text(encoding="utf-8").splitlines():
        match = ROW_LINE.match(line.strip())
        if match and not match.group(1).startswith("LIB-DEV-"):
            ids.append(match.group(1))
    return ids


def row_test_names():
    names = []
    for path in sorted(CONTRACT_DIR.glob("test_*.py")):
        tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
        names += [node.name for node in ast.walk(tree)
                  if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and ROW_TEST_NAME.match(node.name)]
    return names


def test_every_acceptance_row_has_exactly_one_test():
    """every acceptance row has exactly one contract test, and every row test names an existing row"""
    row_ids = acceptance_row_ids()
    assert row_ids, "no acceptance rows found in ARCHITECTURE.md"
    assert len(row_ids) == len(set(row_ids)), f"duplicate row IDs: {Counter(row_ids) - Counter(set(row_ids))}"

    expected = {"test_" + row_id.lower().replace("-", "_") for row_id in row_ids}
    counts = Counter(row_test_names())

    missing = sorted(expected - set(counts))
    duplicated = sorted(name for name, count in counts.items() if count > 1)
    unknown = sorted(set(counts) - expected)
    assert not missing, f"rows without a test: {missing}"
    assert not duplicated, f"rows with more than one test: {duplicated}"
    assert not unknown, f"tests named after non-existent rows: {unknown}"
