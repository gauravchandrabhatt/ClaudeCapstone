# Agentic SDLC Pipeline for Claude Code

An eight-stage software delivery pipeline, from a user story to a pull request summary, driven entirely by Claude Code agents, skills, and permission rules. It is the Claude Code port of a GitHub Copilot implementation.

An orchestrator runs the stages in order. Each stage is a specialist subagent that writes one artifact. The user approves every transition between stages.

## What is in this repo

```
.
├── CLAUDE.md                          Repo-wide instructions (loaded every session)
├── .mcp.json                          MCP servers: GitHub and Atlassian
├── .claude/
│   ├── settings.json                  Permission rules for external writes
│   ├── agents/
│   │   ├── 00-sdlc-pipeline.md        Orchestrator
│   │   ├── 01-requirements.md         Requirements Analyst
│   │   ├── 02-architecture.md         Solution Architect
│   │   ├── 03-design-review.md        Design Reviewer
│   │   ├── 04-implementation-planner.md
│   │   ├── 05-implementation.md       Implementation Agent
│   │   ├── 06-code-review.md          Code Reviewer
│   │   ├── 07-verification.md         Verification Agent
│   │   └── 08-pr-creator.md           PR Summary Creator
│   └── skills/
│       ├── jira-story-retrieval/SKILL.md
│       └── sdlc-artifact-validation/SKILL.md
├── hooks/
│   ├── 01-pre-step-hook.md            Pre-step gate procedure
│   ├── 02-approval-hook.md            Approval gate procedure
│   ├── 03-post-step-hook.md           Post-step gate procedure
│   ├── scripts/
│   │   ├── sdlc-stage-gate.py         Deterministic gate (pre and post)
│   │   └── post-step-gate.ps1         PowerShell runner for the post-step gate
│   └── tests/test_sdlc_stage_gate.py
└── docs/<story-id>/                   Created per run: stage artifacts
```

## Prerequisites

- Claude Code installed
- Git
- Python 3, for the stage-gate script
- A GitHub personal access token with permission to read the repo and open pull requests
- Access to the Jira site you want to read stories from

## Setup

1. Clone this repo and open a terminal in its root folder.

   ```
   git clone <repo-url>
   cd <repo-folder>
   ```

2. Set your GitHub token in the terminal you will start Claude Code from. `.mcp.json` reads it from this variable.

   ```powershell
   $env:GITHUB_PERSONAL_ACCESS_TOKEN = "<your-token>"
   ```

3. Start Claude Code as the orchestrator. It has to be the main session agent, because a subagent cannot start other subagents.

   ```
   claude --agent sdlc-pipeline-orchestrator
   ```

4. Approve the project MCP servers when Claude Code asks.
5. Run `/mcp` and sign in to the `atlassian` server.

## Running a story

Give the orchestrator the story source: a Jira key or URL, a document path, or pasted story text. It resolves the artifact contract, or defaults to `docs/<story-id>/`, and starts stage 1.

| Stage | Subagent | Artifact |
|---|---|---|
| 1 | `requirements-analyst` | `requirements.md` |
| 2 | `solution-architect` | `architecture.md` |
| 3 | `design-reviewer` | `design-review.md` |
| 4 | `implementation-planner` | `impl-plan.md` |
| 5 | `implementation-agent` | `implementation-summary.md` |
| 6 | `code-reviewer` | `code-review.md` |
| 7 | `verification-agent` | `verification-report.md` |
| 8 | `pr-summary-creator` | `pr-summary.md` |

After each stage the orchestrator runs the stage gate and the `sdlc-artifact-validation` skill. A passing check only makes the stage ready. The next stage starts only after you explicitly approve the transition.

## Guardrails

- The Jira tool is read-only. Jira and Confluence write tools are blocked in `.claude/settings.json`.
- `git push`, `git merge`, `gh pr merge`, and the GitHub merge and file-write tools are blocked.
- Opening a pull request, `git commit`, and `gh pr create` ask for confirmation every time.
- A `PreToolUse` hook runs the pre-step gate before any stage specialist is started and blocks the call if the previous stage is incomplete, unvalidated, blocked, or not approved.
- The pipeline drafts the PR summary by default. A remote PR needs separate explicit approval.

## Not built yet

- `.token-optimization.md`, which `CLAUDE.md` refers to.
- Enforcement of the post-step gate and the approvals. Only the pre-step gate is a registered Claude Code hook. The post-step gate is a script the orchestrator is told to run, and approvals are checked through the state file.
