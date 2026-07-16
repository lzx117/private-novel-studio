# Skill Evaluation

`evals.json` contains realistic end-to-end tasks for the private novel studio.
`trigger-evals.json` contains positive and near-miss prompts for optimizing the
`novel-studio` description.

Subjective prose quality requires the author's samples and judgment. When those inputs
are available, run each task with and without the skill, save outputs under an iteration
workspace, aggregate objective checks, and generate the human review with the official
`skill-creator/eval-viewer/generate_review.py` tool.

Do not fabricate author feedback or score aesthetic quality without the author.

