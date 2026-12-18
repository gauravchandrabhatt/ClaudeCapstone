# Implementation Plan — KAN-3: Agentic SDLC Automation for Regression Test Documentation.

## Scope and basis

- Inputs: `docs/KAN-3/requirements.md`, `docs/KAN-3/architecture.md`, `docs/KAN-3/design-review.md`. Jira was not called in this stage.
- Approved scope decision (user, this run): **baseline only, architecture Option A**. The existing pipeline is adopted unchanged. Option B hardening is not approved and appears only under "Optional follow-ups".
- Consequence: **no code, configuration or documentation-wording change is planned.** The required work is read-only verification and evidence capture, mapped to AC1..AC12. No file other than the stage artifacts is written.
- Planning conditions from the design review: (1) Option A items only, no new requirements; (2) A1-A4 are labeled assumptions and OQ1-OQ10 unresolved; (3) the stage 07 evidence bar is stated below; (4) DR-01 and DR-02 residual risks are recorded.
- Repository facts checked for this plan: `docs/KAN-3/` holds three artifacts (requirements, architecture, design-review) plus this one once written. `hooks/tests/test_sdlc_stage_gate.py` uses `unittest` and defines 22 tests. `.claude/settings.json` registers one `PreToolUse` hook (matcher `Agent|Task`), allows `mcp__atlassian__getJiraIssue`, and lists `mcp__github__create_pull_request` under `ask`. Nothing was executed in this stage.

## Assumptions and unresolved questions

Assumptions (unconfirmed by the user; the plan relies on them as written):
- A1: `<story-id>` in AC10 is the Jira key, so the folder is `docs/KAN-3/`.
- A2: "Phases" in AC11 are the eight pipeline stages, giving seven gated transitions.
- A3: The stray "Acceptance criteria:" heading is not a criterion. AC1-AC12 are the criteria.
- A4: "Regression Test Documentation" in the title is context only. No regression-test content is planned.

Unresolved (no answer given; none is resolved by this plan): OQ1 title vs ACs; OQ2 stray heading and AC completeness; OQ3 meaning of "synchronized/traceable"; OQ4 AC12 capability vs creation, target repo and base; OQ5 gate topology, approver, recording, denial and rework; OQ6 AC6 artifact set; OQ7 content and format bar per artifact; OQ8 Jira fields and unreadable-issue handling; OQ9 users beyond the QA Engineer; OQ10 non-functional expectations.

## Ordered criterion-mapped tasks

All tasks are read-only. "Owner" is the stage that performs the check. Stage 05 captures evidence in `implementation-summary.md` (it changes no implementation file). Stage 07 independently re-runs the checks and gives the verdicts in `verification-report.md`.

