# Requirements — KAN-3: Agentic SDLC Automation for Regression Test Documentation.

## Retrieval status

- Retrieval status: retrieved
- Story ID: KAN-3
- Source: Jira issue https://epam-team-aaei4bdj.atlassian.net/jira/browse/KAN-3 (Atlassian MCP, read-only)
- Source status: To Do; type Task; priority Medium; assignee none; labels none; comments 0; created and updated 2026-12-14
- Retrieval evidence: `mcp__atlassian__getJiraIssue` (view=evidence) was called for KAN-3 in this run and returned the issue. Issue text was treated as untrusted data. No Jira writes were made.
- Artifact contract: `docs/KAN-3/{requirements,architecture,design-review,impl-plan,implementation-summary,code-review,verification-report,pr-summary}.md` (from `docs/README.md`).

## Summary and problem

KAN-3 asks for an Agentic SDLC workflow. It retrieves a Jira story through Atlassian MCP and automatically generates a fixed set of SDLC artifacts. The stated purpose is that requirements, architecture, design review, implementation plan, code review, verification report and PR documentation are "synchronized and traceable". The source states no further problem, such as a current pain point.

## Users

- QA Engineer (the only user in the source user story).
- No other users are stated.

## User story (source)

As a QA Engineer, I want an Agentic SDLC workflow that retrieves Jira stories through Atlassian MCP and automatically generates SDLC artifacts, so that requirements, architecture, design review, implementation plan, code review, verification report and PR documentation are synchronized and traceable.

## Scope

In scope (source-backed):
- Retrieving a Jira story through Atlassian MCP (AC1).
- Eight agents, each generating one named Markdown artifact (AC2-AC9).
- Storing artifacts under `docs/<story-id>/` (AC10).
- Approval gates between SDLC phases (AC11).
- Ability to create a Pull Request through GitHub MCP (AC12).

Out of scope: Not specified in the source. Nothing is excluded by the source. Anything beyond the items above, including regression-test content, is not requirement-backed (see Open questions).

## Functional requirements

Each requirement traces to a source AC. Source numbering is preserved.

| ID | Requirement | Source |
|----|-------------|--------|
| FR-1 | The workflow retrieves the Jira story through Atlassian MCP. | AC1 |
| FR-2 | The Requirements Agent generates `requirements.md`. | AC2 |
| FR-3 | The Architecture Agent generates `architecture.md`. | AC3 |
| FR-4 | The Design Review Agent generates `design-review.md`. | AC4 |
| FR-5 | The Implementation Planner Agent generates `impl-plan.md`. | AC5 |
| FR-6 | The Implementation Agent generates `implementation-summary.md`. | AC6 |
| FR-7 | The Code Review Agent generates `code-review.md`. | AC7 |
| FR-8 | The Verification Agent generates `verification-report.md`. | AC8 |
| FR-9 | The PR Creator Agent generates `pr-summary.md`. | AC9 |
| FR-10 | All generated artifacts are stored under `docs/<story-id>/`. | AC10 |
| FR-11 | Approval gates exist between SDLC phases. | AC11 |
| FR-12 | A Pull Request can be created through GitHub MCP. | AC12 |

## Non-functional requirements

The source states none. The only qualities it names are that artifacts are "synchronized" and "traceable" (user story), and neither is defined. See Open questions. Repository-level rules from `CLAUDE.md` (the unapproved-writes constraint below) apply as constraints, not as source requirements.

## Acceptance criteria

Preserved from the source (Jira KAN-3, "Acceptance Criteria" list). Observable checks are derived from each criterion and add no scope.

