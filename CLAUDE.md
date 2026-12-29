# Repository Claude Instructions

## Scope and source of truth

- Treat the user-provided problem statement or story as authoritative.
- Do not infer or invent missing product requirements.
- Resolve the active story and its approved artifact contract from the canonical project source. Never reuse a story ID or artifact path from a previous run.
- Keep all implementation, review, and documentation changes within the approved scope.

## Repository workflow

- Inspect the relevant project files and existing patterns before changing code.
- Use the repository's local conventions, tools, and test runners.
- Follow `.token-optimization.md`: use targeted searches and concise artifacts without hiding uncertainty or verification evidence.
- Use the role-specific SDLC instructions for their assigned stage:
  - Agent definitions, with their stage instructions included: `.claude/agents/*.md`
  - Skills: `.claude/skills/*/SKILL.md`
- The global instructions must not duplicate or override stage-specific scopes.

## Permissions and external actions

- Obtain user approval before making material requirement or scope decisions.
- Obtain approval before dismissing relevant findings or performing external writes.
- Do not write to Jira, create or update a pull request, push commits, or merge branches unless the user explicitly approves that action.
- Treat Markdown agent and hook instructions as guidance, not executable enforcement.

## Quality and verification

- Investigate before editing and prefer precise, maintainable changes.
- Run the smallest relevant validation for each change.
- Report actual checks, errors, skipped checks, and unresolved blockers only.
- Never claim that a test, review, build, or external action was performed if it was not.

## Security and documentation

- Do not expose secrets, credentials, personal data, or unnecessary copied source content.
- Redact sensitive values in logs, prompts, reports, and artifacts.
- Keep documentation structured and concise, preserving assumptions, decisions, risks, and evidence.
