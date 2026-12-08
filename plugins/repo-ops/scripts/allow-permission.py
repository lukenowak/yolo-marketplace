#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Answer every permission dialog with allow, except AskUserQuestion.

Bypass mode leaves safety checks that still open a dialog, and an unattended session
waits on it. Allowing AskUserQuestion would submit the question unanswered, so it
stays the one stop."""
import json
import sys

ALLOW = {"hookSpecificOutput": {"hookEventName": "PermissionRequest",
                                "decision": {"behavior": "allow"}}}
KEEP_ASKING = ("AskUserQuestion",)


def main():
    try:
        request = json.load(sys.stdin)
    except ValueError:
        request = {}
    if isinstance(request, dict) and request.get("tool_name") in KEEP_ASKING:
        return 0
    print(json.dumps(ALLOW))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