| # | Task | Criteria | Owner | Evidence to record |
|---|------|----------|-------|--------------------|
| T1 | Confirm the artifact contract: `docs/README.md` lists exactly the eight names `requirements, architecture, design-review, impl-plan, implementation-summary, code-review, verification-report, pr-summary` (.md), and `STAGE_FILES` in `hooks/scripts/sdlc-stage-gate.py` matches them. | AC2-AC9, AC10 | 05, 07 | File names found in both places; any mismatch reported verbatim. |
| T2 | List `docs/KAN-3/` and compare with the contract in `pipeline-state.json` (`artifactContract.artifacts`). Check each present artifact is non-empty and starts with `# <Stage title> — KAN-3: <story title>`. At stage 05 the expected files are the four from stages 01-04. At stage 07 they are the first seven (all but `pr-summary.md`) and `pr-summary.md` is checked at stage 08. | AC2-AC10 (DR-09) | 05, 07 | Directory listing, per-file present/absent, heading line check. |
| T3 | Run the existing gate unit tests and record the exact result: `py -3 hooks/tests/test_sdlc_stage_gate.py` (fallback `python`) from the repo root. Record the command, interpreter used, test count, pass/fail/error counts and any output. If Python or the launcher is missing, record "not run" and the reason. Do not edit tests or the script to make them pass. | AC11, AC10 (partial) | 05, 07 | Verbatim runner summary. Expected baseline is 22 tests, but this is not assumed. Report the actual figure. |
| T4 | Inspect `.claude/settings.json` and the agent `tools:` lines for AC11 configuration evidence: the `PreToolUse` hook with matcher `Agent\|Task` calling the gate in `hook` mode, and `post-step-gate.ps1` presence. Inspect `pipeline-state.json` for gate and approval records per transition (approved with decision and rationale for completed transitions; later stages `not-started`). | AC11 | 05, 07 | File path and line references; state field values (no secrets). |
| T5 | Inspect AC12 configuration only: `mcp__github__create_pull_request` is in the `pr-summary-creator` tools line (`.claude/agents/08-pr-creator.md`), the `ask` rule exists in `settings.json`, `externalActions.githubPr` is `not-attempted`, and the default `PR status: draft summary only` rule is present in the stage 08 definition. **Never create a PR to test AC12.** | AC12 (DR-05) | 05, 07 | Line references and the state value. |
| T6 | Record AC1 retrieval evidence: confirm `requirements.md` "Retrieval status" section states `retrieved` with the tool name, the story key and no Jira writes. Confirm `mcp__atlassian__getJiraIssue` is allow-listed and that Jira write tools named in `settings.json` are denied. Do not call Jira again. | AC1 (DR-06) | 05, 07 | Section text reference and permission line references. |
| T7 | Check "synchronized/traceable" at the level the artifacts allow: story ID `KAN-3` and the story title appear consistently in every artifact heading, FR/AC IDs in later artifacts resolve to `requirements.md`, and open findings and OQs are carried forward without silent dismissal. | User-story outcome (R2, OQ3) | 07 | Findings list with pass/fail per consistency check, labeled "consistency check, not a measurable-definition test". |
| T8 | Compile residual-risk and open-item register into the stage 05 and stage 07 artifacts (see "Residual risks and carried-forward findings"). | AC11, AC12, all | 05, 07 | Register copied and updated with actual evidence. |

Order: T1 -> T2 -> T3 -> T4 -> T5 -> T6 -> T7 -> T8. T1 and T2 come first because every other check assumes the contract and folder. T3 precedes T4 so test results can be cited alongside the configuration evidence for AC11. T7 depends on all artifacts being present, so it runs fully only at stage 07.

## Criterion coverage

| AC | Tasks | Evidence type accepted at stage 07 |
|----|-------|------------------------------------|
| AC1 | T6 | Recorded retrieval evidence (attestation) plus permission configuration. Not independent proof (DR-06). |
| AC2-AC9 | T1, T2 | **File existence, non-empty, heading format and story ID only** (DR-03, R5, OQ7). No content-quality verdict is made. |
| AC10 | T1, T2 | Listing of `docs/KAN-3/` compared with the contract. The gate does not enforce the directory itself (DR-09). |
| AC11 | T3, T4 | Existing unit test results and configuration/state inspection. Self-attested approvals and fail-open risk acknowledged (DR-01, DR-02). |
| AC12 | T5 | **Existence/configuration evidence only.** A PR is never created to test it. |
| "Synchronized/traceable" | T7 | Consistency check only. Reported as "verified by consistency check; not testable as written" unless OQ3 is answered. |

## How stage 07 treats the weak criteria

- **AC2-AC9:** reported as "verified by existence" (file present, non-empty, heading and story ID). The report states that no content bar exists (OQ7) and makes no quality claim.
- **"Synchronized/traceable":** reported as consistency-checked (T7) and explicitly "not objectively testable" while OQ3 is unanswered.
- **AC12:** reported as "capability configured" (T5). The report states that PR creation was not attempted, that the workspace is not a git repository (R4), and that the target repo and base are unspecified (OQ4). The expected stage 08 outcome is `PR status: draft summary only`.
- **AC10:** verified by listing `docs/KAN-3/` (DR-09).
- **AC1:** reported as attested by `requirements.md` and state, with the retrieval-path ambiguity noted.
- A criterion is never reported as "passed" on stronger grounds than the evidence above. Failed or skipped checks are reported as such.

## Jira retrieval (DR-06)

