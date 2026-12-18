# Design Review — KAN-3: Agentic SDLC Automation for Regression Test Documentation.

## Review scope

- Reviewed: `docs/KAN-3/requirements.md` (FR-1..FR-12, AC1..AC12, A1-A4, R1-R5, OQ1-OQ10) and `docs/KAN-3/architecture.md` (G1-G10, flows, traceability table).
- Checked against repo files: `.claude/agents/00..08-*.md`, `.claude/skills/*/SKILL.md`, `.claude/settings.json`, `.claude/settings.local.json`, `.mcp.json`, `hooks/scripts/sdlc-stage-gate.py`, `hooks/scripts/post-step-gate.ps1`, `hooks/02-approval-hook.md`, `hooks/tests/test_sdlc_stage_gate.py` (test names only), `docs/README.md`, `README.md`, `docs/pipeline-state.json`, `CLAUDE.md`.
- Not done: Jira was not called (per handoff). No code or tests were executed. Claude Code runtime behavior (hook exit-code semantics, tool allowlist semantics for the main-session agent) is reasoned from the files and general knowledge of the tool, not observed. Such points are marked "to verify".
- Secrets: no secret value is reproduced. A repo-wide search for common GitHub token prefixes found no matches.
- Every finding below has disposition `open`. This review dismisses nothing and resolves no open question.

## Claim verification (architecture vs repository)

| Claim | Result | Note |
|---|---|---|
| Eight stage files, `STAGE_FILES` canonical names, `SPECIALIST_STAGES` map | Confirmed | Matches `docs/README.md` and the orchestrator table. |
| Only the PreToolUse hook is registered, matcher `Agent\|Task` | Confirmed | `settings.json`. Post gate is a script run by the orchestrator. |
| Stage 01 holds `getJiraIssue`; stage 08 holds `create_pull_request`; others hold neither | Confirmed | `tools:` lines. Orchestrator has no MCP tool. |
| Permissions: allow `getJiraIssue`; ask PR create/commit; deny listed writes | Confirmed | `settings.json`. `settings.local.json` is not a permission rule set as described (see DR-10). |
| G1 (token in `.mcp.json`) | Remediated in config | `.mcp.json` now uses a `${GITHUB_PERSONAL_ACCESS_TOKEN}` reference. Rotation outstanding (DR-04). Architecture text is stale. |
| G2 (not a git repo) | Confirmed | No `.git` entry in the workspace root. |
| G3 (approvals self-attested) | Confirmed, and wider than stated | See DR-01. |
| G4 (docs inconsistencies) | Confirmed | `00-sdlc-pipeline.md` line 53 says "eight transitions" (seven exist; line 34 lists the right set). `sdlc-artifact-validation/SKILL.md` last paragraph says no automatic hook is installed, but `settings.json` registers one. |
| G5 (no measurable traceability check) | Confirmed | Gate checks only a leading `# ` heading, a story ID substring and supplied markers. |
| G6 (one-artifact-per-agent not enforced) | Confirmed | All specialists hold `Write`/`Edit` without path limits. |
| G7 (weak heading check) | Confirmed | `run_post`: `startswith("# ")` and `story_id in content`. |
| G8 (`.token-optimization.md` missing) | Confirmed | Glob finds nothing. `CLAUDE.md` and `README.md` refer to it. |
| G9 (Jira read path ambiguous) | Confirmed | See DR-06. |
| G10 (post gate has no hook) | Confirmed | `README.md` "Not built yet". |
| "Fail-closed" gate | Partly confirmed | Holds for handled errors only (DR-02). |
| 7 gated transitions | Confirmed | Stage 08 gets `not-required`, code line 243-246. |

## Findings by severity

Type: Confirmed = verified in files. Suggestion = judgment or recommendation.

### High

**DR-01 (Confirmed) Approval gate integrity rests on a file any agent can write.** Disposition: open.
- Evidence: the PreToolUse hook trusts `docs/pipeline-state.json`. The orchestrator writes approvals into it. Every specialist holds `Write`/`Edit` with no path restriction, and stages 05-07 also hold `Bash`/`PowerShell`. `settings.json` has no deny rule for writing the state file. The architecture's G3 names only the orchestrator.
- Affects: FR-11 / AC11.
- Recommendation: User decides (OQ5) whether orchestrator-recorded approvals are acceptable. If not, options are a deny rule or hook for state-file writes by specialists, or an approval record the orchestrator cannot forge. Record the accepted residual risk in the plan either way.

