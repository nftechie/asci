"""Tests for the repo validator."""

import tempfile
from pathlib import Path

from asci.validator import validate_repo


def _make_valid_repo(tmp: Path) -> None:
    """Create a minimal valid repo structure."""
    (tmp / "README.md").write_text("# Test")
    (tmp / "hypothesis.md").write_text("# Hypothesis")
    (tmp / "main.py").write_text("print('hello')")
    (tmp / "data").mkdir()


def test_valid_repo():
    with tempfile.TemporaryDirectory() as tmp:
        _make_valid_repo(Path(tmp))
        assert validate_repo(tmp) == []


def test_missing_readme():
    with tempfile.TemporaryDirectory() as tmp:
        p = Path(tmp)
        (p / "hypothesis.md").write_text("# H")
        (p / "main.py").write_text("")
        (p / "data").mkdir()
        issues = validate_repo(tmp)
        assert len(issues) == 1
        assert "README.md" in issues[0]


def test_missing_hypothesis():
    with tempfile.TemporaryDirectory() as tmp:
        p = Path(tmp)
        (p / "README.md").write_text("# R")
        (p / "main.py").write_text("")
        (p / "data").mkdir()
        issues = validate_repo(tmp)
        assert len(issues) == 1
        assert "hypothesis" in issues[0].lower()


def test_abstract_counts_as_hypothesis():
    with tempfile.TemporaryDirectory() as tmp:
        p = Path(tmp)
        (p / "README.md").write_text("# R")
        (p / "abstract.md").write_text("# A")
        (p / "main.py").write_text("")
        (p / "data").mkdir()
        assert validate_repo(tmp) == []


def test_missing_code():
    with tempfile.TemporaryDirectory() as tmp:
        p = Path(tmp)
        (p / "README.md").write_text("# R")
        (p / "hypothesis.md").write_text("# H")
        (p / "data").mkdir()
        issues = validate_repo(tmp)
        assert len(issues) == 1
        assert "code" in issues[0].lower()


def test_missing_data_dir():
    with tempfile.TemporaryDirectory() as tmp:
        p = Path(tmp)
        (p / "README.md").write_text("# R")
        (p / "hypothesis.md").write_text("# H")
        (p / "main.py").write_text("")
        issues = validate_repo(tmp)
        assert len(issues) == 1
        assert "data/" in issues[0]


def test_all_missing():
    with tempfile.TemporaryDirectory() as tmp:
        issues = validate_repo(tmp)
        assert len(issues) == 4


def test_code_in_subdirectory():
    with tempfile.TemporaryDirectory() as tmp:
        p = Path(tmp)
        (p / "README.md").write_text("# R")
        (p / "hypothesis.md").write_text("# H")
        (p / "data").mkdir()
        src = p / "src"
        src.mkdir()
        (src / "analysis.r").write_text("# R code")
        assert validate_repo(tmp) == []


def test_invalid_path():
    issues = validate_repo("/nonexistent/path/abc123")
    assert len(issues) == 1
    assert "not a directory" in issues[0]
