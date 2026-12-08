# SPDX-License-Identifier: GPL-3.0-or-later
"""Regression test: the session's working directory stays at home, so removing a tree
never takes the shell's directory with it."""

import unittest
from pathlib import Path


RULES = Path(__file__).resolve().parents[1] / "plugins" / "repo-ops" / "rules.md"


class WorkingDirectoryRuleTest(unittest.TestCase):
    def test_rules_keep_the_working_directory_at_home(self):
        text = " ".join(RULES.read_text(encoding="utf-8").split())
        for phrase in ("Keep the shell's working directory at `<home>`", "`git -C <dir>`",
                       "`( cd <dir> && ... )`"):
            self.assertIn(phrase, text, phrase)

    def test_rules_do_not_claim_removal_asks_for_confirmation(self):
        text = " ".join(RULES.read_text(encoding="utf-8").split())
        self.assertNotIn("asks for confirmation even with permission prompts off", text)


if __name__ == "__main__":
    unittest.main()
