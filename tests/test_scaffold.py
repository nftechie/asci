"""Tests for the repo scaffolder."""

import tempfile
from pathlib import Path

from asci.scaffold import scaffold_repo


def test_scaffold_creates_all_files():
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "new-repo"
        created = scaffold_repo(path)

        assert "README.md" in created
        assert "hypothesis.md" in created
        assert "src/main.py" in created
        assert ".gitignore" in created
        assert "data/.gitkeep" in created

        assert (path / "README.md").exists()
        assert (path / "hypothesis.md").exists()
        assert (path / "src" / "main.py").exists()
        assert (path / ".gitignore").exists()
        assert (path / "data" / ".gitkeep").exists()


def test_scaffold_does_not_overwrite():
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "repo"
        path.mkdir()
        custom_readme = "# My Custom README"
        (path / "README.md").write_text(custom_readme)

        created = scaffold_repo(path)

        assert "README.md" not in created
        assert (path / "README.md").read_text() == custom_readme


def test_scaffold_partial_repo():
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "repo"
        path.mkdir()
        (path / "README.md").write_text("# Existing")
        (path / "data").mkdir()
        (path / "data" / ".gitkeep").touch()

        created = scaffold_repo(path)

        assert "README.md" not in created
        assert "data/.gitkeep" not in created
        assert "hypothesis.md" in created
        assert "src/main.py" in created


def test_scaffold_idempotent():
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "repo"
        first = scaffold_repo(path)
        second = scaffold_repo(path)

        assert len(first) > 0
        assert len(second) == 0
