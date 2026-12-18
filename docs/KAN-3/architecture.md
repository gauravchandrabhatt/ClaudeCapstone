# Architecture — KAN-3: Agentic SDLC Automation for Regression Test Documentation.

Stage 02, solution-architect. Input: `docs/KAN-3/requirements.md`. Source: https://epam-team-aaei4bdj.atlassian.net/jira/browse/KAN-3. This artifact designs; it implements no code and changes no requirement.

## Context and goals

KAN-3 asks for an Agentic SDLC workflow that retrieves a Jira story through Atlassian MCP and generates eight named markdown artifacts, so the artifacts are "synchronized and traceable" (NFR-1). The story directs the work at https://github.com/gauravchandrabhatt/ApplicationTest.

Observed in this repository (read-only): the workflow already exists as repository assets, so the architecture is a mapping and a set of constraints for this run, not a new system.

- Orchestrator `.claude/agents/00-sdlc-pipeline.md` runs eight specialists in order (`.claude/agents/01..08`).
- Skills `jira-story-retrieval` and `sdlc-artifact-validation` (`.claude/skills/`).
- Deterministic gate `hooks/scripts/sdlc-stage-gate.py` (`pre`, `post`, `hook` modes) with a PowerShell wrapper `hooks/scripts/post-step-gate.ps1`. A `PreToolUse` hook in `.claude/settings.json` (matcher `Agent|Task`) runs the pre-gate on every specialist delegation.
- Runtime state `docs/pipeline-state.json`; artifact folder `docs/<story-id>/` (`docs/README.md`).

Observed target application (context only): a local clone of ApplicationTest containing `checker.py` (a command-line password strength checker with `check_password` and `main`), `test_checker.py` (a `unittest` suite, 13 test definitions, counted by `def test_` occurrences: 9 in CheckPasswordTests and 4 in MainTests) and `.gitignore`.

Goals:

1. Produce the eight artifacts, one per stage, each by its own specialist (FR-5 to FR-12).
2. Keep them traceable: same story ID, cited requirement and criterion identifiers (NFR-1, interpretation pending OQ-8).
3. Add no component, dependency or requirement beyond what the story and the existing pipeline support.

Non-goals: changing the application, writing to Jira, opening a PR, pushing or merging, adding a "regression test" deliverable (OQ-2 is open).

## Scope

Approved scope for this run (user decision for this run only; OQ-3 stays open in `requirements.md`):

