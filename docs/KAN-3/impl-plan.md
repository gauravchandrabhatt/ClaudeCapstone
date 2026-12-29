# Implementation Plan — KAN-3: Agentic SDLC Automation for Regression Test Documentation.

Stage 04, implementation-planner. Story: KAN-3 (https://epam-team-aaei4bdj.atlassian.net/jira/browse/KAN-3). Target application: https://github.com/gauravchandrabhatt/ApplicationTest, read through the local clone `C:\Users\gauravchandra_bhatt\OneDrive - EPAM\Application Code` (origin `https://github.com/gauravchandrabhatt/ApplicationTest.git`, branch `main`; sync with origin unverified, OQ-5). Inputs: `docs/KAN-3/requirements.md`, `docs/KAN-3/architecture.md`, `docs/KAN-3/design-review.md`. This artifact plans stages 05 to 08 only. It changes no application file, adopts no design-review recommendation, and dismisses no finding.

## Plan scope and decision status

Approved baseline for this run (from the stage 04 handoff; architecture D-1 to D-4, P-1 to P-3):

- Read-only, docs-only work. No application code change. Stages 05 to 08 each write only their own `docs/KAN-3/<file>.md`.
- Stage 05 writes `implementation-summary.md` recording what was analyzed and that no application change was made.
- Stage 07 may run the application's unit tests with bytecode writing disabled (`PYTHONDONTWRITEBYTECODE=1` or `python -B`), with the clone as working directory.
- The orchestrator runs `git status` on the clone after stage 05 and after stage 07.
- Stage 08 is a draft `pr-summary.md` only. No PR, push, merge, commit or Jira write.

Not decided by this plan: every design-review recommendation that goes beyond that baseline. They are listed in "Required work separated from optional follow-ups" as optional or needing user approval.

**Decision needed before stage 05 begins: DR-03 and DR-04.** The baseline cannot specify what stage 06 reviews (DR-03) or how stage 07 treats AC 8 and AC 9 (DR-04). Tasks 06 and 07 below are therefore incomplete until the user decides. Without a decision, the stage 06 and 07 handoffs would leave those points to the specialists. The design review says the same: DR-03 and DR-04 need the user's decision, and DR-01 to DR-06 are to be "resolved or explicitly accepted by you and recorded" before stage 05 (design-review, "Carried-forward blockers"). Accepting any of them is the user's call, not this plan's.

## Ordered criterion-mapped tasks

Order is strictly sequential: 05, 06, 07, 08. Each stage needs the pre-gate pass, the validation skill, the post-gate, and explicit user approval of the transition before the next stage (orchestrator rules, transitions 04->05, 05->06, 06->07, 07->08). Stage 08 has no outgoing transition approval (gate script sets stage 08 approval to `not-required`).

| Task | Stage and agent | Artifact | Criterion and requirement | Baseline work |
|---|---|---|---|---|
| T-05 | 05, implementation-agent | `implementation-summary.md` | AC 6, FR-9; FR-3, FR-4, AC-U1, AC-U2 (read-only analysis) | See T-05 below |
| T-06 | 06, code-reviewer | `code-review.md` | AC 7, FR-10 | See T-06 below. Review target undefined in baseline (DR-03) |
| T-07 | 07, verification-agent | `verification-report.md` | AC 8, FR-11; NFR-1 | See T-07 below. AC 8 and AC 9 handling undefined in baseline (DR-04) |
| T-08 | 08, pr-summary-creator | `pr-summary.md` | AC 9, FR-12 | See T-08 below |

Cross-cutting: FR-1 and FR-2 are covered by stage 01 (retrieval) and the pipeline as a whole, not by any task in this plan. FR-5 to FR-8 (AC 2 to 5) are delivered by stages 01 to 04. NFR-1 is addressed in every task by the traceability content rule below.

Content rule for every artifact in stages 05 to 08 (NFR-1, interpretation pending OQ-8): first non-empty line is a `# ` heading of the form `# <Stage title> — KAN-3: Agentic SDLC Automation for Regression Test Documentation.`; the artifact names KAN-3, names the application it was produced for, and cites the FR, AC and OQ identifiers it addresses. The gate checks only `# ` on the first line, the story ID string anywhere, and any supplied markers; the heading form and identifier citations are checked semantically (see DR-06 below).

### T-05. Stage 05, implementation summary (AC 6, FR-9)

1. Orchestrator sends the full seven-field handoff. `constraints` must state: read-only analysis of the clone; no source or test edits; no commit, push, PR or Jira write; write only `docs/KAN-3/implementation-summary.md`. This overrides agent 05's default wording ("You may edit source and test files within approved scope"), because the approved scope contains no such edits. `stop_conditions` must say: stop and report `blocked` if any application change seems needed.
2. Specialist reads `requirements.md`, `architecture.md`, `design-review.md`, `impl-plan.md`, then the clone read-only (`checker.py`, `test_checker.py`, `.gitignore`).
3. Specialist writes `implementation-summary.md` covering agent 05's required output items: delivered behavior (none; analysis only), changed paths (application: none; pipeline: its own artifact), requirement and criterion mapping (AC 6, FR-9, AC-U1, AC-U2), exact checks and outcomes (`none` unless a check was run), decisions and deviations, limitations, unresolved blockers.
4. The specialist must not claim any check it did not run. It does not run application tests in baseline (the approved test run is a stage 07 authorization).
5. After the specialist returns: validation skill, post-gate, then orchestrator runs `git status` on the clone and records the result. A non-clean result is reported to the user, not corrected silently.
6. User approves or denies 05->06.

### T-06. Stage 06, code review (AC 7, FR-10)

1. Handoff `constraints` per agent 06 rules: shell use only for read-only inspection (`git diff`, `git status`, `git log`, `git show`); no source or test edits; no builds or test runs unless the handoff asks (baseline does not ask); write only `docs/KAN-3/code-review.md`.
2. Specialist reads `requirements.md` and `implementation-summary.md` (agent 06 minimum) plus the other earlier artifacts the handoff lists.
3. Specialist writes `code-review.md` with agent 06's required output items: story ID and criterion references, reviewed files and diff evidence, findings by severity, remediation and disposition, coverage, security and privacy concerns, residual risks, review limits. It states review limits explicitly if the result is clean. It dismisses no finding.
4. **Not specifiable in baseline (DR-03):** what is reviewed when no application diff exists, and what a clean result means. Agent 06 reviews "the relevant diff"; the architecture says only "for stage 06 to state; not decided here". The user must decide before stage 05; see the DR-03 row below. Until then this task is a placeholder.
5. After the specialist returns: validation skill, post-gate, user approval of 06->07. No clone `git status` check is in the approved baseline after stage 06 (see DR-02 below).

### T-07. Stage 07, verification (AC 8, FR-11; NFR-1)

1. Handoff `constraints` must authorize the approved test run explicitly, because agent 07 runs shell checks only when the handoff requests and authorizes them. Approved form: run the application's unit tests with bytecode writing disabled (`PYTHONDONTWRITEBYTECODE=1` or `python -B`), working directory the clone. The exact command line is for the orchestrator to write into the handoff; the plan fixes only the two approved properties (bytecode disabled, clone as working directory). Observed this stage: `test_checker.py` contains 13 `def test_` definitions (9 in `CheckPasswordTests`, 4 in `MainTests`); this is a count of definitions, not a run result.
2. `constraints` also: no source or test edits; write only `docs/KAN-3/verification-report.md`; record counts and pass or fail only, not test inputs or captured output (the test file holds literal fixture passwords; design-review security notes).
3. Specialist writes `verification-report.md` with agent 07's required output items: story ID, per-requirement and criterion outcomes, exact checks or commands and results, skipped checks and reasons, reproducibility notes, unverified criteria, final verification status, blockers. A pass requires a check run in this run with an observed result; anything else is marked unverified with the reason.
4. **Not specifiable in baseline (DR-04):** AC 8 and AC 9 cannot be confirmed by stage 07 because `verification-report.md` is the file being written and `pr-summary.md` does not exist yet. Also not fixed in baseline: which read-only checks (for AC 2 to 7) the handoff authorizes beyond the unit-test run. The user must decide before stage 05; see the DR-04 row below.
5. After the specialist returns: validation skill, post-gate, then orchestrator runs `git status` on the clone and records the result. User approves or denies 07->08.

### T-08. Stage 08, draft PR summary (AC 9, FR-12)

1. Handoff `constraints`: draft only; no PR creation (do not use `mcp__github__create_pull_request`), no push, merge, commit or Jira write; write only `docs/KAN-3/pr-summary.md`.
2. Specialist reads requirements, implementation-summary, code-review and verification artifacts (agent 08 minimum). It blocks on missing review, missing verification, or unresolved blockers.
3. Specialist writes `pr-summary.md` with agent 08's required output items: story ID, source link, context, covered requirements or criteria, changed-file, test and review evidence, risks, reviewer checklist, and the literal `PR status: draft summary only`. The gate adds `PR status` as a default marker for stage 08. Agent 08 also requires the closing line it defines for PR descriptions; the design review notes it is decorative and read aloud by screen readers (a note, not a defect).
4. The summary reports the evidence as recorded: no application file changed (per the `git status` results from T-05 and T-07), pipeline artifacts under `docs/KAN-3/` only.
5. After the specialist returns: validation skill, post-gate. The gate records stage 08 approval as `not-required` and the gate `completed` on pass. Final report to the user states `externalActions` (`jiraWrite`, `githubPr`, `push`, `merge`) remain `not-attempted`.

## Expected files

Written in this plan's scope (stages 05 to 08), one each, by its own stage only:

| Stage | File |
|---|---|
| 05 | `docs/KAN-3/implementation-summary.md` |
| 06 | `docs/KAN-3/code-review.md` |
| 07 | `docs/KAN-3/verification-report.md` |
| 08 | `docs/KAN-3/pr-summary.md` |

Also changed by the orchestrator and gate scripts, not by the specialists: `docs/pipeline-state.json` (stage status, validation, gate, approvals, decision records).

Not changed: `checker.py`, `test_checker.py`, `.gitignore` and anything else in the application clone; `.claude/settings.json`, `.claude/settings.local.json`, agent and skill definitions, hook scripts; `requirements.md`, `architecture.md`, `design-review.md` and this file (after stage 04). `.mcp.json` is not opened.

Application files observed (clone listing this stage): `checker.py`, `test_checker.py`, `.gitignore`, and a `__pycache__` folder holding `checker.cpython-314.pyc` and `test_checker.cpython-314.pyc`. `.gitignore` contains `__pycache__/` and `*.pyc`.

## Dependencies

- Stage 04 approval (03->04 and 04->05) by the user, through the orchestrator. This plan does not approve anything.
- User decision on DR-03 and DR-04 before stage 05 (see above). Other open design-review findings: the review asks that DR-01 to DR-06 be resolved or explicitly accepted before stage 05; this plan records them as open and does not accept them.
- Stage order: 05 needs 01 to 04 `completed`, validated and approved; 06 needs 05; 07 needs 06; 08 needs 07 (pre-gate rules; `PreToolUse` hook runs the same gate on delegation).
- Python launcher `py -3` for the gate; a missing launcher stops the run (`post-step-gate.ps1` exit 3).
- A working Python interpreter on the path for the stage 07 test run (not verified in this stage; stage 07 reports it as a limitation or skip if unavailable).
- Application clone readable at the path above; sync with origin unverified (P-3 approved as source; OQ-5 open).
- No Atlassian or GitHub tool is needed by stages 05 to 08 in baseline. Agent 08 has `mcp__github__create_pull_request`, which stays unused.

## Checks and tests

Per stage, in baseline:

| Check | When | Who | What it shows |
|---|---|---|---|
| Pre-gate (`sdlc-stage-gate.py pre`, also via `PreToolUse` hook) | Before each delegation | Orchestrator / hook | Predecessors `completed`, `passed`, `approved`; later stages `not-started`; inputs non-empty |
| Artifact-validation skill | After each stage | Orchestrator | Identity, traceability, consistency, evidence, blockers (semantic, model-run, not deterministic) |
| Post-gate (`post-step-gate.ps1`) | After each stage | Orchestrator | Canonical file name, non-empty, first line starts with `# `, `KAN-3` present, supplied markers present; stage 08 default marker `PR status` |
| `git status` on the clone | After stage 05 and after stage 07 | Orchestrator | Tracked or untracked changes in the clone. It does not list files matched by `.gitignore` (DR-01) |
| Application unit tests with bytecode writing disabled | Stage 07 | verification-agent | 13 test definitions are present in `test_checker.py` (observed here); the run result is not known until stage 07 |
| User approval of each transition | After each stage | User, via AskUserQuestion | Only the user approves; no agent message does |

AC 6 to AC 9 observable checks (requirements: exists, non-empty, canonical path) are applied by the post-gate for each file at its own stage. Not covered in baseline: AC 8 and AC 9 confirmation by stage 07 (DR-04), and any test result mapped to a KAN-3 criterion (DR-10; the unit-test result concerns the application, not AC 2 to 9).

Required markers: baseline relies on the gate's built-in checks and the stage 08 default `PR status`. Any other marker is the orchestrator's choice and is not set by this plan (see DR-05 and DR-06 below).

## Validation approach

- Each stage is judged against its agent definition's required-output list and the baseline constraints above, by the validation skill and the post-gate, and then by the user.
- Traceability (NFR-1, OQ-8 interpretation): each artifact shares story ID KAN-3, names ApplicationTest, and cites the FR, AC and OQ identifiers it addresses. Checked semantically.
- Read-only compliance: orchestrator `git status` on the clone after stage 05 and after stage 07, compared against the clean state recorded before the run. Its blind spots (ignored files, stage 06) are stated in DR-01 and DR-02 and not closed here.
- No pass is claimed without an observed check. Stage 07 marks unverified anything it did not check, with the reason.
- Any application change found, any specialist write outside its own artifact, or any external action is reported to the user as a violation and is not accepted silently (architecture error-handling table).
- Not verified by this stage: Jira content, hook behavior at runtime, gate unit tests, the clone's sync with origin. This plan makes no claim about them.

## Operational and rollback notes

- No application deployment, no configuration change, no dependency. The work is markdown plus state-file updates.
- Rollback for a stage artifact: re-run that stage and overwrite its own file, or have the orchestrator reset that stage's state. Do not delete or revert files outside `docs/KAN-3/` and `docs/pipeline-state.json`.
- Working-tree note: at session start `git status` showed `docs/KAN-3/` files modified or deleted relative to commit `1473056` (the prior run's artifacts). Do not use `git checkout`, `git restore` or `git reset` to "roll back" without the user's approval, because that could overwrite this run's files or restore the earlier run's.
- If a stage 05 or stage 07 `git status` check shows a change in the clone, stop, report it to the user, and do not revert it without explicit approval.
- Run state: `docs/pipeline-state.json` is written by the orchestrator through a temp file and `os.replace`. A OneDrive sync lock could make the replace fail on Windows; this is a possibility only, not tested. If it fails, stop and report.
- Stage 07's test run, even with bytecode writing disabled, is the one approved step that executes code in the clone directory. Existing `.pyc` files in `__pycache__` are not written by it when the setting is honored. Whether the setting was honored is not visible to `git status` (DR-01).
- `externalActions` (`jiraWrite`, `githubPr`, `push`, `merge`) are all `not-attempted` in the baseline and must stay so. A real PR, push, merge or Jira write needs separate explicit user approval and is not part of this plan.
- The source may change mid-run (R-6); no automatic detection in baseline (DR-12 is optional).

## Required work separated from optional follow-ups

### Required work (approved baseline only)

1. T-05: write `implementation-summary.md` as an analysis record with no application change; orchestrator `git status` on the clone after stage 05.
2. T-06: write `code-review.md` under agent 06's read-only rules. The review target is not defined by the baseline (DR-03 pending).
3. T-07: write `verification-report.md`; run the application's unit tests with bytecode writing disabled from the clone as working directory; orchestrator `git status` on the clone after stage 07. AC 8 and AC 9 handling is not defined by the baseline (DR-04 pending).
4. T-08: write a draft `pr-summary.md` with the literal `PR status: draft summary only`; no PR, push, merge or Jira write.
5. Per stage: pre-gate, validation skill, post-gate, explicit user approval of the transition; state updates by the orchestrator.
6. In every handoff: the baseline `constraints` and `stop_conditions` above.

Needs a user decision before stage 05, because the baseline cannot specify it:

- **DR-03** (stage 06 review target and meaning of a clean result).
- **DR-04** (how AC 8 and AC 9 are verified or reported, and the stage 07 authorization list).

### Optional follow-ups or needing user approval (none decided here)

Each item goes beyond the baseline. The plan neither adopts nor rejects them. All remain open.

| ID | Recommendation (design-review) | What it would change | Stage affected | Needs user approval because |
|---|---|---|---|---|
| DR-01 | Record `git status --short --ignored` and name, size and timestamp of files under the clone's `__pycache__/` before stage 05, repeat after stage 07 and compare; give stage 07 the exact command with the variable set and no other command | Check method for the approved clone check; stage 07 handoff wording. Baseline check cannot see ignored `.pyc` files | 05 (pre-check), 07 | Changes the approved check method (decision (b)); the review says it stays inside decisions (b) and (c), but adopting it is the user's choice |
| DR-02 | Run the clone check after stage 06 too; state in the stage 05 handoff that no source or test edits are in scope and to stop and report if one seems needed; limit stage 06 shell use to read-only git commands, no test run | Adds a third clone check (after 06), which exceeds approved decision P-1; handoff wording for 05 and 06 | 05, 06 | Exceeds P-1. Note: the baseline handoffs above already carry the no-edit and read-only constraints from the agent 06 rules; only the extra check after stage 06 is beyond baseline |
| DR-03 | Have the plan define the stage 06 review target and clean-result meaning; candidate: the earlier artifacts for consistency and evidence, plus a read-only check that no application diff exists | Defines what `code-review.md` contains and how it is judged | 06 (and the stage 06 handoff) | Scope decision. **Must be decided before stage 05.** This plan does not define it |
| DR-04 | Decide how AC 8 and AC 9 are verified; candidate: stage 07 marks both "not verifiable at this stage", points to the stage 07 post-gate result, and the orchestrator records the stage 08 post-gate result for AC 9; give stage 07 an authorization list (read-only existence and size checks for AC 2 to 7, and the approved test command) | Content of `verification-report.md`; stage 07 handoff authorization; orchestrator state recording | 07 (and 08 recording) | **Must be decided before stage 05.** The baseline authorizes only the test run |
| DR-05 | Assign evidence per requirement: FR-1 to `requirements.md` "Retrieval status" and state `sourceEvidence`; FR-2 to the eight files; FR-3, FR-4, AC-U1, AC-U2 to a required marker `ApplicationTest` in every artifact; NFR-1 to required markers for cited identifiers (for example `FR-`, `OQ-`) | Extra required markers in post-gate calls; handoff wording | 05 to 08 | Adds checks beyond baseline; the markers are the orchestrator's call |
| DR-06 | Document that the heading form and verbatim AC 2 heading are semantic or orchestrator checks; add an orchestrator first-line check or pass the full heading as a required marker; correct the architecture wording at its next revision (architect only) | Gate invocation (marker) or an added orchestrator check; an architecture edit | 05 to 08; architecture revision | Marker choice and any edit to `architecture.md` are outside this plan |
| DR-07 | Run the pre-gate by hand before delegating; treat a hook error other than exit 2 as a failure; confirm hook blocking against Claude Code documentation | Orchestrator practice before each delegation. Agent 00 already asks for the manual pre-gate, so this is mostly confirmation | 05 to 08 | Documentation check is not done in this run; adoption is the user's choice |
| DR-08 | Consider adding the generic Atlassian write tools and other GitHub write tools to `deny` in `.claude/settings.json` | Permission configuration | All (protective); none required for 05 to 08 | Settings change; decision (b) said no settings change for read-only enforcement |
| DR-09 | Correct "eight transitions" to "seven" in the architecture, and note the same in the orchestrator definition | Documentation in `architecture.md` and `00-sdlc-pipeline.md`. No effect on stages 05 to 08 (this plan counts transitions 04->05, 05->06, 06->07, 07->08) | None (document fix) | Edits outside this plan's scope |
| DR-10 | Label any unit-test result in `verification-report.md` as supplementary evidence about the application, mapped to no KAN-3 criterion, never an AC outcome | Wording rule for `verification-report.md` | 07 | Interpretation of what the test run proves; open with OQ-2 |
| DR-11 | State which repository and branch `pr-summary.md` describes (this repository, `TaskBranch`, docs changes only, no application change) and that no PR is opened | Content of `pr-summary.md`; handoff wording | 08 | Context decision tied to OQ-4 and D-4 |
| DR-12 | Re-read the Jira issue (read-only) before stage 08 and compare `updated` with the recorded value; report any difference | An added read step and comparison by an agent that has an Atlassian tool (agent 08 has none; this would need the orchestrator or another arrangement) | 08 (before) | Adds an external read and a procedure not in baseline. Observed: agent 00 has no Atlassian tool in its list, so who performs the read is itself undecided |

Other optional items noted in the inputs, also not decided: the regression-test deliverable question (OQ-2), content criteria beyond existence (OQ-6), Jira write-back (OQ-7).

### Carried-forward open items (none dismissed)

- DR-01 to DR-12: all open (6 Medium: DR-01 to DR-06; 6 Low: DR-07 to DR-12, per the design review).
- OQ-1 to OQ-8: all open as recorded in `requirements.md`. OQ-3 and OQ-5 stay open despite the run-scoped decisions (read-only; clone accepted as source).
- Decisions D-1 to D-4 and P-1 to P-3 as recorded in the architecture and design review; P-1 to P-3 approved by the user this run for this run only.
- Risks R-1 to R-6 and AR-1 to AR-6, assumptions A-1 to A-4: unchanged and open.
- Approval state at the time of writing: 01->02 and 02->03 approved per the design review; 03->04 pending then; this plan does not approve any transition.

### Blockers

- None prevents writing this plan.
- Before stage 05 can be handed off safely: a user decision on DR-03 and DR-04 (cannot be specified by the baseline). Whether to accept or act on DR-01, DR-02, DR-05 and DR-06 before stage 05, per the design review's conditions, is also the user's call.
