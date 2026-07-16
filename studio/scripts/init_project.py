from __future__ import annotations

import argparse
import shutil
from datetime import datetime, timezone
from pathlib import Path

from common import BOOK_ID_PATTERN, dump_yaml, read_text, write_text


ROOT = Path(__file__).resolve().parents[2]
TEMPLATES = ROOT / "studio" / "templates"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Initialize a private novel project.")
    parser.add_argument("book_id", help="Stable ASCII id, for example my-novel")
    parser.add_argument("--title", required=True)
    parser.add_argument("--genre", default="待确认")
    parser.add_argument("--target-reader", default="待确认")
    parser.add_argument("--platform", default="待确认")
    parser.add_argument("--target-length", type=int, default=300_000)
    parser.add_argument("--chapter-min", type=int, default=2_500)
    parser.add_argument("--chapter-max", type=int, default=4_500)
    parser.add_argument("--pov", default="第三人称限知")
    parser.add_argument("--tense", default="过去时")
    parser.add_argument(
        "--projects-dir",
        type=Path,
        default=ROOT / "projects",
        help="Parent directory for projects.",
    )
    return parser.parse_args()


def initialize(args: argparse.Namespace) -> Path:
    if not BOOK_ID_PATTERN.fullmatch(args.book_id):
        raise ValueError("book_id must match [a-z0-9][a-z0-9-]{0,63}")
    if args.chapter_min <= 0 or args.chapter_max < args.chapter_min:
        raise ValueError("Invalid chapter length range")
    if args.target_length < args.chapter_min:
        raise ValueError("Target length must be at least one chapter")

    project = (args.projects_dir / args.book_id).resolve()
    if project.exists() and any(project.iterdir()):
        raise FileExistsError(f"Project already exists and is not empty: {project}")

    directories = [
        "canon",
        "outline/volumes",
        "outline/chapter-briefs",
        "manuscript/drafts",
        "manuscript/approved",
        "state/summaries",
        "state/deltas",
        "state/context-packets",
        "reviews",
        "research",
        "retrieval",
    ]
    for relative in directories:
        (project / relative).mkdir(parents=True, exist_ok=True)

    book = {
        "schema_version": 1,
        "book_id": args.book_id,
        "title": args.title,
        "language": "zh-CN",
        "genre": args.genre,
        "target_reader": args.target_reader,
        "platform": args.platform,
        "target_length_chars": args.target_length,
        "chapter_length_chars": {"min": args.chapter_min, "max": args.chapter_max},
        "narration": {"pov": args.pov, "tense": args.tense},
        "automation": "chapter_confirmation",
        "human_gates": {
            "style_profile": "required",
            "master_outline": "required",
            "chapter_brief": "required",
            "final_chapter": "required",
            "canon_update": "required",
        },
        "retrieval": {"mode": "file_context", "vector_enabled": False},
    }
    dump_yaml(project / "book.yaml", book)

    state = {
        "schema_version": 1,
        "stage": "planned",
        "current_chapter": 0,
        "last_approved_chapter": 0,
        "active_volume": 1,
        "open_decisions": [],
        "last_updated": datetime.now(timezone.utc).isoformat(),
    }
    dump_yaml(project / "state" / "current-state.yaml", state)

    copies = {
        "style-profile.md": "style-profile.md",
        "characters.yaml": "canon/characters.yaml",
        "world.md": "canon/world.md",
        "relations.yaml": "canon/relations.yaml",
        "timeline.yaml": "canon/timeline.yaml",
        "foreshadowing.yaml": "canon/foreshadowing.yaml",
        "master-outline.md": "outline/master-outline.md",
    }
    for template_name, destination in copies.items():
        shutil.copyfile(TEMPLATES / template_name, project / destination)

    for relative in directories:
        marker = project / relative / ".gitkeep"
        if not any((project / relative).iterdir()):
            write_text(marker, "")

    project_note = f"""# {args.title}\n\n作品 ID：`{args.book_id}`\n\n使用 `$novel-studio` 完成新书访谈、审美档案和总纲确认。\n"""
    write_text(project / "PROJECT.md", project_note)
    return project


def main() -> int:
    try:
        project = initialize(parse_args())
    except (ValueError, FileExistsError) as exc:
        print(f"ERROR: {exc}")
        return 2
    print(f"Created novel project: {project}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