**DR-02 (Confirmed in code; runtime behavior to verify) The only enforced gate can fail open.** Disposition: open.
- Evidence: `settings.json` runs `py -3 .../sdlc-stage-gate.py hook`. Claude Code treats exit 2 as blocking. Other non-zero exits (missing `py` launcher, unhandled exception) are, to my knowledge, non-blocking. `run_hook` and `run_pre` have no catch-all. Malformed but valid-JSON state, such as a non-object `artifactContract` or non-object `gate`, raises `AttributeError`, which exits 1. `post-step-gate.ps1` handles missing Python (exit 3). The hook command does not. The architecture calls the gate "fail-closed" without this limit.
- Affects: FR-11 / AC11, architecture "Error handling".
- Recommendation: Correct the architecture claim. Consider a catch-all in `run_hook` that returns 2, and a test for it. This is hardening, so it needs approval (Option B). Verify exit-code semantics against current Claude Code hook documentation before relying on this finding.

**DR-03 (Confirmed) "Synchronized and traceable" and AC2-AC9 have no pass criterion beyond file existence.** Disposition: open.
- Evidence: requirements R2 and R5, architecture G5. The skill's traceability check is semantic and "applicable identifiers" are undefined. The default marker is only `PR status` for stage 08. `hooks/02-approval-hook.md` forbids adding traceability requirements without approval.
- Affects: user story, AC2-AC9, stage 07 verification.
- Recommendation: User decides OQ3 and OQ7. Candidate measurable definitions (suggestion only): every artifact cites FR/AC IDs and the story ID in its heading. A cross-artifact table maps each AC to a stage artifact. Stage 07 then reports each AC as pass or fail against that definition. If not defined, stage 07 must state that these ACs were verified by existence only.

**DR-04 (Confirmed, user action) G1 residual: the previously exposed GitHub credential is not yet rotated.** Disposition: open.
- Evidence: config fix verified in `.mcp.json`. The `decisionRecords` entry says rotation remains a user action. The workspace is under OneDrive, so earlier file versions may persist in sync history.
- Affects: FR-12 / AC12, CLAUDE.md redaction rule, OQ10.
- Recommendation: User confirms revocation or rotation before any stage 08 external action. Planning can proceed without it.

### Medium

**DR-05 (Confirmed) AC12 cannot be verified here, and stage 08 cannot verify the prerequisites it must confirm.** Disposition: open.
- Evidence: `08-pr-creator.md` requires confirming repository, base, head, pushed head and passed prerequisites. Its tools are `Read, Grep, Glob, Write, Edit, create_pull_request` only: no Bash and no GitHub read tools. `git push` is denied. The workspace has no `.git` (R4). "Can be created" has no test short of creating a PR.
- Affects: FR-12 / AC12.
- Recommendation: User decides OQ4. Suggestion: define the AC12 check as configuration evidence (tool in the stage 08 allowlist, `ask` rule present, `externalActions.githubPr = not-attempted`) plus a documented manual prerequisite checklist. Do not create a PR to test it.

**DR-06 (Confirmed ambiguity) AC1 evidence is self-attested free text, and the retrieval path is unclear.** Disposition: open.
- Evidence: the orchestrator `tools` list has no `mcp__atlassian__getJiraIssue`, yet `sourceEvidence` says the orchestrator read Jira. Stage 01 holds the tool, but the handoff told it not to call Jira. `sourceEvidence` is not machine-checked. Whether the allowlist applies to a main-session agent is to verify.
- Affects: FR-1 / AC1, OQ8.
- Recommendation: State in the plan which component performs the retrieval. Treat `sourceEvidence` as an attestation, not proof. If OQ8 requires a field list, define it.

**DR-07 (Confirmed) Atlassian and GitHub deny lists name specific tools and miss others.** Disposition: open.
- Evidence: the Atlassian MCP server in this session exposes generic `executeWrite` and `executeDestructive` operations. `settings.json` denies only named tools such as `createJiraIssue` and `editJiraIssue`. GitHub write tools other than merge, push_files, create_or_update_file and delete_file are neither allowed nor denied. They would fall to the default prompt. The architecture says Jira is read-only because of the deny rules.
- Affects: CLAUDE.md external-write rule, FR-1.
- Recommendation: Suggestion: add `mcp__atlassian__executeWrite` and `mcp__atlassian__executeDestructive` to deny, and review the other GitHub write tools. This is a configuration change and needs approval.

**DR-08 (Confirmed) An approval survives revalidation, and no rework path exists after denial.** Disposition: open.
- Evidence: `record_result` keeps `approved` and sets the gate to `completed` on a later passing post run ("Revalidated; the recorded transition approval is unchanged"). If a stage artifact is rewritten after approval, the old approval still counts. `approval-denied` has no defined way back (OQ5).
- Affects: FR-11 / AC11.
- Recommendation: Decide under OQ5 whether a rewritten artifact must reset its approval to `pending`, and define the denial rework flow. Add tests.

