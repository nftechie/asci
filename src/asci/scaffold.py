"""Scaffold a new research repository with boilerplate files."""

from __future__ import annotations

from pathlib import Path

README_TEMPLATE = """\
# [Project Title]

## Abstract

_Brief summary of the research._

## Hypothesis

_State your hypothesis here._

## Methods

_Describe your methodology._

## Results

_Summarize findings._

## References

-
"""

HYPOTHESIS_TEMPLATE = """\
# Hypothesis

## Statement

_State your hypothesis clearly and concisely._

## Predictions

- _What measurable outcomes do you expect?_

## Variables

- **Independent:** _What you manipulate_
- **Dependent:** _What you measure_
- **Controls:** _What you hold constant_

## Falsifiability

_How could this hypothesis be disproven?_
"""

MAIN_PY_TEMPLATE = """\
\"\"\"Main entry point for the research code.\"\"\"


def main():
    pass


if __name__ == "__main__":
    main()
"""

GITIGNORE_TEMPLATE = """\
__pycache__/
*.py[cod]
*.so
.env
.venv/
venv/
*.egg-info/
dist/
build/
.ipynb_checkpoints/
"""


def scaffold_repo(path: str | Path) -> list[str]:
    """Create a research repository scaffold. Returns list of created items."""
    root = Path(path)
    root.mkdir(parents=True, exist_ok=True)
    created: list[str] = []

    files = {
        "README.md": README_TEMPLATE,
        "hypothesis.md": HYPOTHESIS_TEMPLATE,
        ".gitignore": GITIGNORE_TEMPLATE,
        "src/main.py": MAIN_PY_TEMPLATE,
    }

    for rel_path, content in files.items():
        target = root / rel_path
        if target.exists():
            continue
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content)
        created.append(rel_path)

    # data/ with .gitkeep
    data_dir = root / "data"
    data_dir.mkdir(exist_ok=True)
    gitkeep = data_dir / ".gitkeep"
    if not gitkeep.exists():
        gitkeep.touch()
        created.append("data/.gitkeep")

    return created
