#!/usr/bin/env python3
"""Deterministic, fail-closed stage gate for the SDLC pipeline.

Usage:
  sdlc-stage-gate.py pre  --story-id ID --artifact PATH [--state PATH] [--input PATH ...]
  sdlc-stage-gate.py post --story-id ID --artifact PATH [--state PATH] [--required-marker TEXT ...]
                          [--semantic-validation passed|failed|not-run] [--semantic-reason TEXT]
  sdlc-stage-gate.py hook   (Claude Code PreToolUse hook for the Agent tool; reads the call from stdin,
                             runs the pre gate for stage specialists, exit 2 blocks the call)

The stage is derived from the artifact filename. Prints one JSON object.
Exit 0 = gate passed, 2 = gate failed or bad usage.
"post" also records the validation result in the state file. It never approves
a transition and never advances the pipeline. Semantic validation is separate.
"""
import argparse
import json
import os
import re
import sys
import tempfile
from pathlib import Path

STAGE_FILES = {
    "01": "requirements.md",
    "02": "architecture.md",
    "03": "design-review.md",
    "04": "impl-plan.md",
    "05": "implementation-summary.md",
    "06": "code-review.md",
    "07": "verification-report.md",
    "08": "pr-summary.md",
}
ORDER = list(STAGE_FILES)
SPECIALIST_STAGES = {
    "requirements-analyst": "01",
    "solution-architect": "02",
    "design-reviewer": "03",
    "implementation-planner": "04",
    "implementation-agent": "05",
    "code-reviewer": "06",
    "verification-agent": "07",
    "pr-summary-creator": "08",
}
STATE_DEFAULT = "docs/pipeline-state.json"
DEFAULT_MARKERS = {"08": ["PR status"]}
STORY_ID_PATTERN = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]*$")


def contained(root, rel):
    path = (root / rel).resolve()
    try:
        path.relative_to(root.resolve())
    except ValueError:
        return None
    return path


def text_of(value):
    return value.strip() if isinstance(value, str) else ""


def derive_stage(artifact_arg, errors):
    name = Path(artifact_arg).name
    for stage, filename in STAGE_FILES.items():
        if filename == name:
            return stage
    errors.append(f"artifact is not a canonical stage artifact: {name}")
    return None


def load_state(root, state_arg, errors):
    path = contained(root, state_arg)
    if path is None:
        errors.append(f"state file is outside the repository: {state_arg}")
        return None, None
    if not path.is_file():
        errors.append(f"state file not found: {state_arg}")
        return None, None
    try:
        state = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        errors.append(f"state file is not valid JSON: {exc}")
        return None, None
    if not isinstance(state, dict):
        errors.append("state file must contain a JSON object")
        return None, None
    return state, path


def stage_records(state, errors):
    records = {}
    for entry in state.get("stages") or []:
        if isinstance(entry, dict) and entry.get("stage") in STAGE_FILES:
            records[entry["stage"]] = entry
    missing = [s for s in ORDER if s not in records]
    if missing:
        errors.append(f"state is missing stage records: {', '.join(missing)}")
        return None
    return records


def state_artifact(root, state, records, stage, errors):
    declared = records[stage].get("artifact")
    if not text_of(declared):
        errors.append(f"stage {stage}: no artifact path recorded in state")
        return None
    path = contained(root, declared)
    if path is None:
        errors.append(f"stage {stage}: artifact path is outside the repository: {declared}")
        return None
    if path.name != STAGE_FILES[stage]:
        errors.append(f"stage {stage}: artifact must be named {STAGE_FILES[stage]}, got {path.name}")
        return None
    contract = (state.get("artifactContract") or {}).get("artifacts") or []
    if declared not in contract:
        errors.append(f"stage {stage}: artifact is not listed in the artifact contract: {declared}")
        return None
    return path


def read_artifact(path, label, errors):
    if not path.is_file():
        errors.append(f"{label}: file does not exist: {path.name}")
        return None
    try:
        content = path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as exc:
        errors.append(f"{label}: file cannot be read: {exc}")
        return None
    if not content.strip():
        errors.append(f"{label}: file is empty: {path.name}")
        return None
    return content