**DR-09 (Confirmed) AC10 and heading conformance are only partly enforced.** Disposition: open.
- Evidence: `state_artifact` checks the filename and membership in `artifactContract.artifacts`, which the orchestrator writes. Nothing checks that the directory equals `docs/<storyId>/`. The story ID check is a substring test (`KAN-3` also matches `KAN-30`). The full heading form is not checked (G7).
- Affects: FR-10 / AC10, `docs/README.md` heading rule.
- Recommendation: AC10 can be verified at stage 07 by listing `docs/KAN-3/` and comparing against the contract. A gate check would be hardening and needs approval.

### Low

**DR-10 (Confirmed) Documentation drift.** Disposition: open.
- G4 items (seven vs "eight" transitions; skill text vs registered hook).
- The architecture says `settings.local.json` holds permission rules like `settings.json`. It actually holds `enabledMcpjsonServers` and one story-specific allow entry for a past post-gate command.
- The architecture is stale after the approved `.mcp.json` fix: G1, "Approvals required" and "Stage 01 is complete" are out of date. `decisionRecords` and `pipeline-state.json` are current.
- Affects: consistency between artifacts. Recommendation: refresh the architecture or note the drift in the plan. Fixing G4 wording needs approval.

**DR-11 (Confirmed) `.token-optimization.md` is missing (G8).** Disposition: open. `CLAUDE.md` requires following it. Recommendation: the user decides whether to create it or amend `CLAUDE.md`.

**DR-12 (Suggestion) Test gaps.** Disposition: open. The test names (22 tests) cover approval states, story mismatch, path containment and hook cases. None covers the hook crash path (DR-02), approval reset on revalidation (DR-08), the directory/story-ID check (DR-09) or the full heading format. The tests were not executed in this review or in stage 02. Recommendation: stage 07 runs the existing tests and records the result. Any added tests need an approved scope.

## Recommendations

Consolidated from the inline recommendations above. Nothing here changes a finding, severity or disposition (all remain `open`), and nothing here resolves an open question. Each line is a recommendation, not a decision.

### User decision required

- DR-01: decide under OQ5 whether orchestrator-recorded approvals are acceptable. If not, choose a deny rule or hook for state-file writes, or an approval record the orchestrator cannot forge (D4).
- DR-03: define "synchronized" and "traceable" and the per-artifact content bar (OQ3, OQ7). If undefined, stage 07 reports AC2-AC9 as verified by existence only (D2, D5).
- DR-04: confirm revocation or rotation of the exposed GitHub credential before any stage 08 external action (D8).
- DR-05: decide the meaning of AC12 (OQ4). Suggested: configuration evidence plus a manual prerequisite checklist, and do not create a PR to test it (D3).
- DR-06: if OQ8 requires a Jira field list, define it. Otherwise accept `sourceEvidence` as an attestation (D6).
- DR-08: decide under OQ5 whether a rewritten artifact resets its approval to `pending`, and define the denial rework flow (D4).
- DR-11: decide whether to create `.token-optimization.md` or amend `CLAUDE.md` (D7).

### Stage 04 planning condition

- DR-01 and DR-02 (condition 4): record both residual risks in the plan.
- DR-06: state in the plan which component performs the Jira retrieval.
- DR-09: verify AC10 at stage 07 by listing `docs/KAN-3/` and comparing against the contract.
- DR-10: note the architecture drift (G1, "Approvals required", "Stage 01 is complete", `settings.local.json` description) in the plan. Refreshing the architecture needs approval.
- DR-12: stage 07 runs the existing tests and records the actual result, including whether Python ran.

### Optional hardening (needs approval, Option B)

- DR-02: correct the "fail-closed" wording and consider a catch-all in `run_hook` that returns 2, with a test. Verify exit-code semantics first.
- DR-07: consider denying `mcp__atlassian__executeWrite` and `mcp__atlassian__executeDestructive`, and review the other GitHub write tools.
- DR-09 (gate check): optionally enforce the `docs/<storyId>/` directory, an exact story ID match and the full heading format in the gate.
- DR-10 (G4 wording): optionally fix the "eight transitions" text and the skill paragraph about the hook.
- DR-12 (new tests): optionally add tests for the hook crash path, approval reset on revalidation, the directory and story ID check, and the heading format.

## Testability by criterion

