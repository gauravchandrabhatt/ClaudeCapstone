---
name: sdlc-artifact-validation
description: Check that story pipeline artifacts are complete, traceable, concise, and supported by evidence.
---

# SDLC Artifact Validation Skill

Use the active story's approved artifact contract to determine its canonical story ID, folder, stage artifacts, filenames, and order. Do not hardcode a story ID, artifact path, filename, acceptance-criterion count, or stage list; do not invent aliases or folders. Treat workflow state files as state rather than stage artifacts when the contract distinguishes them.

## Required checks at every stage transition

1. **Path and identity:** The exact expected artifact for this stage exists at the contract's canonical path, has the expected format and a useful title, and identifies the active story. A missing, misnamed, empty, or wrong-story artifact fails.
2. **Applicable traceability:** Identify the requirements, acceptance criteria, or other identifiers actually defined by the approved story inputs. Each artifact must reference the applicable identifiers for its stage; do not impose a numbering scheme or count. Missing or malformed references, references to another story, or contradictions with approved requirements fail.
3. **Cross-artifact consistency:** Confirm that paths, decisions, scope, requirement coverage, blockers, and finding dispositions agree across the preceding and current artifacts. Carry forward decisions and unresolved findings; do not silently reconcile contradictions. Any unresolved inconsistency fails.
4. **Concrete evidence where applicable:** Check evidence appropriate to the artifact type and workflow. For example, implementation records changed paths and exact checks/outcomes (or explicitly states none); reviews identify the reviewed material, findings, and dispositions; verification records outcomes against applicable requirements and exact checks/results or skip reasons; summaries cite their supporting artifacts and distinguish drafts from completed external actions. Unsupported success claims fail.
5. **Blockers and decision state:** An unresolved blocker, failed validation/check, relevant unresolved finding, or required approval that is pending or denied fails the gate. A relevant finding may not be dismissed without user approval. External writes require explicit user approval and verified prerequisites.

Report each failure with the artifact and applicable requirement/criterion, plus an actionable reason. Follow the workflow's instructions for recording validation results, gate status/reason, blockers, and approval state; stop dependent work when the gate fails. An artifact check establishes readiness only. The next transition requires a separate explicit user decision recorded as `approved`; missing, `not-required`, pending, or denied decisions block it. Never mark a stage complete from file existence alone, and never rewrite source facts to make validation pass.

This skill covers semantic and cross-artifact review. Run `hooks/scripts/sdlc-stage-gate.py` for deterministic path, state, existence, story-identity, and supplied-marker checks before and after the stage. A script pass does not replace these semantic checks. The script is invoked by the orchestrator; this repository does not install an automatic lifecycle hook.