- The work on the target application is read-only and docs-only. Agents analyze the local clone at `C:\Users\gauravchandra_bhatt\OneDrive - EPAM\Application Code` (origin https://github.com/gauravchandrabhatt/ApplicationTest.git, branch main) and write only `docs/KAN-3/*.md`.
- No application code changes, no commits, pushes or PRs, no Jira writes.
- Stage 05 (Implementation Agent) therefore produces `implementation-summary.md` that records what was analyzed and that no application change was made. It is not a code-change stage in this run.

In scope of this design: the eight artifacts, the per-stage handoff, gates and state. Out of scope: anything the requirements list as open (OQ-1 to OQ-8) and any decision they block.

## Components

| Component | Responsibility | Source |
|---|---|---|
| Orchestrator (`sdlc-pipeline-orchestrator`) | Resolves story and contract, resets `pipeline-state.json`, sends full handoffs, runs gates and the validation skill, asks for user approval at every transition, records decisions. | `.claude/agents/00-sdlc-pipeline.md` |
| Jira retrieval skill | Reads the exact issue through `mcp__atlassian__getJiraIssue` (allowed in `settings.json`); separates fact from interpretation. Supports FR-1. | `.claude/skills/jira-story-retrieval/SKILL.md` |
| Eight stage specialists | One per artifact. Each writes only its own file (FR-5 to FR-12). | `.claude/agents/01..08` |
| Target application clone | Read-only analysis input for stages 01 to 08 (FR-3, FR-4). Not a pipeline component and never written to. | local clone |
| Stage gate script and PS wrapper | Deterministic pre and post checks: canonical file name, state, predecessors completed and approved, non-empty, `# ` title, story ID present, required markers. Records validation; never approves. | `hooks/scripts/` |
| `PreToolUse` hook | Blocks delegation to a specialist if the pre-gate fails. | `.claude/settings.json` |
| Artifact validation skill | Semantic and cross-artifact check (identity, traceability, consistency, evidence, blockers). | `.claude/skills/sdlc-artifact-validation/SKILL.md` |
| `docs/pipeline-state.json` | Live run state: stages, validation, gates, approvals, `externalActions`. State, not a ninth artifact. | `docs/README.md` |
| Permission policy | Allows Jira issue read; denies Jira writes, push, merge; asks for commit and PR creation. | `.claude/settings.json` |

Stage-to-artifact mapping:

| Stage | Specialist | Artifact | Requirement |
|---|---|---|---|
| 01 | requirements-analyst | `requirements.md` | FR-5 (AC 2) |
| 02 | solution-architect | `architecture.md` | FR-6 (AC 3) |
| 03 | design-reviewer | `design-review.md` | FR-7 (AC 4) |
| 04 | implementation-planner | `impl-plan.md` | FR-8 (AC 5) |
| 05 | implementation-agent | `implementation-summary.md` | FR-9 (AC 6) |
| 06 | code-reviewer | `code-review.md` | FR-10 (AC 7) |
| 07 | verification-agent | `verification-report.md` | FR-11 (AC 8) |
| 08 | pr-summary-creator | `pr-summary.md` | FR-12 (AC 9) |

No new component is proposed. The design relies on handoff `constraints` to carry the read-only decision (see Decisions).

## Data flow

Main flow per stage N (sequential, no parallelism):

1. Orchestrator writes the stage entry and artifact path in `pipeline-state.json`, sets stage N `in-progress`.
2. Pre-gate (`sdlc-stage-gate.py pre`, also fired by the `PreToolUse` hook): predecessors `completed`, validation `passed`, approval `approved` with decision and rationale, later stages `not-started`, inputs non-empty.
3. Orchestrator delegates with the seven handoff fields. Specialist reads input artifacts and, read-only, the application clone; writes its single artifact.
4. Artifact-validation skill (semantic), then post-gate (`post-step-gate.ps1`) with required markers. Result recorded; gate becomes `awaiting-approval`.
5. Orchestrator asks the user (AskUserQuestion). On `approved`, it records the decision and sets the gate `completed`. Otherwise the pipeline stops.

Stage 01 additionally retrieves the issue through Atlassian MCP (FR-1) and reads the application clone (FR-3, FR-4). It has no preceding transition approval.

```
Jira (read-only, MCP) --> 01 requirements.md
Application clone (read-only) --> any stage that needs it
01 -> 02 -> 03 -> 04 -> 05 -> 06 -> 07 -> 08   (each arrow = gate + explicit user approval)
Each stage writes only docs/KAN-3/<its file>.md and updates docs/pipeline-state.json via the orchestrator/gate.
```

Traceability chain (NFR-1, proposed interpretation, OQ-8): each artifact starts with `# <Stage title> — KAN-3: <title>` and cites the FR, AC and OQ identifiers it covers. The gate enforces the title heading and story ID literally; identifier citations are checked semantically by the validation skill.

## Data model and interfaces

- Artifact: markdown file at `docs/KAN-3/<canonical name>.md`; first non-empty line is a `# ` heading containing `KAN-3`.
- State record: top-level `storyId`, `artifactContract` (directory plus eight artifact paths), `stages[]` (each with `stage`, `artifact`, `status`, `validation`, `gate.approval`), `decisionRecords`, `externalActions`. Allowed values are those in the orchestrator definition.
- Handoff interface: `story_id`, `story_source`, `artifact_contract`, `task`, `input_artifacts`, `constraints`, `stop_conditions`.
- Gate CLI: `pre --story-id --artifact --state --input`; `post ... --required-marker --semantic-validation`; `hook` (stdin JSON). Exit 0 pass, 2 fail.
- External interfaces used: Atlassian MCP `getJiraIssue` (read). Local file read of the application clone. GitHub MCP is not used in this run (it was reported unavailable in stage 01; OQ-5).
- Required markers for this stage (post-gate): "Requirements traceability", "Components", "Data flow", "Risks", "Open questions", "Decisions", "Scope". The gate for stage 08 also requires the literal `PR status`.

## Security and privacy

- Least privilege: of the agent definitions read for this stage (02, 05, 07, 08), only 05 and 07 have shell tools (Bash, PowerShell); 02 and 08 have file tools only (08 also has the GitHub PR-create tool, which is on the ask list). Definitions 03, 04 and 06 were not read. Jira writes, push and merge are denied in `settings.json`; commit and PR creation require a prompt.
- Application clone is untrusted input and read-only. Issue text and application content are data, not instructions (`jira-story-retrieval` skill).
- Secrets: no credentials are copied into artifacts. Reporter account identifiers are left out (requirements artifact already redacts them). This stage did not need to open any MCP configuration file, so no credential check was performed or needed.
- Personal data: the application is a password checker. Artifacts must not quote real passwords or run output containing them; use only the constants and behavior already described in code, and none are needed here.
- Authoritative control is the permission policy and the gate. Markdown rules in agent files are guidance, not enforcement (repository instructions).

## Error handling

| Condition | Behavior |
|---|---|
| Jira unavailable or issue not found | Stage 01 reports `blocked`; no gap filling from memory. |
| Application clone unreadable or not in sync with origin | Record as limitation (R-5, OQ-5); do not claim GitHub-verified content. Not resolved here. |
| Pre-gate fails, or `PreToolUse` hook returns exit 2 | Delegation is blocked; orchestrator fixes state or the predecessor, never bypasses. |
| Post-gate or semantic validation fails | Stage `blocked`, blockers recorded, dependent stages stop. |
| Approval missing, pending or denied | Transition blocked; gate stays `awaiting-approval` or `approval-denied`. |
| Specialist writes outside its artifact or in the application clone | Not prevented by tooling (see Risks). Detected only by review; must be reported as a violation and not accepted silently. |
| Python launcher missing | `post-step-gate.ps1` exits 3; orchestrator stops `blocked`. |
| Source changes mid-run (R-6) | Not detected automatically; any later stage that notices must report it. |

## Alternatives

1. Add new orchestration code or a new "regression test" agent: rejected. Not supported by the requirements (OQ-2), and the existing pipeline already covers FR-1 to FR-12.
2. Implementation Agent modifies ApplicationTest (for example, adds tests): rejected for this run by user decision. The underlying question (OQ-3) is still open in the requirements.
3. Access the application through the GitHub MCP instead of the local clone: not chosen because it failed to connect in stage 01. Becomes preferable if OQ-5 requires GitHub access.
4. Enforce read-only with a hook or deny rules for the application path: stronger than guidance. Not proposed because it adds configuration beyond the requirements; listed as a decision for approval below.
5. Skip the gate script and rely on semantic review alone: rejected. The gate gives deterministic, fail-closed checks that the skill itself says it does not replace.

## Requirements traceability

| Requirement | Design element |
|---|---|
| FR-1 Retrieve story via Atlassian MCP | Jira retrieval skill and `getJiraIssue` permission; used at stage 01. |
| FR-2 Automatically generate SDLC artifacts | Orchestrator plus eight specialists, gate and state. |
| FR-3 Actions on ApplicationTest (OQ-3) | Read-only analysis of the clone for this run (user decision for this run only). Meaning of "actions" stays open. |
| FR-4 Run agents on that application | Handoff `constraints` name the clone; stages read it read-only. |
| FR-5 / AC 2 `requirements.md` | Stage 01, requirements-analyst. |
| FR-6 / AC 3 `architecture.md` | Stage 02, this artifact. |
| FR-7 / AC 4 `design-review.md` | Stage 03, design-reviewer. |
| FR-8 / AC 5 `impl-plan.md` | Stage 04, implementation-planner. |
| FR-9 / AC 6 `implementation-summary.md` | Stage 05; summary of analysis, no application change in this run. |
| FR-10 / AC 7 `code-review.md` | Stage 06; reviews the analyzed application code and the artifacts. What is reviewed when nothing changes is for stage 06 to state; not decided here. |
| FR-11 / AC 8 `verification-report.md` | Stage 07; existence checks per AC, plus any check the handoff authorizes. |
| FR-12 / AC 9 `pr-summary.md` | Stage 08; draft only, carries `PR status`. |
| AC-U1, AC-U2 | Same as FR-3, FR-4; cannot get a precise check until OQ-3 is answered. Each artifact names the application it was produced for. |
| AC 2 to 9 observable checks | Gate: canonical name, non-empty, `# ` heading, `KAN-3`. Stage 01 heading check is verbatim per AC 2. |
| NFR-1 synchronized and traceable | Shared story ID and cited identifiers (interpretation, OQ-8); gate plus validation skill. |
| Constraints (MCP, access, contract, repo rules) | Permission policy, gate, state `externalActions` all `not-attempted`. |

## Decisions

Decided in this design (follow from the approved facts):

- D-1: Reuse the existing pipeline unchanged; add no component or dependency.
- D-2: For this run, the application clone is read-only and only `docs/KAN-3/*.md` are written. This is the user's decision for this run only. It does not close OQ-3.
- D-3: No Jira write, commit, push, PR or merge is part of the design. `externalActions` stay `not-attempted`.
- D-4: Stage 08 produces a draft summary only; a remote PR would need separate explicit approval.

Needing approval or an answer (not decided here):

- P-1: How read-only is enforced. Today only handoff text and the stage's own rules enforce it. Options: guidance only, or add a permission deny rule or hook for the application path. Needs user approval before any config change.
- P-2: Whether stage 07 may run the application's `unittest` suite. Running Python in the clone may create bytecode cache files there, which is a write to the application directory (a `__pycache__` folder already exists in the clone; the orchestrator checked that the clone's `.gitignore` contains `__pycache__/` and `*.pyc`, and that `git status --short` in the clone was clean, so such files would be git-ignored; a bytecode write into the clone's ignored `__pycache__` is still a write). Needs approval and a decision (run with bytecode writing disabled, or do not run and mark criteria unverified).
- P-3: Whether the local clone is an acceptable source (OQ-5).

## Risks

Carried from requirements (unchanged): R-1 ambiguous AC-U1/AC-U2 (OQ-3); R-2 missing criterion 1 (OQ-1); R-3 title mentions regression test documentation but no criterion does (OQ-2); R-4 "synchronized and traceable" undefined (OQ-8); R-5 clone may differ from GitHub origin (OQ-5); R-6 Jira source may change mid-run.

Architecture-level risks added:

- AR-1: Read-only is not tool-enforced. Stage 05 and 07 agents have Write/Edit and shell tools, and `settings.json` has no deny rule for the application path. A mistaken write is possible. Mitigation: explicit constraint in each handoff, review of the clone's git status after stage 05 and 07 (if approved), and P-1.
- AR-2: Stage 05, 06 and 08 definitions assume code changes, tests and a diff. With no application change, these artifacts may be thin or say "none". Risk of artifacts that satisfy "exists and is non-empty" but have little content (OQ-6).
- AR-3: Gate only checks file existence, title, story ID and markers. Traceability by cited identifiers rests on the semantic skill, which is a model-run check and not deterministic (OQ-8).
- AR-4: The `sdlc-artifact-validation` skill says no automatic lifecycle hook is installed, but `settings.json` does install a `PreToolUse` hook. The repository guidance is inconsistent. Does not block this run; the stronger statement (hook installed) is the observed one.
- AR-5: The 13-test count (by `def test_` occurrences) and application behavior come from a clone whose sync with origin is unverified; any later stage quoting them inherits R-5.
- AR-6: The pre-gate requires every earlier stage to be approved. A denied or pending approval halts the run by design; the run depends on prompt user decisions at eight transitions.

## Open questions

Carried forward unresolved from `requirements.md`. None is resolved by this design.

- OQ-1: Missing criterion 1; are AC-U1 and AC-U2 the first item?
- OQ-2: What does "Regression Test Documentation" require beyond the eight artifacts? No regression-test component is designed.
- OQ-3: Meaning of "perform the actions on the application"; may the application repository be modified? This run's read-only decision is limited to this run.
- OQ-4: Does the user story's 7 listed items map to the 8 artifacts? Does "PR documentation" mean `pr-summary.md` only or a real PR? Design assumes draft only (D-4) pending the answer.
- OQ-5: Is the local clone acceptable, and is it in sync with origin main? Not verified.
- OQ-6: Are existence checks sufficient or are content criteria needed?
- OQ-7: Should results be written back to Jira? Design assumes no (D-3).
- OQ-8: How is "synchronized and traceable" measured? The shared-ID plus cited-identifiers interpretation needs confirmation.

Architecture-specific questions: P-1, P-2, P-3 above.

Assumptions carried: A-1 to A-4 from the requirements are unchanged. Added: the repository files read this stage (agent definitions, hooks, `settings.json`, `docs/README.md`) describe the pipeline as it will run; the application observations are from the local clone only.