def check_preceding(root, state, records, stage, errors):
    for prior in ORDER[: ORDER.index(stage)]:
        record = records[prior]
        nxt = ORDER[ORDER.index(prior) + 1]
        if record.get("status") != "completed":
            errors.append(f"stage {prior}: status is '{record.get('status')}', expected 'completed'")
        validation = record.get("validation") or {}
        if validation.get("status") != "passed":
            errors.append(f"stage {prior}: validation is '{validation.get('status')}', expected 'passed'")
        gate = record.get("gate") or {}
        if gate.get("blockers"):
            errors.append(f"stage {prior}: unresolved blockers: {gate.get('blockers')}")
        approval = gate.get("approval") or {}
        if approval.get("status") != "approved":
            errors.append(
                f"transition {prior}->{nxt}: approval is '{approval.get('status')}', expected 'approved'"
                f" (gate is '{gate.get('status')}')"
            )
        elif not text_of(approval.get("decision")) or not text_of(approval.get("rationale")):
            errors.append(f"transition {prior}->{nxt}: approval needs a decision and a rationale or evidence")
        elif gate.get("status") != "completed":
            errors.append(f"stage {prior}: gate is '{gate.get('status')}', expected 'completed'")
        path = state_artifact(root, state, records, prior, errors)
        if path is not None:
            read_artifact(path, f"stage {prior} artifact", errors)


def check_later_stages_not_started(records, stage, errors):
    for later in ORDER[ORDER.index(stage) + 1 :]:
        if records[later].get("status") != "not-started":
            errors.append(f"stage {later}: status is '{records[later].get('status')}', expected 'not-started'")


def prepare(root, args, errors):
    """Common setup. Returns (state, state_path, records, stage, artifact_path) or None."""
    stage = derive_stage(args.artifact, errors)
    state, state_path = load_state(root, args.state, errors)
    if state is None or stage is None:
        return None
    recorded_id = text_of(state.get("storyId"))
    if not recorded_id:
        errors.append("state has no storyId")
        return None
    if not STORY_ID_PATTERN.match(recorded_id):
        errors.append(f"storyId has unsupported characters: {recorded_id}")
        return None
    if args.story_id != recorded_id:
        errors.append(f"story mismatch: expected {args.story_id}, state has {recorded_id}")
        return None
    records = stage_records(state, errors)
    if records is None:
        return None
    declared = state_artifact(root, state, records, stage, errors)
    supplied = contained(root, args.artifact)
    if supplied is None:
        errors.append(f"artifact is outside the repository: {args.artifact}")
    elif declared is not None and supplied != declared:
        errors.append(f"--artifact does not match the artifact recorded for stage {stage}")
    return state, state_path, records, stage, declared


def run_pre(root, args):
    errors = []
    ctx = prepare(root, args, errors)
    if ctx is None:
        return None, errors
    state, _, records, stage, _ = ctx
    check_preceding(root, state, records, stage, errors)
    check_later_stages_not_started(records, stage, errors)
    status = records[stage].get("status")
    if status not in ("not-started", "in-progress"):
        errors.append(f"stage {stage}: status is '{status}', cannot start")
    for item in args.input:
        path = contained(root, item)
        if path is None:
            errors.append(f"input is outside the repository: {item}")
        else:
            read_artifact(path, f"input {item}", errors)
    return stage, errors


