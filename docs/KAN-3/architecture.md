# Architecture — KAN-3: Agentic SDLC Automation for Regression Test Documentation.

## Context and goals

Source of truth: `docs/KAN-3/requirements.md` (FR-1..FR-12, AC1..AC12, assumptions A1-A4, risks R1-R5, open questions OQ1-OQ10). Jira was not called in this stage.

KAN-3 asks for an Agentic SDLC workflow that retrieves a Jira story through Atlassian MCP, generates eight fixed Markdown artifacts under `docs/<story-id>/`, gates the phases with approvals, and can create a PR through GitHub MCP.

This repository already contains such a pipeline: an orchestrator, eight stage specialists, two skills, a deterministic gate script with one registered hook, permission rules and a state file. So the minimal architecture is to adopt the existing pipeline as the solution. This document maps each requirement to it and records the gaps. It adds no new component.

Goals:
- Satisfy FR-1..FR-12 with the existing components.
- Make every gap explicit. Do not close a gap that depends on an open question without user approval.
- Stay in scope (A4). No regression-test content, no Jira write-back.

Non-goals: new services, a database, a UI, Jira write-back, regression-test content generation, and any decision that resolves OQ1-OQ10.

## Components and responsibilities

| Component | Path | Responsibility |
|---|---|---|
| Orchestrator `sdlc-pipeline-orchestrator` | `.claude/agents/00-sdlc-pipeline.md` | Runs stages 01-08 in order. Resets `docs/pipeline-state.json` per run. Sends the 7-field handoff. Runs the pre and post gates and the validation skill. Asks the user for approval at each transition. Records state. |
| Stage specialists (8) | `.claude/agents/01..08-*.md` | Each writes exactly one artifact (instruction-level rule). Stage 01 holds the read-only Atlassian tool `mcp__atlassian__getJiraIssue`. Stage 08 holds `mcp__github__create_pull_request`. |
| Skill `jira-story-retrieval` | `.claude/skills/jira-story-retrieval/SKILL.md` | Defines how to read the Jira story, the output schema, `Not specified` markers, and blocked/needs-clarification handling. |
| Skill `sdlc-artifact-validation` | `.claude/skills/sdlc-artifact-validation/SKILL.md` | Semantic checks: identity, traceability, cross-artifact consistency, evidence, blockers and approvals. |
| Gate script | `hooks/scripts/sdlc-stage-gate.py` | Fail-closed `pre`, `post` and `hook` modes. Checks path containment, canonical filenames, contract membership, story identity, prior stage `completed`, validation `passed`, no blockers, approval `approved` with a decision and rationale, and later stages `not-started`. `post` records validation and sets the gate to `awaiting-approval`. It never approves. |
| Post-step runner | `hooks/scripts/post-step-gate.ps1` | Launches the gate script's `post` mode (`py -3`, else `python`). Exit 3 if Python is missing. |
| PreToolUse hook | `.claude/settings.json` (`matcher: Agent\|Task`) | Runs the pre gate before any specialist delegation. Exit 2 blocks the call. This is the only mechanically enforced gate. |
| Permission rules | `.claude/settings.json`, `.claude/settings.local.json` | Allow `getJiraIssue`. `ask` for `mcp__github__create_pull_request`, `git commit` and `gh pr create`. Deny Jira and Confluence writes, GitHub merge and file writes, `git push` and `git merge`. |
| MCP config | `.mcp.json` | Registers the `github` and `atlassian` HTTP MCP servers. |
| State file | `docs/pipeline-state.json` | Run-scoped state: stages, validation, gates, approvals, `decisionRecords`, `externalActions`. It is state, not a ninth artifact. |
| Artifact contract and format | `docs/README.md` | Eight fixed filenames, one folder per story ID, and the heading format `# <Stage title> — <story-id>: <story title>`. |
| Tests | `hooks/tests/test_sdlc_stage_gate.py` | Unit tests for the gate script. Not executed in this stage. |

## Main flows

1. **Run start.** The orchestrator creates `docs/<story-id>/` and writes a fresh `pipeline-state.json` (`storyId`, `artifactContract`, and eight stage records with `artifact` paths). It resolves the Jira story with the `jira-story-retrieval` skill (FR-1).
2. **Per stage N.**
   - Set stage N to `in-progress`.
   - Delegate to the specialist with the handoff. The PreToolUse hook runs the pre gate and blocks on failure.
   - The specialist writes its single artifact (FR-2..FR-9, FR-10).
   - The orchestrator runs the validation skill, then `post-step-gate.ps1` with `-SemanticValidation passed|failed|not-run`.
   - On a pass the gate becomes `awaiting-approval`. On a failure the stage is `blocked` and the pipeline stops.
