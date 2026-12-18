# Approval Gate

Procedural guidance only; this Markdown file is not an executable Claude Code hook.

Require explicit user approval before making a material requirement/scope decision, dismissing a relevant finding that affects design or acceptance coverage, or performing any external write (including Jira writes or GitHub PR creation). This run authorizes routine local stages only: it does not authorize Jira writes, PR creation, push, or merge. A PR also requires verified GitHub runtime access/permission and confirmed repository/base/head/pushed-branch prerequisites.

Use only approvals recorded for the active run and the active story's approved artifact contract. Do not infer approval from another story, a prior run, or file presence. Do not add traceability or synchronization requirements that are not in the active contract without explicit approval.

Require an explicit user decision for every stage transition after the initial stage. Record in `docs/pipeline-state.json` the transition, decision state (`pending`, `approved`, or `denied`), exact decision, rationale/impact, and evidence/source. Missing approval and `not-required` are not approvals and block transition. While pending, stop and set the gate to `awaiting-approval`; if denied, stop and set `approval-denied`.

Never treat validation success, a clean artifact checkpoint, silence, MCP registration, or `not-required` as approval. Validation only establishes readiness. The orchestrator must stop pending/denied and must not auto-advance.
