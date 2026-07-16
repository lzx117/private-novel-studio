from __future__ import annotations

import re
from pathlib import Path
from typing import Any

import yaml


CHAPTER_STAGES = (
    "planned",
    "brief_approved",
    "drafting",
    "reviewing",
    "awaiting_approval",
    "approved",
    "archived",
)

BOOK_ID_PATTERN = re.compile(r"^[a-z0-9][a-z0-9-]{0,63}$")


def read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def write_text(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8", newline="\n")


def load_yaml(path: Path) -> dict[str, Any]:
    data = yaml.safe_load(read_text(path))
    if data is None:
        return {}
    if not isinstance(data, dict):
        raise ValueError(f"Expected a YAML mapping: {path}")
    return data


def dump_yaml(path: Path, data: dict[str, Any]) -> None:
    content = yaml.safe_dump(
        data,
        allow_unicode=True,
        sort_keys=False,
        default_flow_style=False,
    )
    write_text(path, content)


def normalize_chapter_id(value: str | int) -> str:
    raw = str(value).strip()
    if raw.lower().startswith("chapter-"):
        raw = raw[8:]
    if not raw.isdigit():
        raise ValueError(f"Chapter id must be numeric, got: {value}")
    number = int(raw)
    if number < 1 or number > 999999:
        raise ValueError(f"Chapter id out of range: {value}")
    return f"{number:03d}"


def chapter_stem(value: str | int) -> str:
    return f"chapter-{normalize_chapter_id(value)}"


def require_project(project_root: Path) -> dict[str, Any]:
    project_root = project_root.resolve()
    book_file = project_root / "book.yaml"
    if not book_file.is_file():
        raise FileNotFoundError(f"Not a novel project: {project_root}")
    return load_yaml(book_file)


def parse_markdown_frontmatter(path: Path) -> tuple[dict[str, Any], str]:
    content = read_text(path)
    if not content.startswith("---\n"):
        return {}, content
    end = content.find("\n---\n", 4)
    if end < 0:
        raise ValueError(f"Unclosed Markdown frontmatter: {path}")
    metadata = yaml.safe_load(content[4:end]) or {}
    if not isinstance(metadata, dict):
        raise ValueError(f"Frontmatter must be a mapping: {path}")
    return metadata, content[end + 5 :]

