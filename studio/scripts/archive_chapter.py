from __future__ import annotations

import argparse
import shutil
from datetime import datetime, timezone
from pathlib import Path

import yaml

from common import chapter_stem, dump_yaml, load_yaml, parse_markdown_frontmatter, require_project


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Archive a user-approved chapter.")
    parser.add_argument("project_root", type=Path)
    parser.add_argument("chapter_id")
    parser.add_argument("--approved-by", required=True)
    return parser.parse_args()


def archive(project: Path, chapter_id: str, approved_by: str) -> Path:
    require_project(project)
    stem = chapter_stem(chapter_id)
    draft = project / "manuscript" / "drafts" / f"{stem}.md"
    approved = project / "manuscript" / "approved" / f"{stem}.md"
    delta_path = project / "state" / "deltas" / f"{stem}.yaml"
    summary = project / "state" / "summaries" / f"{stem}.md"
    review = project / "reviews" / f"{stem}.md"
    brief_path = project / "outline" / "chapter-briefs" / f"{stem}.yaml"

    for path in (draft, delta_path, summary, review, brief_path):
        if not path.is_file():
            raise FileNotFoundError(f"Missing required archive artifact: {path}")
    if approved.exists():
        raise FileExistsError(f"Approved chapter already exists: {approved}")

    delta = load_yaml(delta_path)
    approval = delta.get("approval", {})
    if approval.get("status") != "approved":
        raise ValueError("Canon delta approval.status must be approved")
    if not delta.get("canon_updates_applied"):
        raise ValueError("Canon updates must be applied before archive")
    if approval.get("approved_by") and approval.get("approved_by") != approved_by:
        raise ValueError("--approved-by does not match the Canon delta")

    review_meta, _ = parse_markdown_frontmatter(review)
    if review_meta.get("verdict") not in {"pass", "conditional_pass"}:
        raise ValueError("Review verdict must be pass or conditional_pass")
    if int(review_meta.get("p0_unresolved", -1)) != 0:
        raise ValueError("Review has unresolved P0 issues")

    state_path = project / "state" / "current-state.yaml"
    state = load_yaml(state_path)
    if state.get("stage") not in {"awaiting_approval", "approved"}:
        raise ValueError("Current project stage must be awaiting_approval or approved")

    approval["approved_by"] = approved_by
    approval["approved_at"] = datetime.now(timezone.utc).isoformat()
    delta["approval"] = approval
    dump_yaml(delta_path, delta)

    approved.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(draft, approved)

    number = int(stem.split("-")[-1])
    state.update(
        {
            "stage": "archived",
            "current_chapter": max(int(state.get("current_chapter", 0)), number),
            "last_approved_chapter": max(int(state.get("last_approved_chapter", 0)), number),
            "last_updated": datetime.now(timezone.utc).isoformat(),
        }
    )
    dump_yaml(state_path, state)

    brief = load_yaml(brief_path)
    metadata = {
        "schema_version": 1,
        "chapter_id": stem,
        "source": f"manuscript/approved/{stem}.md",
        "pov_character": brief.get("pov_character", ""),
        "story_time": brief.get("story_time", ""),
        "locations": brief.get("locations", []),
        "characters": brief.get("characters", []),
        "foreshadowing": brief.get("foreshadowing", {}),
        "approved_at": approval["approved_at"],
    }
    dump_yaml(project / "retrieval" / f"{stem}.meta.yaml", metadata)
    return approved


def main() -> int:
    args = parse_args()
    try:
        result = archive(args.project_root.resolve(), args.chapter_id, args.approved_by.strip())
    except (FileNotFoundError, FileExistsError, ValueError, yaml.YAMLError) as exc:
        print(f"ERROR: {exc}")
        return 2
    print(f"Archived approved chapter: {result}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

