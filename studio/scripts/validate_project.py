from __future__ import annotations

import argparse
import re
from pathlib import Path

import yaml

from common import BOOK_ID_PATTERN, CHAPTER_STAGES, load_yaml, parse_markdown_frontmatter, read_text


PRIVATE_SKILLS = {
    "novel-studio": True,
    "novel-planner": False,
    "novel-drafter": False,
    "novel-memory": False,
    "novel-reviewer": False,
    "novel-research": False,
}

REQUIRED_PROJECT_FILES = [
    "book.yaml",
    "style-profile.md",
    "canon/characters.yaml",
    "canon/world.md",
    "canon/relations.yaml",
    "canon/timeline.yaml",
    "canon/foreshadowing.yaml",
    "outline/master-outline.md",
    "state/current-state.yaml",
]

FORBIDDEN_APPROVED_MARKERS = ["TODO", "PLACEHOLDER", "[此处填写", "【写作说明】", "（注：）"]


def validate_skills(workspace: Path) -> tuple[list[str], list[str]]:
    errors: list[str] = []
    warnings: list[str] = []
    root = workspace / ".agents" / "skills"
    for name, implicit in PRIVATE_SKILLS.items():
        skill_dir = root / name
        skill_file = skill_dir / "SKILL.md"
        metadata_file = skill_dir / "agents" / "openai.yaml"
        if not skill_file.is_file():
            errors.append(f"Missing skill: {skill_file}")
            continue
        content = read_text(skill_file)
        if len(content.splitlines()) > 500:
            errors.append(f"Skill exceeds 500 lines: {skill_file}")
        frontmatter, _ = parse_markdown_frontmatter(skill_file)
        if frontmatter.get("name") != name:
            errors.append(f"Skill name mismatch: {skill_file}")
        if not str(frontmatter.get("description", "")).strip():
            errors.append(f"Skill description missing: {skill_file}")
        if not metadata_file.is_file():
            errors.append(f"Skill metadata missing: {metadata_file}")
            continue
        metadata = load_yaml(metadata_file)
        actual = metadata.get("policy", {}).get("allow_implicit_invocation", True)
        if bool(actual) != implicit:
            errors.append(f"Unexpected implicit invocation policy: {metadata_file}")

    extra = [path.name for path in root.iterdir() if path.is_dir() and path.name not in PRIVATE_SKILLS]
    if extra:
        warnings.append(f"Unrecognized active skill directories: {', '.join(sorted(extra))}")
    return errors, warnings


def validate_project(project: Path) -> tuple[list[str], list[str]]:
    errors: list[str] = []
    warnings: list[str] = []
    for relative in REQUIRED_PROJECT_FILES:
        if not (project / relative).is_file():
            errors.append(f"Missing project file: {project / relative}")
    if errors:
        return errors, warnings

    try:
        book = load_yaml(project / "book.yaml")
        state = load_yaml(project / "state" / "current-state.yaml")
        for relative in (
            "canon/characters.yaml",
            "canon/relations.yaml",
            "canon/timeline.yaml",
            "canon/foreshadowing.yaml",
        ):
            load_yaml(project / relative)
    except (ValueError, yaml.YAMLError) as exc:
        errors.append(str(exc))
        return errors, warnings

    book_id = str(book.get("book_id", ""))
    if not BOOK_ID_PATTERN.fullmatch(book_id):
        errors.append(f"Invalid book_id in {project / 'book.yaml'}")
    if project.name != book_id:
        errors.append(f"Project directory does not match book_id: {project.name} != {book_id}")
    required_book_fields = {
        "schema_version",
        "title",
        "language",
        "genre",
        "target_reader",
        "target_length_chars",
        "chapter_length_chars",
        "narration",
        "automation",
        "human_gates",
        "retrieval",
    }
    missing = required_book_fields - book.keys()
    if missing:
        errors.append(f"Missing book fields: {', '.join(sorted(missing))}")
    if state.get("stage") not in CHAPTER_STAGES:
        errors.append(f"Invalid chapter stage: {state.get('stage')}")

    approved_dir = project / "manuscript" / "approved"
    for chapter in sorted(approved_dir.glob("chapter-*.md")):
        match = re.fullmatch(r"chapter-(\d{3,6})\.md", chapter.name)
        if not match:
            warnings.append(f"Nonstandard approved chapter filename: {chapter}")
            continue
        stem = chapter.stem
        companions = [
            project / "state" / "summaries" / f"{stem}.md",
            project / "state" / "deltas" / f"{stem}.yaml",
            project / "reviews" / f"{stem}.md",
            project / "retrieval" / f"{stem}.meta.yaml",
        ]
        for companion in companions:
            if not companion.is_file():
                errors.append(f"Approved chapter missing companion: {companion}")
        content = read_text(chapter)
        for marker in FORBIDDEN_APPROVED_MARKERS:
            if marker in content:
                errors.append(f"Approved prose contains forbidden marker {marker!r}: {chapter}")
        review = project / "reviews" / f"{stem}.md"
        if review.is_file():
            metadata, _ = parse_markdown_frontmatter(review)
            if metadata.get("p0_unresolved") != 0:
                errors.append(f"Approved chapter has unresolved P0 review issues: {review}")
    return errors, warnings


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Validate the novel studio workspace.")
    parser.add_argument("--workspace", type=Path, default=Path("."))
    parser.add_argument("--project", type=Path)
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    workspace = args.workspace.resolve()
    errors, warnings = validate_skills(workspace)

    if args.project:
        project_paths = [args.project.resolve()]
    else:
        projects_dir = workspace / "projects"
        project_paths = [path for path in projects_dir.iterdir() if path.is_dir()] if projects_dir.exists() else []

    for project in sorted(project_paths):
        project_errors, project_warnings = validate_project(project)
        errors.extend(project_errors)
        warnings.extend(project_warnings)

    for warning in warnings:
        print(f"WARNING: {warning}")
    for error in errors:
        print(f"ERROR: {error}")
    if errors:
        print(f"Validation failed: {len(errors)} error(s), {len(warnings)} warning(s)")
        return 1
    print(f"Validation passed: {len(project_paths)} project(s), {len(warnings)} warning(s)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

