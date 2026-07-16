# Implementation Plan

## Phase 1: Foundation

- Isolate and audit third-party source skills.
- Establish repository instructions, schemas, templates, and provenance.
- Deliver six Codex-native private skills with narrow trigger boundaries.

Status: implemented.

## Phase 2: File-First Studio

- Initialize book projects with stable IDs and human gates.
- Build bounded context packets from approved material.
- Search approved history with entity-aware Chinese keyword retrieval.
- Validate and archive only approved chapters with applied Canon deltas.

Status: implemented and covered by automated tests.

## Phase 3: Author Calibration

- Collect 3–5 positive samples and at least one negative sample.
- Convert annotations into `style-profile.md` tendencies and evidence.
- Plan one real work and complete three chapter loops.
- Compare outputs with and without the skill; collect author feedback in the official
  skill-creator review viewer.

Status: waiting for author materials.

## Phase 4: Long-Form Retrieval

Start after 30 approved chapters, about 150,000 Chinese characters, or measured distant
recall loss. Benchmark local lexical retrieval first, then an embedding reranker, then an
optional isolated OpenViking adapter.

Status: gated by real-work evidence.

## Acceptance

- No unapproved draft can update Canon or archive.
- Injected P0 continuity contradictions are detected before archive.
- Approved prose contains no planning or review metadata.
- Three consecutive chapters score at least 4/5 on character, style, causality, emotion,
  and reading desire according to author review.
- Complete at least two skill evaluation and revision iterations before productization.