3. **Approval (FR-11).** The orchestrator asks the user with AskUserQuestion, records the decision in `decisionRecords` and in the stage `gate.approval`, then sets the gate to `completed`. `pending` or `denied` blocks the next delegation through the pre gate and the hook.
4. **Stage 08 and PR (FR-9, FR-12).** `pr-summary.md` is a draft with `PR status: draft summary only` by default. A remote PR needs separate explicit approval and verified prerequisites: repository, base branch, head branch, head branch pushed, and prior checks passed. `ask` permission applies to the MCP call. Push is denied by policy.

```
Jira --(Atlassian MCP, read)--> Orchestrator --> [pre gate/hook] --> Specialist N --> docs/<id>/<artifact>.md
                                     ^                                                      |
                                     |-- user approval <-- [post gate + validation skill] <-+
                                     v
                               pipeline-state.json         Stage 08 --(GitHub MCP, ask + approval)--> PR (optional)
```

## Data model and interfaces

- **Handoff (orchestrator to specialist):** `story_id`, `story_source`, `artifact_contract`, `task`, `input_artifacts`, `constraints`, `stop_conditions`.
- **Completion report (specialist to orchestrator):** YAML with `status`, `story_id`, `output_artifacts`, `summary`, `evidence`, `blockers`, `approval`.
- **Artifact:** Markdown at `docs/<story-id>/<canonical name>`. The first line is the `# <Stage title> — <story-id>: <story title>` heading.
- **State schema:** defined in the orchestrator's "Pipeline state" section.
  - Run status: `in-progress | blocked | complete`.
  - Stage status: `not-started | in-progress | completed | blocked`.
  - Validation status: `not-run | passed | failed`.
  - Gate status: `not-evaluated | awaiting-approval | approval-denied | blocked | completed`.
  - Approval status: `not-required | pending | approved | denied`.
  - `externalActions`: `jiraWrite`, `githubPr`, `push`, `merge`, each `not-attempted` until an approved and verified action.
- **Gate CLI:** `sdlc-stage-gate.py pre|post|hook`, with JSON on stdout and exit 0 (pass) or 2 (fail). Hook errors go to stderr.
- **External interfaces:** Atlassian MCP (`getJiraIssue`, read-only) and GitHub MCP (`create_pull_request`, gated).

## How the existing pipeline meets each requirement

| Req | Status | Basis and gap |
|---|---|---|
| FR-1 / AC1 | Satisfied by design, with one item to verify | The skill requires reading the exact issue through `getJiraIssue`. The tool is allow-listed. The requirements artifact records retrieval evidence for this run. **To verify (G9):** the orchestrator's `tools` list in `00-sdlc-pipeline.md` does not include `mcp__atlassian__getJiraIssue`. Only `requirements-analyst` has it. `pipeline-state.json` says the orchestrator read Jira this run. The retrieval path (orchestrator or stage 01) is not unambiguous in the definitions. Field coverage and unreadable-issue handling depend on OQ8. |
| FR-2..FR-9 / AC2-AC9 | Satisfied by design | One specialist per artifact (`01..08-*.md`) with a canonical filename in the gate script's `STAGE_FILES`. Content bar is only the `docs/README.md` convention plus each agent's "Required output" list (R5, OQ7). Stage 01 is complete in the current state. |
| FR-10 / AC10 | Satisfied, with a limit | The gate enforces repo containment, the canonical filename and membership in `artifactContract.artifacts`. It does not check that the directory equals `docs/<story-id>/`. That relies on the orchestrator writing the contract correctly (A1). "Each agent writes only its own artifact" is an instruction. Specialists hold `Write`/`Edit` without path restriction (G6). |
| FR-11 / AC11 | Largely satisfied | Pre gate and hook block on a missing, `not-required`, `pending` or `denied` approval and on a missing decision or rationale. Gaps: (a) the post gate and the approval step are orchestrator-run, not hook-enforced (README "Not built yet"). (b) The orchestrator writes the state file the hook trusts, so approval is self-attested (G3). (c) There is no defined rework path after `approval-denied` (OQ5). (d) The orchestrator text says "eight transitions", but there are seven (01→02..07→08) (G4). Which transitions need gates and who approves is OQ5. |
| FR-12 / AC12 | Capability configured, not verifiable here | `pr-summary-creator` has `mcp__github__create_pull_request`, the permission is `ask`, and the policy requires separate approval. The workspace is not a git repository (R4), `git push` is denied, and the target repo and base are unspecified, so the prerequisites cannot be confirmed (G2). Whether "can be created" means capability only is OQ4. No PR is created by this design. |
| "Synchronized and traceable" | Partial | The validation skill checks references, identity and cross-artifact consistency semantically. No machine check exists beyond the story ID substring and supplied literal markers. The default marker is only `PR status` for stage 08. There is no measurable definition (R2, OQ3, G5). |

