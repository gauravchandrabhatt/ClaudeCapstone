# docs

Pipeline output. Nothing here is written by hand. The orchestrator and the stage agents create it as a story moves through the pipeline.

```
docs/
├── pipeline-state.json          Runtime state: stage status, validation, gates, blockers, approvals
└── <story-id>/                  One folder per story, for example SCRUM-5
    ├── requirements.md          Stage 1  requirements-analyst
    ├── architecture.md          Stage 2  solution-architect
    ├── design-review.md         Stage 3  design-reviewer
    ├── impl-plan.md             Stage 4  implementation-planner
    ├── implementation-summary.md Stage 5 implementation-agent
    ├── code-review.md           Stage 6  code-reviewer
    ├── verification-report.md   Stage 7  verification-agent
    └── pr-summary.md            Stage 8  pr-summary-creator
```

## Rules

- Each story gets its own folder, named with the exact story ID. A story ID or folder from an earlier run is never reused.
- The eight filenames above are the default artifact contract. Do not rename them or add aliases.
- Each agent writes only its own artifact, and the file appears when that stage completes.
- `pipeline-state.json` is state, not a ninth artifact. The orchestrator replaces it with a fresh snapshot at the start of every run, so it describes the current run only.
- Every artifact starts with a heading of the form `# <Stage title> — <story-id>: <story title>`, so the story it belongs to is visible at a glance.
