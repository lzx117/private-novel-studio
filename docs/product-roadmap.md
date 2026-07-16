# Product Roadmap

## V1: Private Studio

- File-based projects and Canon.
- Human approval for briefs, chapters, outline changes, and Canon updates.
- Local context packets and exact/keyword retrieval.
- Skill evaluation with user-scored sample chapters.

## V1.5: Long-Form Retrieval

- Scene metadata and approved-chapter index.
- BM25 or SQLite FTS retrieval with entity filters.
- Recall benchmark for distant facts, relationships, and foreshadowing.
- Optional embedding reranker only when lexical recall is insufficient.

## V2: Product Prototype

- Project and Canon services backed by a database.
- Workflow engine preserving the same approval state machine.
- Retrieval provider interface with local and optional OpenViking adapters.
- Quiet writing UI for briefs, manuscript comparison, review, and Canon approval.

Start V2 after one work reaches 30 approved chapters and the workflow has completed at
least two skill-evaluation iterations.