## Gaps register

| ID | Gap | Evidence | Depends on |
|---|---|---|---|
| G1 | A GitHub token appears to be stored in plaintext in `.mcp.json`. `README.md` says the token is read from an environment variable. The value is redacted here. | `.mcp.json` `Authorization` header | OQ10. Security. Needs user action. |
| G2 | The workspace is not a git repository. Repo, base and head prerequisites for FR-12 cannot be met. | Environment, R4 | OQ4 |
| G3 | Approvals are written by the orchestrator. No independent mechanism verifies that the user decision occurred. | `00-sdlc-pipeline.md`, `README.md` "Not built yet" | OQ5 |
| G4 | Doc inconsistencies. "Eight transitions" should be seven. The validation skill says no automatic lifecycle hook is installed, but `settings.json` registers a PreToolUse hook. | `00-sdlc-pipeline.md`, `SKILL.md` | None. Housekeeping. |
| G5 | There is no measurable traceability or synchronization check. | Skill is semantic only | OQ3 |
| G6 | The single-artifact-per-agent rule is not mechanically enforced. | Agent `tools` lists | OQ7 |
| G7 | The post gate checks only a leading `# ` and a story ID substring, not the full heading format. | `run_post` | OQ7 |
| G8 | `.token-optimization.md`, referenced by `CLAUDE.md`, does not exist. | Glob, README | None |
| G9 | The orchestrator's Jira read path is ambiguous (see FR-1 row). | Agent definitions vs state | OQ8 |
| G10 | The post gate has no registered hook. The runner depends on orchestrator discipline. | `README.md` | OQ5 |

## Security and privacy

- Jira is read-only. Write tools are denied in `settings.json`. Issue text is treated as untrusted data (per the retrieval skill).
- External writes (Jira, PR, push, merge) require explicit user approval. Deny rules block push, merge, GitHub file writes and Jira writes.
- The PR path is `ask`-gated and requires verified prerequisites. A PR is never claimed without a verified response.
- **G1:** a credential in a tracked config file is a secret-exposure risk and conflicts with the `CLAUDE.md` redaction rule. This document does not reproduce it. Recommended user action, which is not performed here: revoke or rotate the token, and supply it from the environment variable the README describes. This is a configuration change outside KAN-3's stated ACs, so it needs user approval.
- Artifacts must not contain secrets or personal data. Any broader NFR is OQ10.

## Error handling

- Missing or invalid state, wrong story ID, a missing or empty prior artifact, an out-of-order stage or an unapproved transition: the gate returns exit 2 and the hook blocks the delegation.
- Semantic validation `failed` or `not-run`: validation does not pass, the stage becomes `blocked` or `in-progress`, and the gate becomes `blocked` with blockers recorded.
- Jira unreadable: the skill sets `blocked` and requests readable text (the skill, not stated in the source; see OQ8).
- Missing Python: the runner exits 3 and the orchestrator stops as `blocked`.
- Approval `pending` keeps the gate `awaiting-approval`. `denied` keeps it `approval-denied`. The pipeline stops either way.
- A missing gate script or skill means the orchestrator stops as `blocked`. It does not substitute its own judgment.

## Alternatives

| Option | Description | Assessment |
|---|---|---|
| A. Adopt existing pipeline unchanged (baseline) | Use the current components. Record gaps G1-G10 as risks. Verification checks the ACs as file existence plus gate evidence. | Meets scope with no new code. R2 and R5 mean ACs reduce to existence checks until OQ3 and OQ7 are answered. |
| B. Targeted hardening | Small changes if approved. Examples: fix G4 wording, verify G9, add a stricter heading or traceability check to the gate script (needs OQ3 and OQ7), and move the token to the env variable (G1). | Candidate only, none decided. Each item that adds a requirement needs user approval. Items G1 and G4 are non-requirement fixes. |
| C. New orchestration engine or CI workflow | Replace the Markdown-agent orchestration. | Rejected. Unsupported by the requirements, adds dependencies, and duplicates working components. |

## Risks

R1-R5 carry forward from `requirements.md`. Architecture-specific additions:

- R1 and A4: there is no design element for regression-test content. If OQ1 is answered "yes", Stage 02 must be revisited, and artifact content and the validation checks would change.
- R2 and R5: the pass criteria for AC2-AC9 are file existence only. Stage 07 can verify nothing stronger until OQ3 and OQ7 are answered.
- R3 and R4: FR-12 may stay at the "capability configured" level in this workspace. The PR stage will most likely end as `PR status: draft summary only`.
- Self-attested approvals (G3) weaken the audit value of FR-11. They are acceptable only if OQ5 accepts orchestrator-recorded approvals.
- G1 credential exposure (see Security).
- Not verified in this stage: the gate script and its tests were read, not executed. The Windows `py -3` launcher availability is assumed from the existing configuration.

