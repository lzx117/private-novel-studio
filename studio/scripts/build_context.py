from __future__ import annotations

import argparse
from pathlib import Path
from typing import Any

import yaml

from common import chapter_stem, load_yaml, read_text, require_project, write_text


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Build a bounded chapter context packet.")
    parser.add_argument("project_root", type=Path)
    parser.add_argument("chapter_id")
    parser.add_argument("--budget", type=int, default=24_000)
    return parser.parse_args()


def yaml_text(data: Any) -> str:
    return yaml.safe_dump(data, allow_unicode=True, sort_keys=False).strip()


def entity_keys(brief: dict[str, Any]) -> set[str]:
    keys = {str(item).strip() for item in brief.get("characters", []) if str(item).strip()}
    pov = str(brief.get("pov_character", "")).strip()
    if pov:
        keys.add(pov)
    return keys


def select_characters(data: dict[str, Any], keys: set[str]) -> dict[str, Any]:
    entries = data.get("characters", [])
    if not keys:
        return {"characters": entries}
    selected = []
    for entry in entries:
        if not isinstance(entry, dict):
            continue
        candidates = {str(entry.get("id", "")), str(entry.get("name", ""))}
        candidates.update(str(alias) for alias in entry.get("aliases", []))
        if candidates & keys:
            selected.append(entry)
    return {"characters": selected}


def select_relations(data: dict[str, Any], keys: set[str]) -> dict[str, Any]:
    entries = data.get("relations", [])
    selected = [
        entry
        for entry in entries
        if isinstance(entry, dict)
        and (not keys or str(entry.get("source")) in keys or str(entry.get("target")) in keys)
    ]
    return {"relations": selected}


def select_foreshadowing(data: dict[str, Any], keys: set[str]) -> dict[str, Any]:
    active = []
    for entry in data.get("threads", []):
        if not isinstance(entry, dict) or entry.get("status") in {"resolved", "cancelled"}:
            continue
        related = {str(value) for value in entry.get("related_entities", [])}
        if not keys or not related or related & keys:
            active.append(entry)
    return {"threads": active}


def select_timeline(data: dict[str, Any], keys: set[str]) -> dict[str, Any]:
    events = data.get("events", [])
    related = []
    for event in events:
        if not isinstance(event, dict):
            continue
        participants = {str(value) for value in event.get("participants", [])}
        if keys and participants & keys:
            related.append(event)
    recent = events[-8:]
    merged = []
    seen = set()
    for event in [*related[-8:], *recent]:
        marker = yaml_text(event)
        if marker not in seen:
            seen.add(marker)
            merged.append(event)
    return {"current_story_time": data.get("current_story_time", ""), "events": merged}


def build_packet(project: Path, chapter_id: str, budget: int) -> Path:
    if budget < 10_000 or budget > 100_000:
        raise ValueError("budget must be between 10000 and 100000 characters")
    book = require_project(project)
    stem = chapter_stem(chapter_id)
    brief_path = project / "outline" / "chapter-briefs" / f"{stem}.yaml"
    if not brief_path.is_file():
        raise FileNotFoundError(f"Missing chapter brief: {brief_path}")
    brief = load_yaml(brief_path)
    if brief.get("status") != "brief_approved":
        raise ValueError(f"Chapter brief is not approved: {brief_path}")

    keys = entity_keys(brief)
    sections: list[tuple[str, str, bool]] = [
        ("作品配置", yaml_text(book), True),
        ("审美档案", read_text(project / "style-profile.md"), True),
        ("章节任务卡", yaml_text(brief), True),
        ("当前状态", read_text(project / "state" / "current-state.yaml"), True),
    ]

    number = int(stem.split("-")[-1])
    previous = project / "state" / "summaries" / f"chapter-{number - 1:03d}.md"
    if number > 1 and previous.is_file():
        sections.append(("上一章摘要", read_text(previous), True))

    characters = load_yaml(project / "canon" / "characters.yaml")
    relations = load_yaml(project / "canon" / "relations.yaml")
    foreshadowing = load_yaml(project / "canon" / "foreshadowing.yaml")
    timeline = load_yaml(project / "canon" / "timeline.yaml")
    sections.extend(
        [
            ("相关人物", yaml_text(select_characters(characters, keys)), True),
            ("相关关系", yaml_text(select_relations(relations, keys)), False),
            ("有效伏笔", yaml_text(select_foreshadowing(foreshadowing, keys)), True),
            ("近期时间线", yaml_text(select_timeline(timeline, keys)), True),
            ("世界规则", read_text(project / "canon" / "world.md"), False),
        ]
    )
    retrieved = project / "retrieval" / "next-context.md"
    if retrieved.is_file():
        sections.append(("检索到的历史片段", read_text(retrieved), False))

    header = (
        f"# {stem} 写作上下文包\n\n"
        "> 本文件是写作工作台，不是 Canon。检索内容必须回查正式文件。\n\n"
    )
    output = header
    for title, content, required in sections:
        content = content.strip()
        if not content:
            continue
        block = f"## {title}\n\n{content}\n\n"
        remaining = budget - len(output)
        if len(block) <= remaining:
            output += block
            continue
        if required and remaining > 300:
            suffix = "\n\n[本节因上下文预算被截断]\n\n"
            output += block[: max(0, remaining - len(suffix))] + suffix
        break

    destination = project / "state" / "context-packets" / f"{stem}.md"
    write_text(destination, output)
    return destination


def main() -> int:
    args = parse_args()
    try:
        destination = build_packet(args.project_root.resolve(), args.chapter_id, args.budget)
    except (FileNotFoundError, ValueError, yaml.YAMLError) as exc:
        print(f"ERROR: {exc}")
        return 2
    print(f"Wrote context packet: {destination}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