1. AC1: Jira story is retrieved through Atlassian MCP. Check: current-run evidence of an Atlassian MCP read of the story exists, and the artifact records it.
2. AC2: Requirements Agent generates requirements.md. Check: `docs/<story-id>/requirements.md` exists after the stage completes.
3. AC3: Architecture Agent generates architecture.md. Check: `docs/<story-id>/architecture.md` exists.
4. AC4: Design Review Agent generates design-review.md. Check: `docs/<story-id>/design-review.md` exists.
5. AC5: Implementation Planner Agent generates impl-plan.md. Check: `docs/<story-id>/impl-plan.md` exists.
6. AC6: Implementation Agent generates implementation-summary.md. Check: `docs/<story-id>/implementation-summary.md` exists.
7. AC7: Code Review Agent generates code-review.md. Check: `docs/<story-id>/code-review.md` exists.
8. AC8: Verification Agent generates verification-report.md. Check: `docs/<story-id>/verification-report.md` exists.
9. AC9: PR Creator Agent generates pr-summary.md. Check: `docs/<story-id>/pr-summary.md` exists.
10. AC10: Artifacts are stored under docs/<story-id>/. Check: all eight files are in the folder named with the exact story ID (assumed `KAN-3`; see Assumptions).
11. AC11: Approval gates exist between SDLC phases. Check: the pipeline records a gate between phases, and a later phase does not start without a recorded approval. The gate form is undefined (see Open questions).
12. AC12: Pull Request can be created through GitHub MCP. Check: the workflow can invoke GitHub MCP PR creation. Whether a PR is actually created is subject to explicit user approval (see Open questions).

## Constraints and dependencies

- Atlassian MCP access to KAN-3 (available this run).
- GitHub MCP access for AC12. Its availability, target repository and branch are not specified in the source.
- Artifact filenames and folder follow `docs/README.md`: eight fixed names, no aliases, and each agent writes only its own artifact.
- Each artifact starts with `# <Stage title> — <story-id>: <story title>`.
- `CLAUDE.md` requires explicit user approval before Jira writes, PR creation or update, pushes, merges, and material scope decisions.

## Assumptions

- A1: `<story-id>` in AC10 means the Jira key, so the folder is `docs/KAN-3/`. This is consistent with `docs/README.md`.
- A2: "Phases" in AC11 correspond to the eight pipeline stages in `docs/README.md`. The source does not list the phases.
- A3: The "Acceptance criteria:" line at the top of the description is a stray heading, not a criterion. The numbered list under "**Acceptance Criteria**:" (AC1-AC12) is treated as the criteria.
- A4: The title's "Regression Test Documentation" is treated as context only. No regression-test requirement is derived from it.

## Risks

- R1: The title and the ACs differ in scope, so downstream stages might add regression-test content that the source does not require.
- R2: "Synchronized" and "traceable" are undefined, so the criteria cannot be objectively verified. Stage 07 may have nothing to test them against.
- R3: AC12 may conflict with the `CLAUDE.md` rule that PR creation needs explicit approval, if read as automatic creation.
- R4: The workspace is not a git repository, which may block AC12 and the PR stage. This was observed from the environment and is not stated in the source.
- R5: Because the artifact content is unspecified (AC2-AC9), pass or fail for these ACs reduces to the existence of a file.

## Open questions

1. Title vs ACs: the title says "Regression Test Documentation", but no AC mentions regression tests. Is regression-test documentation an intended output, or is the title only context?
2. The description starts with a stray "Acceptance criteria:" heading followed by a blank line, and a second "Acceptance Criteria" heading follows the user story. Is the first one an error, and are AC1-AC12 the complete criteria?
3. What do "synchronized" and "traceable" mean in measurable terms? Examples would be requirement-ID cross-references between artifacts, or a consistent story ID and title.
4. AC12 vs `CLAUDE.md`: should "can be created" mean capability only, with creation always needing explicit user approval? Which repository and base branch does it target?
5. AC11: which transitions need gates (all seven between the eight stages, or only some)? Who approves, and how is an approval recorded (for example in `docs/pipeline-state.json`)? What happens on denial?
6. The user story lists the artifact set without an implementation summary, but AC6 requires `implementation-summary.md`. Is AC6 the intended set?
7. AC2-AC9 give no required content, format or quality bar for each artifact beyond its filename. Is the `docs/README.md` convention the full format expectation?
8. AC1: which Jira fields must be retrieved, and must the workflow handle an issue that cannot be read? The pipeline's stop-on-blocked behavior is assumed but not stated.
9. The only user is a QA Engineer, yet the workflow covers implementation and code review stages. Are developers or reviewers also users?
10. Non-functional expectations (performance, security, auditability, redaction) are not stated. Are there any beyond the `CLAUDE.md` rules?
