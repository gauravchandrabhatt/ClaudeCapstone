# Design Review — KAN-3: Agentic SDLC Automation for Regression Test Documentation.

Stage 03, design-reviewer. Story: KAN-3 (https://epam-team-aaei4bdj.atlassian.net/jira/browse/KAN-3). Target application: https://github.com/gauravchandrabhatt/ApplicationTest (reviewed through the local clone, read-only). This artifact reviews; it implements nothing, edits neither input artifact, and dismisses no finding.

## Review scope

Reviewed inputs:

- `docs/KAN-3/requirements.md` (FR-1 to FR-12, AC-U1, AC-U2, AC 2 to 9, NFR-1, A-1 to A-4, R-1 to R-6, OQ-1 to OQ-8).
- `docs/KAN-3/architecture.md` (components, data flow, decisions D-1 to D-4, P-1 to P-3, AR-1 to AR-6).

Repository files read (read-only) to check the architecture's factual claims:

- `.claude/agents/00` to `08` (tool lists, rules), `.claude/settings.json`, `.claude/settings.local.json`, `.claude/skills/sdlc-artifact-validation/SKILL.md`.
- `hooks/scripts/sdlc-stage-gate.py`, `hooks/scripts/post-step-gate.ps1`, `docs/README.md`, `docs/pipeline-state.json`.
- Application clone `C:\Users\gauravchandra_bhatt\OneDrive - EPAM\Application Code`: `checker.py`, `.gitignore`, `test_checker.py` (test definitions only), `.git/config` remote URL, `.git/refs` and `.git/logs`, directory listing.

Not done, with reason:

- `.mcp.json` was not opened (credential risk). No credential was needed for this review.
- Jira was not re-queried (this agent has no Atlassian tool). Jira facts in `requirements.md` are taken as recorded; I did not verify them independently.
- No command was executed (this agent has no shell). `hooks/tests/test_sdlc_stage_gate.py` and the application's unit tests were not run. The clone's `git status` was not independently verified; the architecture's "clean" statement is taken from the orchestrator's check.
- `hooks/01-pre-step-hook.md`, `02-approval-hook.md`, `03-post-step-hook.md` and the `jira-story-retrieval` skill were not read.

Approved decisions recorded this run (applied as given, not reviewed for reversal):

- (a) Read-only, docs-only work on the application clone for this run. OQ-3 itself stays open.
- (b) P-1: read-only is enforced by handoff text plus an orchestrator `git status` check of the clone after stages 05 and 07. No settings change.
- (c) P-2: stage 07 may run the application's unit tests with bytecode writing disabled (`PYTHONDONTWRITEBYTECODE=1` or `python -B`).
- (d) P-3: the local clone is an acceptable source; sync with origin is unverified.

## Findings by severity

No Critical or High findings. Twelve findings are open: 6 Medium, 6 Low. Type is one of Confirmed (checked against a file), Inferred (reasoned from evidence, not executed) or Suggestion.

### Medium

| ID | Type | Finding | Affects |
|---|---|---|---|
| DR-01 | Confirmed | The approved `git status` check cannot see the writes that P-2 worries about. The clone's `.gitignore` is `__pycache__/` and `*.pyc`, so `git status --short` ignores bytecode files. A "clean" result does not show that stage 07 wrote nothing. | P-1 (b), P-2 (c), AR-1 |
| DR-02 | Confirmed | The shell-capable agent list is incomplete, and the check schedule leaves a gap. Stage 06 (`code-reviewer`) has `Bash, PowerShell, Write, Edit`. The architecture read only 02, 05, 07 and 08, and listed 05 and 07 as the shell agents. The check runs after 05 and 07 only, so a stage 06 write is not checked until the post-07 check, and a stage 06 write cannot be attributed. Stages 01 to 04 and 08 have `Write, Edit` with no path restriction. Agent 05 is told to "implement" and may "edit source and test files", so its handoff must override that explicitly. | AR-1, P-1 (b), FR-3, FR-4 |
| DR-03 | Confirmed | Stage 06's review target is left undecided ("for stage 06 to state; not decided here"). Agent 06 is built to "review the relevant diff" and the architecture says no application diff exists in this run. Neither the architecture nor the requirements say what stage 06 reviews or what a clean result means, so its output cannot be judged. | FR-10, AC 7, AR-2, OQ-6 |
| DR-04 | Confirmed | Stage 07 cannot verify AC 8 and AC 9 as designed. `verification-report.md` is the artifact stage 07 is writing, and `pr-summary.md` is written by stage 08 after it. The architecture row for FR-11 says "existence checks per AC", but two of eight checks are impossible for that stage. The verification agent also says it may run shell checks only when the handoff authorizes them, and that it must not infer a pass from file presence. | FR-11, FR-12, AC 8, AC 9, AC 2 to 9 observable checks |
| DR-05 | Confirmed | FR-1 to FR-4, AC-U1, AC-U2 and NFR-1 have no named verification evidence or owner. The architecture maps FR-5 to FR-12 to stages. FR-1 (MCP retrieval), FR-2, FR-3 and FR-4 map only to components. "Each artifact names the application it was produced for" and "cites identifiers" are checked by no marker, because the gate takes markers only from the orchestrator's call. | FR-1 to FR-4, AC-U1, AC-U2, NFR-1, OQ-8 |
| DR-06 | Confirmed | The architecture overstates what the gate enforces. In `sdlc-stage-gate.py` the post gate checks that the first non-empty line starts with `# `, that the story ID string appears anywhere in the file, and that supplied markers appear anywhere. It does not check the required form `# <Stage title> — KAN-3: <title>` (docs/README.md rule), the heading position of the story ID, or the verbatim AC 2 heading. "Gate enforces the title heading and story ID literally" and the "Stage 01 heading check is verbatim per AC 2" row in the traceability table read as gate-enforced. Also, `KAN-3` is a substring match, so an artifact for another story such as KAN-30 passes the identity check. | AC 2, NFR-1, AR-3 |

### Low

| ID | Type | Finding | Affects |
|---|---|---|---|
| DR-07 | Inferred | The `PreToolUse` hook fails open on infrastructure errors. The hook command is `py -3 ".../sdlc-stage-gate.py" hook`. The script returns 2 only for a gate failure or bad input. A missing `py` launcher or an uncaught Python exception gives another non-zero code. As I understand Claude Code hook semantics, only exit 2 blocks a tool call. I did not verify that against the product documentation here, and I did not run the hook. The architecture's error table covers a missing launcher only for `post-step-gate.ps1` (exit 3), not for the hook. The orchestrator also runs the pre gate by hand (agent 00), which bounds the impact. | Components (`PreToolUse` hook), Error handling |
| DR-08 | Confirmed | "Jira writes ... denied in `settings.json`" is true only for the tools named. The deny list names `createJiraIssue`, `editJiraIssue`, `transitionJiraIssue`, `addCommentToJiraIssue`, `addWorklogToJiraIssue` and two Confluence tools. This session's Atlassian MCP instructions describe generic `executeWrite` and `executeDestructive` tools; those are not in the deny list, and I have not verified their permission names. The protection that holds today is the per-agent `tools` allowlist (only agent 01 has an Atlassian tool, and only `getJiraIssue`; agent 00 has none). The same applies to GitHub tools other than `push_files`, `create_or_update_file`, `delete_file` and `merge_pull_request`. | D-3, OQ-7, repository constraints |
| DR-09 | Confirmed | AR-6 says "eight transitions". There are seven, 01->02 through 07->08. The gate script sets stage 08 approval to `not-required` and its gate to `completed` on pass. The orchestrator definition makes the same "eight" statement and lists seven. The architecture copies the error. | AR-6, data flow |
| DR-10 | Suggestion | Application test results from the approved P-2 run map to no requirement. AC 2 to 9 and FR-1 to FR-12 concern artifact generation, not `checker.py` behavior, and OQ-2 (regression test documentation) is open. A passing unit-test run could be read as verifying KAN-3. | P-2 (c), FR-11, OQ-2 |
| DR-11 | Suggestion | The repository context for `pr-summary.md` is not stated. Pipeline artifacts live in this repository (branch `TaskBranch`, working tree changed against commit `1473056`, which holds the prior run's KAN-3 files). The application clone has no change. Agent 08 requires "changed-file, test and review evidence" and a PR status line. D-4 says draft only, but not which repository and diff the summary describes. | FR-12, AC 9, OQ-4, D-4 |
| DR-12 | Suggestion | R-6 (source changes mid-run) is "not detected automatically". The state file already records the Jira `updated` timestamp read this run (2026-12-18T14:35+0530), and `getJiraIssue` is allowed. A read-only re-read before stage 08 and a timestamp comparison would detect drift cheaply. | R-6, NFR-1 ("synchronized") |

## Evidence and affected requirement

Evidence for the findings, with the file checked:

- DR-01. `Application Code/.gitignore` lines 1 to 2: `__pycache__/`, `*.pyc`. `__pycache__/checker.cpython-314.pyc` and `test_checker.cpython-314.pyc` exist in the clone. Architecture P-2 states the same fact. Decision (b) names only `git status` as the check.
- DR-02. `.claude/agents/06-code-review.md` line 4: `tools: Read, Grep, Glob, Write, Edit, Bash, PowerShell`. Agent 05 line 33: "You may edit source and test files within approved scope." Architecture "Security and privacy": "Definitions 03, 04 and 06 were not read." `.claude/settings.json` has no rule for the clone path.
- DR-03. Architecture traceability row FR-10. Agent 06 rule: "Review the relevant diff and surrounding files."
- DR-04. Stage order in `00-sdlc-pipeline.md`. Agent 07 rules: "Run checks with Bash or PowerShell only when the handoff requests and authorizes it" and "Never infer a pass from file presence or code inspection alone." The validation skill requires verification to record exact checks or skip reasons.
- DR-05. Architecture "Requirements traceability" table, rows FR-1 to FR-4 and AC-U1/AC-U2. `sdlc-stage-gate.py` `run_post`: markers come only from `--required-marker`, plus `PR status` for stage 08.
- DR-06. `sdlc-stage-gate.py` `run_post`: `first_line.startswith("# ")`, `args.story_id in content`, `marker in content`. `docs/README.md` rule on the heading form. `requirements.md` line 1 does match the verbatim AC 2 heading, so no defect in the artifact itself.
- DR-07. `.claude/settings.json` hook block; `sdlc-stage-gate.py` `main` and `run_hook` exit codes; `post-step-gate.ps1` exit 3 handling.
- DR-08. `.claude/settings.json` deny list; Atlassian MCP server instructions for this session; `tools:` lines of agents 00 to 08.
- DR-09. `00-sdlc-pipeline.md` ("eight transitions ... 01→02 through 07→08"); `sdlc-stage-gate.py` `record_result` (`stage == ORDER[-1]`).
- DR-10. `requirements.md` AC 2 to 9 observable checks; architecture P-2.
- DR-11. `git status` at session start (docs/KAN-3 files modified or deleted against commit `1473056`); `docs/pipeline-state.json` decision record on the fresh run; agent 08 rules.
- DR-12. `docs/pipeline-state.json` `sourceEvidence`.

Architecture claims checked and confirmed:

- Orchestrator and eight specialists, in the stated order; two skills; gate modes `pre`, `post`, `hook`; PS wrapper with exit 3; `PreToolUse` matcher `Agent|Task`; pre-gate conditions (predecessors `completed`, validation `passed`, approval `approved` with decision and rationale, later stages `not-started`, inputs non-empty); post-gate result `awaiting-approval`.
- Permission policy: allow `getJiraIssue`; ask `git commit`, `gh pr create`, `mcp__github__create_pull_request`; deny push and merge variants.
- Agents 02 and 08 have no shell; 08 has `mcp__github__create_pull_request`; 03 and 04 also have no shell; stage 08 default marker `PR status`.
- `test_checker.py` has 13 `def test_` definitions (9 in `CheckPasswordTests`, 4 in `MainTests`).
- `.gitignore` contains `__pycache__/` and `*.pyc`; the clone has a `__pycache__` folder with two `.pyc` files; origin URL is `https://github.com/gauravchandrabhatt/ApplicationTest.git` and branch `main` exists.
- AR-4: the validation skill says "this repository does not install an automatic lifecycle hook", and `settings.json` installs a `PreToolUse` hook. The skill text is stale. The hook covers only the pre gate on delegation; post-step and approval steps are still orchestrator-run.
- `externalActions` are all `not-attempted` in `docs/pipeline-state.json`.
- Requirements-to-architecture mapping FR-5 to FR-12 and AC 2 to 9 is consistent in both artifacts.

Observation, no action requested: the clone's `.git/logs/refs/remotes/origin/main` has one entry, "update by push" of `5f49a53...`, the same SHA as local `main`. That supports sync at the time of that push. A later change on GitHub cannot be excluded without a fetch. This neither confirms nor contradicts decision (d); OQ-5 stays open as recorded.

## Recommendations

For user decision or orchestrator action. None dismisses a finding.

1. DR-01. Make the clone check detect ignored files. Before stage 05, record `git status --short --ignored` and the names, sizes and timestamps of files under `__pycache__/`. Repeat after stage 07 and compare. Give stage 07 the exact command with the variable set, for example `PYTHONDONTWRITEBYTECODE=1 python -B -m unittest` run with the clone as working directory, and no other command. This stays inside decisions (b) and (c); it changes the check method, not settings.
2. DR-02. Extend the clone check to run after stage 06 as well. This goes beyond decision (b), which names stages 05 and 07, so it needs your approval. In the stage 05 handoff, state that approved scope contains no source or test edits and that the stage must stop and report if one seems needed. In the stage 06 handoff, limit shell use to read-only git commands, with no test run.
3. DR-03. Have stage 04 (`impl-plan.md`) define the stage 06 review target and the meaning of a clean result, and ask you to approve it. A candidate: the seven earlier artifacts for consistency and evidence, plus a read-only check that no application diff exists. This is a scope decision for you, not for the reviewer.
4. DR-04. Decide how AC 8 and AC 9 are verified. A candidate: stage 07 marks AC 8 and AC 9 as "not verifiable at this stage" and points to the post-gate result for stage 07, and the orchestrator records the stage 08 post-gate result for AC 9 in state. Give stage 07 an authorization list: read-only existence and size checks for AC 2 to 7, and the P-2 test command.
5. DR-05. Assign evidence per requirement in the plan: FR-1 to `requirements.md` "Retrieval status" and state `sourceEvidence`; FR-2 to the eight files; FR-3, FR-4, AC-U1 and AC-U2 to a required marker `ApplicationTest` in every artifact; NFR-1 to required markers for the identifiers each stage must cite (for example `FR-`, `OQ-`).
6. DR-06. Document that the heading form and the verbatim AC 2 heading are semantic or orchestrator checks. Add a first-line check by the orchestrator, or pass the full heading as a required marker. Correct the architecture wording at the next revision, which only the architect may do.
7. DR-07. Run the gate's pre check by hand before delegating (agent 00 already says so). Treat a hook error other than exit 2 as a failure to investigate. Confirm the hook's blocking behavior against Claude Code documentation before relying on it.
8. DR-08. Consider adding the generic Atlassian write tools and the other GitHub write tools to `deny`. This changes `.claude/settings.json` and needs your approval; decision (b) said no settings change for read-only enforcement, and this is a separate question.
9. DR-09. Correct "eight" to "seven" in the architecture at the next revision, and note the same error in the orchestrator definition.
10. DR-10. Label any unit-test result in `verification-report.md` as supplementary evidence about the application, mapped to no KAN-3 criterion, and never as an AC outcome.
11. DR-11. State in the plan which repository and branch `pr-summary.md` describes (this repository, `TaskBranch`, docs changes only, no application change) and that no PR is opened.
12. DR-12. Before stage 08, re-read the Jira issue (read-only) and compare `updated` with the recorded value; report any difference to the user.

## Security, accessibility, and reliability considerations

Security and privacy:

- The main residual risk is an unintended write to the application clone (AR-1). Current controls are handoff text, the orchestrator check (DR-01 and DR-02 show its limits), and the default permission prompt for writes outside the project. I did not verify the prompt behavior, and it depends on the permission mode the user runs.
- No credential is needed or copied. `.mcp.json` was not opened. `settings.local.json` holds one narrow `allow` rule for the stage 01 post-gate call and MCP server names; it contains no secret.
- `test_checker.py` contains literal test passwords as fixtures. Stage 07 should record counts and pass or fail only, not test inputs or captured output.
- Application and Jira text are untrusted data (stated in the architecture and the retrieval skill). The review found nothing that conflicts with that.
- GitHub PR creation stays on the ask list; push and merge are denied (confirmed). DR-08 covers the gaps in the deny list.

Accessibility:

- No user interface is in scope. The artifacts are markdown. Keep real heading hierarchy and tables with header rows. Agent 08 requires a closing line that starts with a robot emoji for PR descriptions; it is decorative and is read aloud by screen readers. This is a note, not a defect of this design.

Reliability:

- The gate fails closed for gate errors, writes state through a temp file and `os.replace`, and blocks on any predecessor not `completed`, `passed` and `approved`. That is sound for the run.
- Reliance on `py -3` and on user answers at seven transitions means a missing launcher or a pending approval stops the run (the architecture already lists these). DR-07 covers the hook's non-blocking failure path.
- The repository and the clone sit in a OneDrive folder. A sync lock could make the state file replace fail on Windows. I did not test this; it is a possibility, not a finding.
- `sdlc-artifact-validation` is a model-run check and is not deterministic (AR-3). Required markers (DR-05, DR-06) are the available way to add determinism.

## Traceability gaps

- FR-1, FR-2, FR-3, FR-4, AC-U1, AC-U2: no stage-level evidence or marker assigned (DR-05).
- AC 8 and AC 9: not verifiable by stage 07 because the files do not exist when it runs (DR-04).
- FR-10 / AC 7: no review object defined (DR-03).
- AC 2 verbatim heading, heading form for AC 3 to 9, and NFR-1 identifier citations: semantic only, not gate-enforced (DR-06, AR-3).
- FR-12 / AC 9 and OQ-4: repository and diff context for the PR summary undefined (DR-11).
- NFR-1 "synchronized": no check that the source still matches what the artifacts cite (DR-12, R-6).
- P-2 test results link to no requirement (DR-10).
- Mappings that are consistent: FR-5 to FR-12 and AC 2 to 9 to stages 01 to 08 and file names, in both artifacts. OQ-1 to OQ-8 appear unchanged in both.

## Review decision

Decision: proceed to planning with conditions. No finding blocks stage 04 (`impl-plan.md`), which writes only a plan. The design is sound at its core: reuse of the existing pipeline, read-only analysis of the clone, and no external action. The Medium findings DR-01 to DR-06 must be resolved or carried into the plan and the stage 05 to 08 handoffs before stage 05 starts. DR-02 (extra check after stage 06), DR-03 (stage 06 review target) and DR-04 (how AC 8 and AC 9 are verified) need your decision.

All findings stay open. Marking any of them as dismissed or accepted needs your explicit approval. I have not changed the requirements, the architecture, the application or any configuration.

Not independently verified, so no pass is claimed for it: Jira content, the clone's `git status` result, hook behavior at runtime, and the gate's unit tests.

## Carried-forward blockers and approval state

Blockers:

- Hard blockers to stage 04: none.
- Conditions before stage 05: DR-01, DR-02, DR-03, DR-04, DR-05, DR-06 resolved or explicitly accepted by you and recorded in the plan.

Open questions, carried forward exactly as recorded, all still open:

- OQ-1 missing criterion 1; OQ-2 meaning of "Regression Test Documentation"; OQ-3 meaning of "perform the actions" (this run's read-only decision is for this run only); OQ-4 seven user-story items against eight artifacts, and "PR documentation"; OQ-5 local clone as source and its sync with origin main (unverified); OQ-6 existence checks against content criteria; OQ-7 Jira write-back (assumed no); OQ-8 measurement of "synchronized and traceable".

Architecture decisions:

- D-1 to D-4 as decided in the architecture (reuse pipeline unchanged; read-only clone and docs-only writes this run; no Jira write, commit, push, PR or merge; stage 08 is a draft only).
- P-1, P-2, P-3: approved by you this run (decisions (b), (c), (d) above; recorded in `docs/pipeline-state.json` `decisionRecords`). OQ-3 and OQ-5 remain open in `requirements.md`.
- Assumptions A-1 to A-4 and risks R-1 to R-6, AR-1 to AR-6: unchanged and still open. DR-01, DR-02 and DR-09 add detail to AR-1 and AR-6 and do not replace them.

Approval state:

- Transitions 01->02 and 02->03: approved (state file).
- Transition 03->04: pending. This review does not approve it. Only you can, through the orchestrator, and the stage 03 validation and gate have not yet run.
- `externalActions` (`jiraWrite`, `githubPr`, `push`, `merge`): all `not-attempted`.
