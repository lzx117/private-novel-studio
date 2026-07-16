# Architecture

## Design

The studio separates creative authority, durable facts, generated prose, and retrieval.
Files are the durable source of truth. Codex reasons over a bounded context packet.
Retrieval finds candidate history but never decides Canon.

## Components

| Component | Responsibility |
|---|---|
| `novel-studio` | Workflow routing and human approval gates |
| `novel-planner` | Story design, outline, and chapter briefs |
| `novel-drafter` | Pure prose drafting and approved revisions |
| `novel-memory` | Canon, deltas, summaries, context, and archive |
| `novel-reviewer` | Independent P0/P1/P2 review |
| `novel-research` | Sourced factual research and uncertainty |

## Chapter State Machine

```text
planned
  -> brief_approved
  -> drafting
  -> reviewing
  -> awaiting_approval
  -> approved
  -> archived
```

Backward transitions create a new draft revision; they do not overwrite approved prose.

## Canon Commit Protocol

1. Draft a chapter from an approved brief and context packet.
2. Review and revise it without touching Canon.
3. Produce a Canon delta proposal.
4. Ask the user to approve the chapter and delta.
5. Apply approved changes to Canon and mark `canon_updates_applied: true`.
6. Run the archive script to promote the manuscript and update current state.

## Context Strategy

The context builder prioritizes the book configuration, style profile, chapter brief,
current state, previous summary, relevant characters, active foreshadowing, recent
timeline, world rules, and optional retrieval output. Its default budget is 24,000
Chinese characters.

Use exact entity lookup and keyword search first. Evaluate vector retrieval after 30
approved chapters, roughly 150,000 Chinese characters, or measured distant-recall
degradation. Retrieval results remain evidence, not Canon.

## Productization Boundary

Version 1 is file-first and local. Stable schemas can later map to Project, Canon,
Retrieval, Workflow, and Model Gateway services without changing the author workflow.

