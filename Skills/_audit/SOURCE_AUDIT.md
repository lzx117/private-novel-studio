# Source Audit

## Decision

Use external skills as design references, not runtime dependencies. The active system is
implemented as six Codex-native repository skills under `.agents/skills/`.

Reviewed snapshots:

- `wanikua/danghuangshang@acea185a9a1abb1788206fddc9c52a2693afaa39`
- `leenbj/novel-creator-skill@a327428ea26962163f823ad74001243f91bc7738`

## Adopted

- File-backed durable memory and chapter summaries.
- Character, timeline, relationship, and foreshadowing tracking.
- Chapter brief and flexible beat planning.
- Independent review with severity and evidence.
- Bounded context retrieval and post-approval indexing.

## Adapted

- Scene count and chapter length are configured per work.
- Hooks, event cooldown, and anti-resolution are optional genre strategies.
- Style review is learned from user examples instead of global banned-word replacement.
- Canon is updated only after explicit user approval.

## Deferred

- OpenClaw-specific APIs and slash-command assumptions.
- OpenViking until a Codex adapter and isolation tests exist.
- Unattended one-click book generation.
- Heavy story graph and vector RAG before measured need.

## Risks

- Duplicate state files can diverge: Canon is the current index; deltas are history.
- Semantic recall can be plausible but wrong: verify critical facts against Canon.
- Rigid quality gates can flatten style: the user rubric has final authority.
- Source licensing can block productization: preserve provenance from the first commit.
