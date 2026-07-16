# Private Novel Studio

## Mission

This repository is a human-directed Chinese long-form fiction studio. Codex plans,
drafts, reviews, revises, and maintains continuity. The user owns aesthetic direction,
major story decisions, chapter-brief approval, and final approval.

## Source Of Truth

Use this precedence when sources disagree:

1. The user's latest explicit decision.
2. Approved manuscript text.
3. Canon files under `projects/<book-id>/canon/`.
4. Approved outlines and chapter briefs.
5. Research notes.
6. Drafts and creative suggestions.

Stop and report a conflict between approved manuscript and Canon. Do not silently pick
one version.

## Human Gates

- Require user approval for the style profile, master outline, chapter brief, final
  chapter, outline changes, and Canon changes.
- A draft must never update Canon automatically.
- Only an approved chapter may be archived or added to retrieval indexes.
- Keep planning notes, review reports, and metadata out of manuscript prose.

## Workflow

Use the repository skill `$novel-studio` as the main entry point. It coordinates the
specialist skills in this order:

`plan -> approve brief -> build context -> draft -> review -> revise -> approve -> archive`

Read only the relevant specialist skill and references. Do not load every reference
file into context by default.

## Editing Rules

- Preserve approved manuscript files. Revisions start from a draft copy.
- Prefer readable Markdown and YAML over opaque databases in version 1.
- Keep stable IDs for characters, locations, factions, items, events, and foreshadowing.
- Record uncertainty explicitly. Never convert a guess into Canon.
- Treat style observations as tendencies, not mechanical banned-word rules.
- Use UTF-8 for all Chinese text files.

## External Sources

Third-party source code is not part of this distributable workspace. Do not fetch or
invoke external skills, installers, hooks, agents, or scripts as a side effect of novel
work. Review license and provenance before reusing substantial text or code. Only skills
under `.agents/skills/` are active project skills.

## Verification

After changing schemas, templates, or scripts, run:

```powershell
python -m unittest discover -s studio/tests -v
python studio/scripts/validate_project.py --workspace .
```
