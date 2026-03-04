"""Tests for repo_reader module."""

from pathlib import Path

from asci.repo_reader import classify_file, read_repo, RepoContext


def test_classify_readme():
    assert classify_file("README.md") == "hypothesis"


def test_classify_python():
    assert classify_file("src/main.py") == "code"


def test_classify_csv():
    assert classify_file("data/results.csv") == "data"


def test_classify_yaml():
    assert classify_file("config.yaml") == "config"


def test_classify_markdown_doc():
    assert classify_file("docs/guide.md") == "docs"


def test_classify_hypothesis():
    assert classify_file("hypothesis.txt") == "hypothesis"


def test_classify_abstract():
    assert classify_file("abstract.md") == "hypothesis"


def test_classify_unknown():
    assert classify_file("something.xyz") == "other"


def test_read_repo_on_temp_dir(tmp_path: Path):
    # Create a minimal repo structure
    (tmp_path / "README.md").write_text("# Test\nThis is a hypothesis.")
    (tmp_path / "main.py").write_text("print('hello')")
    sub = tmp_path / "data"
    sub.mkdir()
    (sub / "results.csv").write_text("a,b\n1,2")

    context = read_repo(tmp_path)
    assert isinstance(context, RepoContext)
    assert len(context.files) == 3
    categories = {f.category for f in context.files}
    assert "hypothesis" in categories
    assert "code" in categories


def test_read_repo_invalid_path():
    import pytest
    with pytest.raises(ValueError, match="Not a directory"):
        read_repo("/nonexistent/path")


def test_repo_context_file_tree(tmp_path: Path):
    (tmp_path / "a.py").write_text("x = 1")
    (tmp_path / "b.md").write_text("# B")
    context = read_repo(tmp_path)
    tree = context.file_tree
    assert "a.py" in tree
    assert "b.md" in tree
