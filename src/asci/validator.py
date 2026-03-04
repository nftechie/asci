"""Validate that a repository has required files for submission."""

from __future__ import annotations

from pathlib import Path


def validate_repo(path: str | Path) -> list[str]:
    """Return list of missing requirement descriptions. Empty means valid."""
    root = Path(path)
    missing: list[str] = []

    if not root.is_dir():
        return [f"Path {path} is not a directory"]

    # README.md
    if not (root / "README.md").exists():
        missing.append("README.md is missing")

    # Hypothesis document
    has_hypothesis = any(
        (root / name).exists() for name in ("hypothesis.md", "abstract.md")
    )
    if not has_hypothesis:
        missing.append("Hypothesis document is missing (hypothesis.md or abstract.md)")

    # At least one code file
    code_extensions = {".py", ".r", ".jl", ".m", ".cpp", ".c", ".java", ".rs", ".go"}
    has_code = any(
        f.suffix.lower() in code_extensions
        for f in root.rglob("*")
        if f.is_file()
    )
    if not has_code:
        missing.append(
            "No code files found (.py, .r, .jl, .m, .cpp, .c, .java, .rs, .go)"
        )

    # data/ directory
    if not (root / "data").is_dir():
        missing.append("data/ directory is missing")

    return missing
