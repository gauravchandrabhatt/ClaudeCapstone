# Requirements — KAN-3: Agentic SDLC Automation for Regression Test Documentation.

## Story identification and source status

| Field | Value |
|---|---|
| Story ID | KAN-3 (Jira internal id 10002) |
| Title | Agentic SDLC Automation for Regression Test Documentation. |
| Source | https://epam-team-aaei4bdj.atlassian.net/jira/browse/KAN-3 |
| Issue type | Task |
| Status | To Do |
| Priority | Medium |
| Reporter | gaurav chandra bhatt |
| Assignee | Not specified (null in source) |
| Labels | None |
| Comments | 0 |
| Created / updated | 2026-12-14 / 2026-12-18 |
| Source status | Retrieved this run (see "Retrieval status") |

## Summary and problem

Source-stated: the story asks for an Agentic SDLC workflow that retrieves Jira stories through Atlassian MCP and automatically generates SDLC artifacts, so that requirements, architecture, design review, implementation plan, code review, verification report and PR documentation are "synchronized and traceable". The acceptance criteria direct that the actions be performed on the application at https://github.com/gauravchandrabhatt/ApplicationTest and that eight named agents each generate one named markdown file.

The source does not state a problem or pain point beyond the "so that" clause above. No further problem statement is added here.

## Users

- Source-stated: QA Engineer (the "As a" role in the user story).
- No other users are specified.

## User story (verbatim from source)

> As a QA Engineer,
> I want an Agentic SDLC workflow that retrieves Jira stories through Atlassian MCP and automatically generates SDLC artifacts,
> So that requirements, architecture, design review, implementation plan, code review, verification report and PR documentation are synchronized and traceable.

## Target application (context, read-only observation)

