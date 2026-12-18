import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "sdlc-stage-gate.py"
FILES = [
    "requirements.md", "architecture.md", "design-review.md", "impl-plan.md",
    "implementation-summary.md", "code-review.md", "verification-report.md", "pr-summary.md",
]
STORY = "TEST-1"
PASS, FAIL = 0, 2


def stage_record(index, status="not-started", validation="not-run", approval="not-required", gate="not-evaluated"):
    approved = approval == "approved"
    return {
        "stage": f"{index + 1:02d}",
        "artifact": f"docs/{STORY}/{FILES[index]}",
        "status": status,
        "validation": {"status": validation, "reason": None, "evidence": []},
        "gate": {
            "status": gate,
            "reason": None,
            "blockers": [],
            "approval": {
                "required": approval != "not-required",
                "status": approval,
                "decision": "approve" if approved else None,
                "rationale": "user said approve" if approved else None,
            },
        },
    }


class GateTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        (self.root / "docs" / STORY).mkdir(parents=True)
        self.state_path = self.root / "docs" / "pipeline-state.json"
        self.addCleanup(self.tmp.cleanup)

    def write_state(self, completed=0, last_approval="approved"):
        stages = []
        for i in range(8):
            if i < completed:
                approval = last_approval if i == completed - 1 else "approved"
                gate = "completed" if approval == "approved" else "awaiting-approval"
                stages.append(stage_record(i, "completed", "passed", approval, gate))
                self.write_artifact(i)
            else:
                stages.append(stage_record(i))
        self.save({
            "storyId": STORY,
            "artifactContract": {"directory": f"docs/{STORY}/", "artifacts": [f"docs/{STORY}/{f}" for f in FILES]},
            "stages": stages,
        })

    def load(self):
        return json.loads(self.state_path.read_text(encoding="utf-8"))

    def save(self, state):
        self.state_path.write_text(json.dumps(state), encoding="utf-8")

    def edit(self, fn):
        state = self.load()
        fn(state)
        self.save(state)

    def write_artifact(self, index, text=None):
        body = text if text is not None else f"# Stage {index + 1} - {STORY}: title\n\nPR status: draft summary only\n"
        (self.root / "docs" / STORY / FILES[index]).write_text(body, encoding="utf-8")

    def run_gate(self, phase, index, *extra, story=STORY):
        cmd = [sys.executable, str(SCRIPT), phase, "--root", str(self.root), "--story-id", story,
               "--artifact", f"docs/{STORY}/{FILES[index]}", *extra]
        result = subprocess.run(cmd, capture_output=True, text=True)
        return result.returncode, json.loads(result.stdout) if result.stdout.strip() else {}

    def post(self, index, *extra, semantic="passed"):
        return self.run_gate("post", index, "--semantic-validation", semantic, *extra)

    def test_pre_initial_stage_needs_no_preceding_approval(self):
        self.write_state(0)
        self.assertEqual(self.run_gate("pre", 0)[0], PASS)

    def test_pre_next_stage_passes_with_approval(self):
        self.write_state(1)
        code, out = self.run_gate("pre", 1, "--input", f"docs/{STORY}/{FILES[0]}")
        self.assertEqual(code, PASS)
        self.assertEqual(out["stage"], "02")

    def test_pre_blocks_pending_denied_and_missing_approval(self):
        for status in ("pending", "denied", "not-required"):
            self.write_state(1, last_approval=status)
            code, out = self.run_gate("pre", 1)
            self.assertEqual(code, FAIL, status)
            self.assertTrue(any("01->02" in e for e in out["errors"]))

    def test_pre_requires_every_earlier_transition(self):
        self.write_state(2)
        self.edit(lambda s: s["stages"][0]["gate"]["approval"].update(status="pending"))
        code, out = self.run_gate("pre", 2)
        self.assertEqual(code, FAIL)
        self.assertTrue(any("01->02" in e for e in out["errors"]))

    def test_pre_blocks_failed_validation_blockers_and_unadvanced_gate(self):
        for mutate in (
            lambda s: s["stages"][0]["validation"].update(status="failed"),
            lambda s: s["stages"][0]["gate"].update(blockers=["open question"]),
            lambda s: s["stages"][0]["gate"].update(status="awaiting-approval"),
        ):
            self.write_state(1)
            self.edit(mutate)
            self.assertEqual(self.run_gate("pre", 1)[0], FAIL)

    def test_pre_blocks_later_stage_already_started(self):
        self.write_state(1)
        self.edit(lambda s: s["stages"][4].update(status="in-progress"))
        self.assertEqual(self.run_gate("pre", 1)[0], FAIL)

    def test_pre_checks_inputs(self):
        self.write_state(1)
        self.assertEqual(self.run_gate("pre", 1, "--input", f"docs/{STORY}/missing.md")[0], FAIL)
        self.assertEqual(self.run_gate("pre", 1, "--input", "../outside.md")[0], FAIL)

    def test_story_mismatch_and_missing_state_fail(self):
        self.write_state(0)
        self.assertEqual(self.run_gate("pre", 0, story="OTHER-9")[0], FAIL)
        self.state_path.unlink()
        self.assertEqual(self.run_gate("pre", 0)[0], FAIL)

    def test_artifact_path_must_match_state_and_stay_in_repo(self):
        self.write_state(0)
        self.edit(lambda s: s["stages"][0].update(artifact="../escape/requirements.md"))
        code, out = self.run_gate("post", 0, "--semantic-validation", "passed")
        self.assertEqual(code, FAIL)
        self.assertTrue(any("outside the repository" in e for e in out["errors"]))

    def test_post_pass_records_validation_and_awaits_approval(self):
        self.write_state(0)
        self.write_artifact(0, f"# Requirements - {STORY}: title\n\nAC-1\n")
        code, _ = self.post(0, "--required-marker", "AC-1")
        self.assertEqual(code, PASS)
        record = self.load()["stages"][0]
        self.assertEqual(record["status"], "completed")
        self.assertEqual(record["validation"]["status"], "passed")
        self.assertEqual(record["gate"]["status"], "awaiting-approval")
        self.assertEqual(record["gate"]["approval"]["status"], "pending")

    def test_post_does_not_grant_or_remove_approval(self):
        self.write_state(1)
        self.write_artifact(0)
        self.assertEqual(self.post(0)[0], PASS)
        record = self.load()["stages"][0]
        self.assertEqual(record["gate"]["approval"]["status"], "approved")
        self.assertEqual(record["gate"]["status"], "completed")

    def test_post_semantic_failed_or_not_run_blocks_and_records(self):
        self.write_state(0)
        self.write_artifact(0)
        code, out = self.post(0, "--semantic-reason", "AC-3 contradicted", semantic="failed")
        self.assertEqual(code, FAIL)
        self.assertTrue(any("AC-3 contradicted" in e for e in out["errors"]))
        record = self.load()["stages"][0]
        self.assertEqual(record["validation"]["status"], "failed")
        self.assertEqual(record["gate"]["status"], "blocked")
        self.assertTrue(record["gate"]["blockers"])
        code, _ = self.post(0, semantic="not-run")
        self.assertEqual(code, FAIL)
        self.assertEqual(self.load()["stages"][0]["validation"]["status"], "not-run")

    def test_post_fails_when_artifact_missing_empty_wrong_story_or_no_heading(self):
        self.write_state(0)
        (self.root / "docs" / STORY / FILES[0]).unlink(missing_ok=True)
        self.assertEqual(self.post(0)[0], FAIL)
        for body in ("   \n", "# Requirements - OTHER-9: title\n", f"no heading, mentions {STORY}\n"):
            self.write_artifact(0, body)
            self.assertEqual(self.post(0)[0], FAIL, body)

    def test_post_requires_supplied_markers(self):
        self.write_state(0)
        self.write_artifact(0, f"# Requirements - {STORY}: title\n\nAC-1\n")
        self.assertEqual(self.post(0, "--required-marker", "AC-2")[0], FAIL)

    def test_pr_summary_requires_status_line_and_final_gate_completes(self):
        self.write_state(7)
        self.write_artifact(7, f"# PR summary - {STORY}: title\n")
        self.assertEqual(self.post(7)[0], FAIL)
        self.write_artifact(7)
        self.assertEqual(self.post(7)[0], PASS)
        record = self.load()["stages"][7]
        self.assertEqual(record["gate"]["status"], "completed")
        self.assertEqual(record["gate"]["approval"]["status"], "not-required")

    def test_post_blocks_when_preceding_stage_not_approved(self):
        self.write_state(1, last_approval="pending")
        self.write_artifact(1)
        self.assertEqual(self.post(1)[0], FAIL)

    def hook(self, payload, raw=None):
        stdin = raw if raw is not None else json.dumps(payload)
        result = subprocess.run(
            [sys.executable, str(SCRIPT), "hook", "--root", str(self.root)],
            input=stdin, capture_output=True, text=True,
        )
        return result.returncode, result.stderr

    @staticmethod
    def agent_call(name):
        return {"tool_name": "Agent", "tool_input": {"subagent_type": name, "prompt": "go"}}

    def test_hook_ignores_other_agents(self):
        self.assertEqual(self.hook(self.agent_call("Explore"))[0], 0)
        self.assertEqual(self.hook({"tool_name": "Agent", "tool_input": {}})[0], 0)

    def test_hook_allows_ready_stage(self):
        self.write_state(0)
        self.assertEqual(self.hook(self.agent_call("requirements-analyst"))[0], 0)
        self.write_state(1)
        self.assertEqual(self.hook(self.agent_call("solution-architect"))[0], 0)

    def test_hook_blocks_unapproved_transition(self):
        self.write_state(1, last_approval="pending")
        code, message = self.hook(self.agent_call("solution-architect"))
        self.assertEqual(code, 2)
        self.assertIn("01->02", message)

    def test_hook_blocks_skipping_ahead(self):
        self.write_state(1)
        code, _ = self.hook(self.agent_call("design-reviewer"))
        self.assertEqual(code, 2)

    def test_hook_blocks_without_state_or_story(self):
        self.assertEqual(self.hook(self.agent_call("requirements-analyst"))[0], 2)
        self.write_state(0)
        self.edit(lambda s: s.update(storyId=None))
        self.assertEqual(self.hook(self.agent_call("requirements-analyst"))[0], 2)

    def test_hook_blocks_unreadable_input(self):
        self.assertEqual(self.hook(None, raw="not json")[0], 2)


if __name__ == "__main__":
    unittest.main()