def write_state(state_path, state):
    fd, tmp = tempfile.mkstemp(dir=state_path.parent, prefix=".state-", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            json.dump(state, handle, indent=2)
            handle.write("\n")
        os.replace(tmp, state_path)
    except BaseException:
        if os.path.exists(tmp):
            os.unlink(tmp)
        raise


def record_result(state_path, state, records, stage, validation_status, reason, evidence, errors):
    record = records[stage]
    record["validation"] = {"status": validation_status, "reason": reason, "evidence": evidence}
    gate = record.get("gate") if isinstance(record.get("gate"), dict) else {}
    approval = gate.get("approval") if isinstance(gate.get("approval"), dict) else {}
    record["gate"] = gate
    gate["approval"] = approval

    if validation_status == "passed":
        record["status"] = "completed"
        gate["blockers"] = []
        current = approval.get("status")
        if stage == ORDER[-1]:
            gate["status"] = "completed"
            gate["reason"] = "Final stage passed validation; there is no later transition to approve."
            approval.update(required=False, status="not-required", decision=None, rationale=None)
        elif current == "approved":
            gate["status"] = "completed"
            gate["reason"] = "Revalidated; the recorded transition approval is unchanged."
        elif current == "denied":
            gate["status"] = "approval-denied"
            gate["reason"] = "Validation passed, but the transition approval is denied."
        else:
            gate["status"] = "awaiting-approval"
            gate["reason"] = "Validation passed. Readiness only: the next transition needs explicit user approval."
            approval.update(required=True, status="pending", decision=None, rationale=None)
    else:
        record["status"] = "blocked" if validation_status == "failed" else "in-progress"
        gate["status"] = "blocked"
        gate["reason"] = reason
        gate["blockers"] = list(errors)
    write_state(state_path, state)


def run_post(root, args):
    errors = []
    evidence = []
    ctx = prepare(root, args, errors)
    if ctx is None:
        return None, errors
    state, state_path, records, stage, declared = ctx

    check_preceding(root, state, records, stage, errors)

    content = read_artifact(declared, "artifact", errors) if declared is not None else None
    if content is not None:
        evidence.append(f"output exists and is non-empty: {args.artifact}")
        first_line = next((line for line in content.splitlines() if line.strip()), "")
        if first_line.startswith("# "):
            evidence.append("title heading found")
        else:
            errors.append("artifact must start with a '# ' title heading")
        if args.story_id in content:
            evidence.append(f"story identity found: {args.story_id}")
        else:
            errors.append(f"artifact does not identify story {args.story_id}")
        for marker in DEFAULT_MARKERS.get(stage, []) + list(args.required_marker):
            if marker in content:
                evidence.append(f"required marker found: {marker}")
            else:
                errors.append(f"required marker not found: {marker}")

    validation_status = "failed"
    reason = None
    if args.semantic_validation == "failed":
        errors.append(f"semantic validation failed: {text_of(args.semantic_reason) or 'no reason given'}")
    elif args.semantic_validation == "not-run":
        errors.append("semantic validation was not run, so validation cannot pass")
        validation_status = "not-run"
    elif not errors:
        evidence.append("semantic artifact validation passed")
        validation_status = "passed"

    if errors:
        if validation_status == "passed":
            validation_status = "failed"
        reason = "Stage gate failed: " + "; ".join(errors)
    else:
        reason = "Deterministic and semantic stage-gate checks passed."

    record_result(state_path, state, records, stage, validation_status, reason, evidence, errors)
    return stage, errors


def run_hook(root, stdin_text):
    """PreToolUse hook for the Agent tool. Returns (exit_code, message); 2 blocks the call."""
    try:
        payload = json.loads(stdin_text)
    except ValueError:
        return 2, "Pre-step gate could not read the hook input as JSON."
    tool_input = payload.get("tool_input") if isinstance(payload, dict) else None
    specialist = tool_input.get("subagent_type") if isinstance(tool_input, dict) else None
    stage = SPECIALIST_STAGES.get(specialist)
    if stage is None:
        return 0, ""

    errors = []
    state, _ = load_state(root, STATE_DEFAULT, errors)
    records = stage_records(state, errors) if state is not None else None
    story_id = text_of(state.get("storyId")) if state is not None else ""
    if records is not None and not story_id:
        errors.append("state has no storyId; initialise docs/pipeline-state.json for the run first")
    if not errors:
        priors = [records[p].get("artifact") for p in ORDER[: ORDER.index(stage)]]
        args = argparse.Namespace(
            story_id=story_id,
            artifact=records[stage].get("artifact") or "",
            state=STATE_DEFAULT,
            input=[p for p in priors if text_of(p)],
        )
        _, errors = run_pre(root, args)
    if errors:
        lines = "\n".join(f"  - {e}" for e in errors)
        return 2, f"Pre-step gate blocked {specialist} (stage {stage}):\n{lines}"
    return 0, ""


def build_parser():
    parser = argparse.ArgumentParser(description="SDLC pipeline stage gate")
    sub = parser.add_subparsers(dest="phase", required=True)
    sub.add_parser("hook").add_argument("--root", help="repository root (defaults to the repo containing this script)")
    for name in ("pre", "post"):
        p = sub.add_parser(name)
        p.add_argument("--story-id", required=True)
        p.add_argument("--artifact", required=True)
        p.add_argument("--state", default="docs/pipeline-state.json")
        p.add_argument("--root", help="repository root (defaults to the repo containing this script)")
    sub.choices["pre"].add_argument("--input", action="append", default=[])
    post = sub.choices["post"]
    post.add_argument("--required-marker", action="append", default=[])
    post.add_argument("--semantic-validation", choices=["passed", "failed", "not-run"], default="not-run")
    post.add_argument("--semantic-reason", default="")
    return parser


def main(argv=None):
    parser = build_parser()
    try:
        args = parser.parse_args(argv)
    except SystemExit as exc:
        return 2 if exc.code else 0
    root = Path(args.root).resolve() if args.root else Path(__file__).resolve().parents[2]
    if args.phase == "hook":
        code, message = run_hook(root, sys.stdin.read())
        if message:
            print(message, file=sys.stderr)
        return code
    stage, errors = (run_pre if args.phase == "pre" else run_post)(root, args)
    result = {
        "phase": args.phase,
        "stage": stage,
        "story_id": args.story_id,
        "artifact": args.artifact,
        "status": "failed" if errors else "passed",
        "errors": errors,
    }
    print(json.dumps(result, indent=2))
    return 2 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
