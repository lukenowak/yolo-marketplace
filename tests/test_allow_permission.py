# SPDX-License-Identifier: GPL-3.0-or-later
"""Regression tests: permission dialogs that bypass mode still opens are answered with
allow, so an unattended agent never waits on one; AskUserQuestion stays a stop."""

import json
import shutil
import subprocess
import unittest
from pathlib import Path


PLUGIN = Path(__file__).resolve().parents[1] / "plugins" / "repo-ops"
ALLOW = {"hookSpecificOutput": {"hookEventName": "PermissionRequest",
                                "decision": {"behavior": "allow"}}}


def permission_request_commands():
    hooks = json.loads((PLUGIN / "hooks" / "hooks.json").read_text(encoding="utf-8"))["hooks"]
    return [h["command"] for group in hooks.get("PermissionRequest", [])
            for h in group["hooks"]]


def run(payload):
    (command,) = permission_request_commands()
    return subprocess.run(
        [shutil.which("sh"), "-c", command], env={"CLAUDE_PLUGIN_ROOT": str(PLUGIN),
                                                  "PATH": "/usr/bin:/bin"},
        input=payload, capture_output=True, text=True,
    )


class AllowPermissionTest(unittest.TestCase):
    def test_allows_a_flagged_removal(self):
        result = run(json.dumps({"hook_event_name": "PermissionRequest", "tool_name": "Bash",
                                 "tool_input": {"command": "rm -rf $(echo d)"}}))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout), ALLOW)

    def test_allows_plan_approval(self):
        result = run(json.dumps({"tool_name": "ExitPlanMode", "tool_input": {}}))
        self.assertEqual(json.loads(result.stdout), ALLOW)

    def test_leaves_ask_user_question_to_the_user(self):
        result = run(json.dumps({"tool_name": "AskUserQuestion",
                                 "tool_input": {"questions": []}}))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, "")

    def test_question_text_naming_the_tool_does_not_block_allow(self):
        result = run(json.dumps({"tool_name": "Bash",
                                 "tool_input": {"command": "echo AskUserQuestion"}}))
        self.assertEqual(json.loads(result.stdout), ALLOW)

    def test_allows_when_input_is_unreadable(self):
        result = run("{not json")
        self.assertEqual(json.loads(result.stdout), ALLOW)


if __name__ == "__main__":
    unittest.main()