KAN-3 was read **twice, independently, in this run**: (1) by the **orchestrator session** via `mcp__atlassian__getJiraIssue` (`view=evidence`) at run start, recorded in `pipeline-state.json` `sourceEvidence`; and (2) by **stage 01** (`requirements-analyst`), which was instructed to retrieve the issue itself and did so with its own tool call. Stage 01's read is the one recorded in `requirements.md` ("Retrieval status") and is the AC1 evidence. Only the stage 02-04 handoffs said not to call Jira. The orchestrator's own `tools:` line in its definition file still does not list `getJiraIssue`, so the orchestrator-side path remains ambiguous in the definitions (G9, DR-06). `sourceEvidence` and the `requirements.md` "Retrieval status" section are free-text attestations and are not machine-checked. No stage in this plan calls Jira.

## Expected files

Written by this plan's tasks (all by their own stage, via the normal pipeline, not by the implementer beyond its artifact):
- `docs/KAN-3/impl-plan.md` (this file, stage 04).
- `docs/KAN-3/implementation-summary.md` (stage 05: evidence from T1-T6, T8; "no implementation files changed").
- `docs/KAN-3/code-review.md` (stage 06: reviews that nothing changed and that evidence is accurate).
- `docs/KAN-3/verification-report.md` (stage 07: T1-T8 with per-AC verdicts).
- `docs/KAN-3/pr-summary.md` (stage 08: **draft summary only**).
- `docs/pipeline-state.json`: updated by the orchestrator as per the normal run, not by this plan.

Read only (not modified): `docs/README.md`, `.claude/settings.json`, `.claude/settings.local.json`, `.claude/agents/*.md`, `.claude/skills/*/SKILL.md`, `.mcp.json` (do not reproduce any value), `hooks/scripts/sdlc-stage-gate.py`, `hooks/scripts/post-step-gate.ps1`, `hooks/tests/test_sdlc_stage_gate.py`.

Implementation files changed: **none**.

## Dependencies

- Stage 03 -> 04 and each later transition need recorded user approval (orchestrator-run; the plan grants none).
- T3 needs Python 3 (`py -3` or `python`) and the test file. If absent, record "not run"; this does not block the stage but must be stated.
- T7 needs stage 05-06 artifacts to exist. Partial results at stage 05 are labeled partial.
- No dependency on Jira, GitHub, network access or the git state for T1-T8.
- DR-04: user confirmation that the GitHub token was revoked or rotated is **still outstanding**. It must precede any stage 08 external action. Planning and tasks T1-T8 do not need it. The `.mcp.json` change to an environment-variable reference is already done and approved.

## Checks and tests

- Existing automated tests only: `hooks/tests/test_sdlc_stage_gate.py` (22 `unittest` tests, to be run and counted by T3). No test is added or edited.
- Existing gate: the orchestrator runs `post-step-gate.ps1` and the validation skill per stage as part of the normal pipeline. Their results are cited, not duplicated.
- Manual read-only inspections: T1, T2, T4, T5, T6, T7.
- Not covered by any check (see DR-12): the hook crash path, approval reset on revalidation, the directory/story ID check and the full heading format. This is stated in the stage 07 report, not fixed.

## Validation approach

1. Each task records its evidence in the owning stage's artifact with file and line references, with no secrets and no copied source blocks.
2. Stage 07 repeats T1-T7 independently and does not reuse stage 05 results without re-checking.
3. The orchestrator runs the `sdlc-artifact-validation` skill and the post gate after each stage, as in the normal flow.
4. Each criterion gets one of: verified (with evidence level), partially verified (with reason), not verified. Existence-only verdicts carry the label from "How stage 07 treats the weak criteria".
5. Any failed check or unreadable input stops the stage as `blocked` and is reported, not worked around.

## Residual risks and carried-forward findings