| AC | Testable? | How to test | Issue |
|---|---|---|---|
| AC1 | Partly | Current-run Atlassian read evidence recorded in `requirements.md` and state. | Self-attested (DR-06). Field list and unreadable-issue behavior depend on OQ8. |
| AC2-AC9 | Existence only | File exists, non-empty, heading format, story ID. | DR-03. No content bar (OQ7). |
| AC10 | Yes | List `docs/KAN-3/`, compare with the eight names. | Gate does not enforce the directory (DR-09). |
| AC11 | Yes, mechanically for pre gate | Existing gate and hook tests, plus state inspection. | Self-attested (DR-01), fail-open (DR-02), stale approval (DR-08), topology and approver undefined (OQ5). |
| AC12 | Capability only | Configuration inspection. | DR-05. Creating a PR needs separate approval and prerequisites that cannot be met here. |
| "Synchronized / traceable" | Not as written | Needs a definition first. | DR-03, OQ3. |

## Open questions and gaps review

- OQ3, OQ4, OQ5, OQ7 materially change design or verification. They need decisions before implementation (stage 05), not before planning.
- OQ1, OQ2, OQ6 are scope confirmations. The architecture's defaults (A3, A4, the AC6 artifact set) are reasonable but remain assumptions until the user confirms.
- OQ8, OQ9, OQ10 can be accepted as "not specified; CLAUDE.md rules apply" if the user prefers.
- Gaps G1-G10 are all verified as described, except that G1's config part is now fixed and G3 is wider (DR-01). No new open question is proposed, but DR-01, DR-02, DR-07 and DR-09 add hardening choices (see decisions D7).

## Security, accessibility, and reliability considerations

- Security: DR-01, DR-02, DR-04 and DR-07 are the main items. Issue text is treated as untrusted. Redaction held in the artifacts reviewed.
- Accessibility: the deliverables are Markdown documents with no UI, so there is no accessibility requirement. Keep tables and headings plain, with no emoji (the PR footer rule in `08-pr-creator.md` is the one exception and applies only to PR descriptions).
- Reliability: the state file is written atomically (temp file plus `os.replace`). The workspace is in a OneDrive-synced folder, where sync locks could make the replace fail, and an unhandled exception would leave the state unchanged and exit non-2 (Suggestion, not verified). The gate depends on the `py -3` launcher. Stage 07 should record whether Python and the tests ran.

## Traceability gaps

- All FR-1..FR-12 and AC1..AC12 appear in the architecture traceability table, and R1-R5 and OQ1-OQ10 are carried forward. No requirement is uncovered.
- The coverage for AC2-AC9, "synchronized/traceable" and AC12 is design-level only. Nothing yet says what evidence stage 07 will accept (DR-03, DR-05).
- The architecture does not record the user decision that closed G1's config part, and its stage-status statements are stale (DR-10).
- Requirements A1-A4 are unconfirmed assumptions. The plan must label them as such.

## Review decision

Ready with conditions. The architecture's baseline (adopt the existing pipeline, Option A) covers every FR and AC at design level, and the repository facts it cites check out. No finding is a blocker for the planning stage. The findings do change what can honestly be claimed at verification, and some changes (Option B hardening) need user approval.

Conditions for planning (stage 04):
1. The plan implements only Option A items and does not add requirements without approval.
2. The plan labels A1-A4 as assumptions and OQ1-OQ10 as unresolved unless the user answers them.
3. The plan states how stage 07 will treat AC2-AC9, "synchronized/traceable" and AC12 (existence or configuration evidence only, unless OQ3, OQ4 and OQ7 are answered).
4. The plan records the DR-01 and DR-02 residual risks.

## Carried-forward blockers and approval state

- Blockers for stage 04: none.
- Open findings: DR-01 to DR-12 (4 High, 5 Medium, 3 Low), all `open`. None dismissed. Dismissal needs explicit user approval.
- Unresolved open questions: OQ1-OQ10.
- Approval: transition 03->04 is `pending`. This review does not grant it.
- User decisions needed:
  - D1: OQ1/OQ2/OQ6 scope confirmation (title vs ACs, the AC set, the eight-artifact set).
  - D2: OQ3 definition of "synchronized" and "traceable".
  - D3: OQ4 meaning of AC12 (capability vs creation), target repository and base, and whether a git repository is required.
  - D4: OQ5 gate topology, approver, recording method, denial and rework behavior, and whether orchestrator-recorded approvals are acceptable (DR-01, DR-08).
  - D5: OQ7 content and format bar per artifact (DR-03).
  - D6: OQ8/OQ9/OQ10 accept the defaults or answer them.
  - D7: Option A only, or approve selected Option B hardening (DR-02, DR-07, DR-08, DR-09, G4 wording, G8).
  - D8: confirm rotation or revocation of the exposed GitHub token (DR-04).
  - D9: the 03->04 transition itself.
