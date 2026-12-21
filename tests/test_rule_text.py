# SPDX-License-Identifier: GPL-3.0-or-later
"""Regression tests for rules that are prose only."""

import unittest
from pathlib import Path


RULES = Path(__file__).resolve().parents[1] / "plugins" / "repo-ops" / "rules.md"


def rules():
    return " ".join(RULES.read_text(encoding="utf-8").split())


class RuleTextTest(unittest.TestCase):
    def test_tdd_rule_is_language_neutral(self):
        self.assertNotIn("unittest.mock", rules())
        self.assertIn("the language's standard mocking library", rules())

    def test_commit_messages_are_one_line(self):
        text = rules()
        self.assertNotIn("Terse commit subjects", text)
        self.assertNotIn("Aim for a commit message", text)
        self.assertNotIn("too complex for one line", text)
        self.assertIn("A commit message is one terse line stating the reason", text)

    def test_commit_body_needs_an_explicit_reason(self):
        text = rules()
        for phrase in ("Add a body only for why now, a constraint, a rejected alternative "
                       "or an external decision",
                       "A description of what the change does or how it works is none of "
                       "these: it belongs in the README",
                       "Folding work into an existing commit leaves its message as short "
                       "as it was"):
            self.assertIn(phrase, text, phrase)

    def test_system_packages_install_without_asking(self):
        self.assertNotIn("Ask before installing a system package", rules())
        self.assertIn("Install the system packages a task needs without asking", rules())

    def test_environment_setup_needs_no_questions(self):
        text = rules()
        for phrase in ("tool builds", "keys and credential stores",
                       "find, download or build it yourself",
                       "Ask only for what exists solely with the user"):
            self.assertIn(phrase, text, phrase)

    def test_own_branch_failures_are_in_scope(self):
        self.assertIn("Fixing failures of your own task branch, CI failures included, is "
                      "within scope", rules())

    def test_development_loop_waits_for_ci_itself(self):
        text = rules()
        for phrase in ("## Development loop", "scheduled self-wakeup",
                       "never ask the user to check back later", "*pre-existing*",
                       "*infrastructure*", "\"flake\" is not a verdict",
                       "two fix attempts without measurable progress"):
            self.assertIn(phrase, text, phrase)

    def test_external_references_carry_full_urls(self):
        self.assertIn("Give every external reference its full URL at least once in the same "
                      "message", rules())

    def test_messages_lead_with_the_conclusion(self):
        self.assertIn("Lead with the conclusion", rules())

    def test_times_are_reported_in_the_configured_zone(self):
        self.assertIn("`timezone`", rules())
        self.assertIn("label only a deliberately foreign zone", rules())

    def test_setup_records_the_timezone(self):
        skill = (RULES.parent / "skills" / "setup" / "SKILL.md").read_text(encoding="utf-8")
        example = (RULES.parent / "repo.json.example").read_text(encoding="utf-8")
        self.assertIn("`timezone`", skill)
        self.assertIn('"timezone"', example)

    def test_development_loop_skips_arenas_without_ci(self):
        self.assertIn("If the push starts no CI run, the local test run is the verdict",
                      rules())

if __name__ == "__main__":
    unittest.main()
