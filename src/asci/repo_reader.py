"""Repository ingestion — walks a repo, classifies files, builds context."""

from __future__ import annotations

import subprocess
from dataclasses import dataclass, field
from pathlib import Path

from asci.config import MAX_FILE_SIZE, MAX_TOTAL_CONTEXT


@dataclass
class FileInfo:
    """Metadata and content for a single repo file."""

    path: str
    category: str  # hypothesis, code, data, results, config, docs, other
    content: str
    size: int


@dataclass
class RepoContext:
    """Structured representation of a repository's contents."""

    repo_path: str
    files: list[FileInfo] = field(default_factory=list)

    @property
    def file_tree(self) -> str:
        return "\n".join(f.path for f in self.files)

    @property
    def total_chars(self) -> int:
        return sum(f.size for f in self.files)

    def files_by_category(self, category: str) -> list[FileInfo]:
        return [f for f in self.files if f.category == category]

    def as_prompt_context(self) -> str:
        parts = [f"Repository: {self.repo_path}", f"File tree:\n{self.file_tree}", ""]
        for f in self.files:
            parts.append(f"--- {f.path} [{f.category}] ---")
            parts.append(f.content)
            parts.append("")
        return "\n".join(parts)


# File extension to category mapping
_EXTENSION_CATEGORIES: dict[str, str] = {
    ".py": "code",
    ".r": "code",
    ".jl": "code",
    ".m": "code",
    ".cpp": "code",
    ".c": "code",
    ".java": "code",
    ".rs": "code",
    ".go": "code",
    ".ipynb": "code",
    ".sh": "code",
    ".csv": "data",
    ".tsv": "data",
    ".json": "data",
    ".parquet": "data",
    ".h5": "data",
    ".hdf5": "data",
    ".npy": "data",
    ".npz": "data",
    ".png": "results",
    ".jpg": "results",
    ".jpeg": "results",
    ".svg": "results",
    ".pdf": "results",
    ".toml": "config",
    ".yaml": "config",
    ".yml": "config",
    ".cfg": "config",
    ".ini": "config",
    ".lock": "config",
}

_HYPOTHESIS_NAMES = {
    "readme", "hypothesis", "abstract", "proposal", "introduction",
    "overview", "summary", "description", "paper", "manuscript",
    "research", "theory",
}


def classify_file(path: str) -> str:
    """Classify a file into a category based on its name and extension."""
    p = Path(path)
    stem = p.stem.lower()
    suffix = p.suffix.lower()

    if stem in _HYPOTHESIS_NAMES or suffix in (".md", ".txt", ".rst", ".tex"):
        if stem in _HYPOTHESIS_NAMES:
            return "hypothesis"
        return "docs"

    if suffix in _EXTENSION_CATEGORIES:
        return _EXTENSION_CATEGORIES[suffix]

    if p.name.lower() in ("makefile", "dockerfile", "license"):
        return "config"

    return "other"


def _list_files(repo_path: Path) -> list[str]:
    """List files in a repo using git ls-files, falling back to walking."""
    try:
        result = subprocess.run(
            ["git", "ls-files"],
            cwd=repo_path,
            capture_output=True,
            text=True,
            check=True,
        )
        files = [f for f in result.stdout.strip().splitlines() if f]
        if files:
            return files
    except (subprocess.CalledProcessError, FileNotFoundError):
        pass

    # Fallback: walk the directory
    files = []
    for p in sorted(repo_path.rglob("*")):
        if p.is_file() and not any(part.startswith(".") for part in p.relative_to(repo_path).parts):
            files.append(str(p.relative_to(repo_path)))
    return files


def _read_file(repo_path: Path, rel_path: str) -> str | None:
    """Read a file's content, returning None for binary files."""
    full_path = repo_path / rel_path
    try:
        content = full_path.read_text(encoding="utf-8", errors="ignore")
        return content[:MAX_FILE_SIZE]
    except (OSError, UnicodeDecodeError):
        return None


def read_repo(repo_path: str | Path) -> RepoContext:
    """Read and classify all files in a repository."""
    repo_path = Path(repo_path).resolve()
    if not repo_path.is_dir():
        raise ValueError(f"Not a directory: {repo_path}")

    file_paths = _list_files(repo_path)
    context = RepoContext(repo_path=str(repo_path))
    total_chars = 0

    # Prioritize hypothesis and code files
    priority = {"hypothesis": 0, "code": 1, "docs": 2, "results": 3, "data": 4, "config": 5, "other": 6}
    classified = [(p, classify_file(p)) for p in file_paths]
    classified.sort(key=lambda x: priority.get(x[1], 99))

    for rel_path, category in classified:
        if total_chars >= MAX_TOTAL_CONTEXT:
            break

        content = _read_file(repo_path, rel_path)
        if content is None:
            continue

        # Skip very large data/binary-like files
        if category == "data" and len(content) > 10_000:
            content = content[:1000] + f"\n... [truncated, {len(content)} chars total]"

        file_info = FileInfo(
            path=rel_path,
            category=category,
            content=content,
            size=len(content),
        )
        context.files.append(file_info)
        total_chars += len(content)

    return context