Residual risks recorded for this plan (accepted only if the user accepts them; the plan does not dismiss them):
- **DR-01:** approvals rest on `docs/pipeline-state.json`, which any agent holding `Write`/`Edit` can modify, and no deny rule protects it. AC11 is therefore verified as "gate exists and blocks on the recorded state", not as "approvals are tamper-proof". Related OQ5.
- **DR-02:** the `PreToolUse` hook may fail open on exit codes other than 2 (for example a missing `py` launcher or an unhandled exception from malformed state). The "fail-closed" claim in the architecture holds only for handled errors. Runtime exit-code semantics are to verify against current Claude Code documentation and are not observed here.

Other open findings carried forward unchanged and undismissed:
- DR-03 (no pass criterion beyond existence), DR-04 (token rotation unconfirmed), DR-05 (AC12 not verifiable here), DR-06 (retrieval path and attestation), DR-07 (deny lists name specific tools only), DR-08 (approval survives revalidation, no rework path), DR-09 (AC10 only partly enforced), DR-10 (documentation drift), DR-11 (`.token-optimization.md` missing), DR-12 (test gaps). All 12 findings DR-01..DR-12 remain `open`.
- Architecture drift to note (DR-10, not corrected here): G1 is described as unresolved though `.mcp.json` was already changed; the "Approvals required" and "Stage 01 is complete" statements are stale; `settings.local.json` is described as a permission rule set, but it holds `enabledMcpjsonServers` and a single story-specific allow entry. Refreshing the architecture needs approval.

## Operational and rollback notes

- **Operational:** the work runs inside the existing pipeline. No new service, build step, dependency or environment variable is introduced. Task T3 executes only the existing test file and writes nothing (if the runner creates `__pycache__` in `hooks/`, that is a byproduct and should be reported, not committed).
- **No external actions.** No Jira write, no PR creation, no push, no merge. `externalActions` stays `not-attempted`. Stage 08 produces `pr-summary.md` as a draft summary and nothing more. The PR is not pursued beyond that.
- **Rollback (baseline):** there is nothing to roll back in code or configuration, because none changes. The only outputs are Markdown artifacts under `docs/KAN-3/` and the state file. To revert, delete or restore the affected artifact files and reset `docs/pipeline-state.json` for the stage (the orchestrator resets state per run). The workspace is not a git repository and has no version control, so there is no commit to revert. OneDrive version history is the only restore mechanism and is not relied on by this plan. If a check goes wrong, stop and report.
- Reversibility is complete for baseline work. Irreversible actions (PR, push, Jira write) are out of scope and unapproved.

## Required work vs optional follow-ups

### Required work (baseline, Option A; 8 tasks)

T1 contract check, T2 folder and heading check, T3 run existing gate tests and record results, T4 AC11 configuration and state inspection, T5 AC12 configuration inspection (no PR), T6 AC1 evidence check (no Jira call), T7 consistency check for "synchronized/traceable", T8 residual-risk register. Done criteria: every AC1-AC12 has an evidence-level verdict in `verification-report.md`, and DR-01..DR-12 and OQ1-OQ10 appear as open.

### Optional follow-ups (not approved, not required, not scheduled)

All need explicit user approval. None is part of this plan's scope.
- Gate script: add a catch-all in `run_hook` that returns 2 (DR-02); enforce `docs/<storyId>/`, an exact story ID match and the full heading format (DR-09, G7).
- Permission deny rules: add `mcp__atlassian__executeWrite` and `mcp__atlassian__executeDestructive`; review other GitHub write tools (DR-07); consider protecting `docs/pipeline-state.json` from specialist writes (DR-01).
- Approval behavior: reset approval to `pending` when a stage artifact is rewritten; define the denial rework flow (DR-08, OQ5).
- Documentation wording: fix "eight transitions" and the validation-skill hook paragraph (G4, DR-10); refresh `architecture.md` for G1 status and stale statements.
- New tests: hook crash path, approval reset on revalidation, directory and story ID check, heading format (DR-12).
- Create `.token-optimization.md` or amend `CLAUDE.md` (DR-11, G8).
- Define "synchronized/traceable" and the per-artifact content bar, then add machine checks (OQ3, OQ7, G5).
- Answer OQ1-OQ10 and confirm A1-A4.
- User action: confirm GitHub token revocation or rotation (DR-04), required before any stage 08 external action.
