from __future__ import annotations

import argparse
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
SCRIPTS = ROOT / "studio" / "scripts"
sys.path.insert(0, str(SCRIPTS))

from archive_chapter import archive  # noqa: E402
from build_context import build_packet  # noqa: E402
from common import dump_yaml, load_yaml, write_text  # noqa: E402
from init_project import initialize  # noqa: E402
from search_project import rank  # noqa: E402
from validate_project import validate_project, validate_skills  # noqa: E402


def init_args(projects_dir: Path, book_id: str = "test-book") -> argparse.Namespace:
    return argparse.Namespace(
        book_id=book_id,
        title="测试小说",
        genre="悬疑",
        target_reader="成年读者",
        platform="出版",
        target_length=300_000,
        chapter_min=2_500,
        chapter_max=4_500,
        pov="第三人称限知",
        tense="过去时",
        projects_dir=projects_dir,
    )


class WorkflowTests(unittest.TestCase):
    def test_private_skills_are_valid(self) -> None:
        errors, _ = validate_skills(ROOT)
        self.assertEqual(errors, [])

    def test_initialize_and_validate_empty_project(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            project = initialize(init_args(Path(temporary)))
            errors, warnings = validate_project(project)
            self.assertEqual(errors, [])
            self.assertEqual(warnings, [])
            self.assertEqual(load_yaml(project / "book.yaml")["book_id"], "test-book")

    def test_context_requires_approved_brief_and_selects_character(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            project = initialize(init_args(Path(temporary)))
            brief = {
                "schema_version": 1,
                "chapter_id": "001",
                "status": "brief_approved",
                "goal": "林岚发现证词矛盾",
                "pov_character": "char-001",
                "story_time": "第一天夜里",
                "locations": ["旧宅"],
                "characters": ["char-001"],
                "must_happen": ["发现钟表停摆"],
                "must_not_happen": ["揭晓凶手"],
                "foreshadowing": {"plant": ["fs-001"], "advance": [], "resolve": []},
                "emotion_arc": "怀疑到警觉",
                "target_length_chars": {"min": 2500, "max": 3500},
                "ending_strategy": "余韵",
            }
            dump_yaml(project / "outline/chapter-briefs/chapter-001.yaml", brief)
            characters = {
                "schema_version": 1,
                "characters": [
                    {"id": "char-001", "name": "林岚", "traits": ["谨慎"]},
                    {"id": "char-002", "name": "周鹤", "traits": ["冲动"]},
                ],
            }
            dump_yaml(project / "canon/characters.yaml", characters)
            packet = build_packet(project, "001", 12_000)
            content = packet.read_text(encoding="utf-8")
            self.assertIn("林岚", content)
            self.assertNotIn("周鹤", content)
            self.assertLessEqual(len(content), 12_100)

    def test_search_finds_chinese_approved_material(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            project = initialize(init_args(Path(temporary)))
            write_text(
                project / "manuscript/approved/chapter-001.md",
                "# 第一章\n\n林岚在旧宅发现一只停摆的铜壳钟。",
            )
            results = rank(project, "旧宅 铜壳钟", 3)
            self.assertTrue(results)
            self.assertIn("铜壳钟", results[0][1].text)

    def test_archive_requires_approval_and_updates_state(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            project = initialize(init_args(Path(temporary)))
            stem = "chapter-001"
            write_text(project / f"manuscript/drafts/{stem}.md", "# 第一章\n\n正文。\n")
            write_text(project / f"state/summaries/{stem}.md", "# 第一章摘要\n\n事件发生。\n")
            write_text(
                project / f"reviews/{stem}.md",
                "---\nchapter_id: '001'\nverdict: pass\np0_unresolved: 0\n---\n\n# 审稿\n",
            )
            dump_yaml(
                project / f"outline/chapter-briefs/{stem}.yaml",
                {
                    "schema_version": 1,
                    "chapter_id": "001",
                    "status": "brief_approved",
                    "pov_character": "char-001",
                    "story_time": "第一天",
                    "locations": ["旧宅"],
                    "characters": ["char-001"],
                    "foreshadowing": {"plant": [], "advance": [], "resolve": []},
                },
            )
            delta = {
                "schema_version": 1,
                "chapter_id": "001",
                "new_facts": [],
                "character_changes": [],
                "relationship_changes": [],
                "timeline_events": [],
                "foreshadowing_changes": [],
                "unresolved_questions": [],
                "conflicts_requiring_user_decision": [],
                "approval": {"status": "pending", "approved_by": ""},
                "canon_updates_applied": False,
            }
            delta_path = project / f"state/deltas/{stem}.yaml"
            dump_yaml(delta_path, delta)
            state_path = project / "state/current-state.yaml"
            state = load_yaml(state_path)
            state["stage"] = "awaiting_approval"
            dump_yaml(state_path, state)

            with self.assertRaises(ValueError):
                archive(project, "001", "作者")

            delta["approval"] = {"status": "approved", "approved_by": "作者"}
            delta["canon_updates_applied"] = True
            dump_yaml(delta_path, delta)
            approved = archive(project, "001", "作者")
            self.assertTrue(approved.is_file())
            updated = load_yaml(state_path)
            self.assertEqual(updated["stage"], "archived")
            self.assertEqual(updated["last_approved_chapter"], 1)


if __name__ == "__main__":
    unittest.main()