## Open questions carried forward (not resolved here)

| OQ | Question (short) | Design decisions that depend on it |
|---|---|---|
| OQ1 | Title "Regression Test Documentation" vs ACs | Whether any regression-test artifact or content section is designed (currently none). Scope of stages 05-07. |
| OQ2 | Stray "Acceptance criteria:" heading, are AC1-AC12 complete? | The AC set that traceability is built against. Currently A3. |
| OQ3 | Meaning of "synchronized" and "traceable" | Whether to add machine checks (G5), such as required ID cross-references or a title format check, and what stage 07 tests. |
| OQ4 | AC12 capability vs creation, target repo and base | Whether stage 08 only drafts. GitHub MCP prerequisites. Whether a git repository must exist (G2). |
| OQ5 | Which transitions are gated, who approves, how it is recorded, what happens on denial | Gate topology (currently all seven). Approval recording (G3, G10). Rework path after denial. |
| OQ6 | User story omits the implementation summary, but AC6 requires it | Confirms the eight-artifact set. The design assumes the AC6 set. |
| OQ7 | Required content, format and quality bar per artifact | Content checks beyond file existence. Stricter heading check (G7). Per-agent "Required output" lists remain the only bar. |
| OQ8 | Which Jira fields are needed, and how to handle an unreadable issue | The FR-1 field list. The orchestrator's Jira read path (G9). The blocked-stop behavior (currently assumed). |
| OQ9 | Users beyond the QA Engineer | Who approves at the gates. The audience of the artifacts. |
| OQ10 | Non-functional expectations (performance, security, auditability, redaction) | Auditability of approvals (G3). Credential handling (G1). Redaction checks. |

## Approvals required (none obtained or assumed)

- Any resolution of OQ1-OQ10 (material scope or requirement decisions).
- Any option B hardening item that adds a requirement or changes configuration. This includes the `.mcp.json` token change.
- Any Jira write, PR creation, push or merge. None is performed or proposed by this design.
- The transition 02→03 itself is a user decision for the orchestrator. This artifact does not grant it.

## Requirement-to-design traceability

| Req / AC | Component(s) | Flow | Gap or open question |
|---|---|---|---|
| FR-1 / AC1 | `jira-story-retrieval` skill, `01-requirements.md` (`getJiraIssue`), `settings.json` allow rule, orchestrator | Flow 1 | G9, OQ8 |
| FR-2 / AC2 | `01-requirements.md`, `STAGE_FILES["01"]` | Flow 2 | OQ7, R5 |
| FR-3 / AC3 | `02-architecture.md`, `STAGE_FILES["02"]` | Flow 2 | OQ7, R5 |
| FR-4 / AC4 | `03-design-review.md`, `STAGE_FILES["03"]` | Flow 2 | OQ7, R5 |
| FR-5 / AC5 | `04-implementation-planner.md`, `STAGE_FILES["04"]` | Flow 2 | OQ7, R5 |
| FR-6 / AC6 | `05-implementation.md`, `STAGE_FILES["05"]` | Flow 2 | OQ6, OQ7, R5 |
| FR-7 / AC7 | `06-code-review.md`, `STAGE_FILES["06"]` | Flow 2 | OQ7, R5 |
| FR-8 / AC8 | `07-verification.md`, `STAGE_FILES["07"]` | Flow 2 | OQ7, R2, R5 |
| FR-9 / AC9 | `08-pr-creator.md`, `STAGE_FILES["08"]`, default marker `PR status` | Flows 2 and 4 | OQ7, R5 |
| FR-10 / AC10 | `docs/README.md` contract, `artifactContract` in state, gate `state_artifact` and `contained` checks, orchestrator folder creation | Flows 1 and 2 | G6, G7, A1 |
| FR-11 / AC11 | Gate script `pre` and `hook`, `post` (sets `awaiting-approval`), `02-approval-hook.md`, AskUserQuestion, state `gate.approval` and `decisionRecords` | Flow 3 | G3, G4, G10, OQ5, A2 |
| FR-12 / AC12 | `08-pr-creator.md` (`create_pull_request`), `settings.json` `ask` and `deny` rules, `externalActions.githubPr` | Flow 4 | G2, R3, R4, OQ4 |
| "Synchronized/traceable" (user story) | `sdlc-artifact-validation` skill, heading rule in `docs/README.md`, gate story-identity check | Flow 2 | G5, OQ3, R2 |
| CLAUDE.md constraints (approval, redaction) | `settings.json` permissions, `02-approval-hook.md`, `externalActions` | Flows 3 and 4 | G1, OQ10 |