Not source-stated beyond the repository URL. Observed this run by reading the local clone at `C:\Users\gauravchandra_bhatt\OneDrive - EPAM\Application Code` (origin https://github.com/gauravchandrabhatt/ApplicationTest.git, branch main). Tracked files seen: `checker.py`, `test_checker.py`, `.gitignore`.

- `checker.py` is described by its own docstring as a "Command-line password strength checker". It exposes `check_password(password) -> Result(label, suggestions)` and `main(read_password)`, which prints `Strength: <label>` plus suggestions and returns exit code 1 for "weak" and 0 otherwise.
- `test_checker.py` is a `unittest` suite for `check_password` and `main`.

This observation is context only. It is not a requirement on the application, and no requirement for changing it is inferred.

## Scope

### In scope (source-backed)

- An Agentic SDLC workflow that retrieves the Jira story through Atlassian MCP (user story, "I want" clause).
- Automatic generation of SDLC artifacts (user story, "I want" clause).
- Performing the actions on the application https://github.com/gauravchandrabhatt/ApplicationTest (Acceptance Criteria, unnumbered line 1).
- Running the agents "on the application shared above" (Acceptance Criteria, unnumbered line 2).
- The eight generation criteria numbered 2 to 9 below.

### Out of scope

- Not specified in the source. Nothing is declared out of scope by the source.
- By repository rules (not by the story), this stage writes no Jira content, makes no code changes, and does not modify the application repository.

## Functional requirements

Each requirement traces to the source wording. "AC n" means the source's own number n.

| ID | Requirement | Source trace |
|---|---|---|
| FR-1 | The workflow retrieves the Jira story through Atlassian MCP. | User story, "I want" clause |
| FR-2 | The workflow automatically generates SDLC artifacts. | User story, "I want" clause |
| FR-3 | The actions are performed on the application at https://github.com/gauravchandrabhatt/ApplicationTest. Meaning of "actions" is unresolved (OQ-3). | Acceptance Criteria, unnumbered line 1 |
| FR-4 | The agents are run on that application. | Acceptance Criteria, unnumbered line 2 |
| FR-5 | The Requirements Agent generates `requirements.md`. | AC 2 |
| FR-6 | The Architecture Agent generates `architecture.md`. | AC 3 |
| FR-7 | The Design Review Agent generates `design-review.md`. | AC 4 |
| FR-8 | The Implementation Planner Agent generates `impl-plan.md`. | AC 5 |
| FR-9 | The Implementation Agent generates `implementation-summary.md`. | AC 6 |
| FR-10 | The Code Review Agent generates `code-review.md`. | AC 7 |
| FR-11 | The Verification Agent generates `verification-report.md`. | AC 8 |
| FR-12 | The PR Creator Agent generates `pr-summary.md`. | AC 9 |

## Non-functional requirements

Source-stated:

- NFR-1: The generated artifacts (requirements, architecture, design review, implementation plan, code review, verification report, PR documentation) are "synchronized and traceable" (user story, "So that" clause). The source does not define these terms. Proposed observable interpretation for validation, labelled as interpretation: each artifact names the same story ID (KAN-3) and cites the source criterion identifiers it addresses. This interpretation needs confirmation (OQ-8).

No performance, security, availability or other non-functional requirements are specified in the source.

## Acceptance criteria

Source-defined format: a header "Acceptance Criteria:" followed by two unnumbered instruction lines, then a numbered list 2 to 9. Numbering is preserved exactly as in the source; there is no item 1 (OQ-1). Wording below is verbatim or near-verbatim from the source.

Unnumbered instructions (identified here as AC-U1 and AC-U2 for traceability only; the source gives them no number):

- AC-U1: "perform the actions on the application : https://github.com/gauravchandrabhatt/ApplicationTest"
- AC-U2: "Run the below agents on the application shared above"

Numbered criteria (source numbers kept):

| Source ID | Source wording | Observable check |
|---|---|---|
| 2 | Requirements Agent generates requirements.md. | `docs/KAN-3/requirements.md` exists, is non-empty, and begins with the heading `# Requirements — KAN-3: Agentic SDLC Automation for Regression Test Documentation.` |
| 3 | Architecture Agent generates architecture.md. | `docs/KAN-3/architecture.md` exists and is non-empty. |
| 4 | Design Review Agent generates design-review.md. | `docs/KAN-3/design-review.md` exists and is non-empty. |
| 5 | Implementation Planner Agent generates impl-plan.md. | `docs/KAN-3/impl-plan.md` exists and is non-empty. |
| 6 | Implementation Agent generates implementation-summary.md. | `docs/KAN-3/implementation-summary.md` exists and is non-empty. |
| 7 | Code Review Agent generates code-review.md. | `docs/KAN-3/code-review.md` exists and is non-empty. |
| 8 | Verification Agent generates verification-report.md. | `docs/KAN-3/verification-report.md` exists and is non-empty. |
| 9 | PR Creator Agent generates pr-summary.md. | `docs/KAN-3/pr-summary.md` exists and is non-empty. |

Notes on the observable checks:

- The directory `docs/KAN-3/` and the file names come from the orchestrator's artifact contract and the repository `docs/README.md`, not from the Jira text. The Jira text names only the file names.
- "Exists and is non-empty" is the minimum check derivable from "generates <file>". Any content-level check (for example, that each artifact is grounded in the application) is not specified by the source and is left to the open questions.
- AC-U1 and AC-U2 cannot be turned into a precise observable check until OQ-3 is resolved. At minimum, each artifact would have to identify the application it was produced for (https://github.com/gauravchandrabhatt/ApplicationTest); this is an interpretation.

## Constraints and dependencies

- Atlassian MCP availability: the story is retrieved through it (source-stated; Jira read worked this run).
- Access to the application https://github.com/gauravchandrabhatt/ApplicationTest (source-stated). This run uses a local clone, not the GitHub MCP (see OQ-5).
- Artifact contract (orchestrator-provided): directory `docs/KAN-3/` with the eight canonical files; each artifact is written by its own stage agent only.
- Repository rules: no Jira writes, PRs, pushes or merges without explicit user approval; the application repository is not modified by this stage.

## Assumptions

- A-1: The Jira "Description" field is the complete source. The issue has 0 comments and no labels, and no linked criteria were read.
- A-2: The eight named files in AC 2 to 9 are the files of the orchestrator's artifact contract (the names match exactly).
- A-3: The two unnumbered lines under "Acceptance Criteria" are part of the acceptance criteria. They are not numbered in the source.
- A-4: The leading text "Acceptance criteria:" at the top of the description, before the user story, is a stray label, not a criterion. No content follows it before the user story.

## Risks

- R-1: The unnumbered AC-U1 and AC-U2 are ambiguous (OQ-3), so "done" for them cannot be determined.
- R-2: The missing criterion 1 may mean a lost or omitted criterion (OQ-1), which could change the scope.
- R-3: The title refers to "Regression Test Documentation" but no criterion mentions regression testing (OQ-2). Artifacts may be judged against an expectation the criteria do not state.
- R-4: "Synchronized and traceable" is undefined, so it cannot be verified objectively (OQ-8).
- R-5: The application was reached through a local clone because the GitHub MCP failed to connect this session. The clone might differ from the GitHub origin (OQ-5).
- R-6: The Jira issue status is "To Do" and was updated 2026-12-18. The source may change during the pipeline, so later stages could work from stale requirements.

## Open questions

These are recorded, not resolved. Per the task constraints they need an answer from the story owner before dependent decisions are made.

- OQ-1: The numbered acceptance criteria start at 2 and there is no item 1. Was a criterion removed or lost, or is the first item the two unnumbered lines (AC-U1 and AC-U2)? Should the missing "1" be treated as absent?
- OQ-2: The title says "Regression Test Documentation", but the description and criteria never mention regression testing or test documentation. They describe SDLC artifact generation. What does "Regression Test Documentation" require, if anything beyond the eight artifacts? (The target application does contain a `unittest` suite, but the source does not link it to the title, so no requirement is derived from it.)
- OQ-3: What does "perform the actions on the application" mean? Options include read-only analysis of ApplicationTest to produce the documents, or code changes to ApplicationTest, for example by the Implementation Agent (AC 6). Which actions apply, and may the application repository be modified? Until this is answered, no code change to the application is assumed.
- OQ-4: The user story lists "requirements, architecture, design review, implementation plan, code review, verification report and PR documentation" (7 items). AC 2 to 9 name 8 agents and files, including an Implementation Agent producing `implementation-summary.md`, which the user story does not list. Does the user story map one-to-one to the eight artifacts? Which artifact corresponds to "PR documentation": `pr-summary.md` only, or an actual pull request?
- OQ-5: The application is accessed through the local clone at `C:\Users\gauravchandra_bhatt\OneDrive - EPAM\Application Code`, not through the GitHub MCP, which failed to connect this session. Is the local clone acceptable as the source, and is it in sync with https://github.com/gauravchandrabhatt/ApplicationTest (branch main)? The source does not say whether GitHub access is required.
- OQ-6: AC 2 to 9 say each agent "generates" a file but do not give quality or content criteria, a location, or a rule for when a stage counts as successful. Are the existence checks above sufficient, or are content criteria needed?
- OQ-7: Should the workflow write results back to Jira (comments, status changes)? The source mentions only retrieving stories. No Jira write is assumed, and repository rules require explicit user approval for any.
- OQ-8: How should "synchronized and traceable" be measured? The proposed interpretation (shared story ID plus cited criterion identifiers) in NFR-1 needs confirmation.

## Retrieval status

- Retrieval status: retrieved
- Story ID: KAN-3
- Title: Agentic SDLC Automation for Regression Test Documentation.
- Source: https://epam-team-aaei4bdj.atlassian.net/jira/browse/KAN-3
- Source type: Jira
- Retrieval evidence: `mcp__atlassian__getJiraIssue` called this run with cloudId `epam-team-aaei4bdj.atlassian.net`, issueIdOrKey `KAN-3`, view `evidence`. It returned issue id 10002, key KAN-3, status "To Do", type Task, priority Medium, 0 comments. Read-only; nothing was written to Jira.
- Application evidence: local clone files `checker.py`, `test_checker.py` and `.gitignore` were listed, and `checker.py` and `test_checker.py` were read (read-only). The GitHub MCP was not used (it failed to connect this session per the orchestrator). The clone's sync with GitHub was not verified.
- Redaction: the reporter's Atlassian account ID was left out of this artifact. No secrets were encountered.
- Source numbering note: the description's numbered list begins at 2 (no item 1); preserved as-is.
