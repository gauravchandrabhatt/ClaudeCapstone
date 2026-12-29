# Pre-step Gate

The orchestrator must run the deterministic gate script before delegating a stage. Supply the active story and paths from its approved artifact contract; do not hardcode a story ID or infer paths.

```text
python hooks/scripts/sdlc-stage-gate.py pre --story-id <story-id> --artifact <expected-output> --state docs/pipeline-state.json --input <required-input>
```

Repeat `--input <path>` for each required preceding artifact. The script fails with exit code 2 and a JSON error if the state belongs to another story, the stage is not ready to start, a prior gate failed or did not advance, validation/blockers remain unresolved, or an explicit approval for each prior transition is missing, `not-required`, pending, or denied. Do not delegate after a failure. The first stage of a new run is the initial-stage exception and does not require a preceding-stage approval.

The script checks machine-verifiable conditions only. It does not decide whether requirements are complete or whether artifact content is semantically correct.
