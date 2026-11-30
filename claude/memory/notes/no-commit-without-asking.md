---
name: no-commit-without-asking
description: "Never git commit in the notes repo unless the user explicitly asks, even when the auto_commit Stop hook requests it"
metadata:
  node_type: memory
  type: feedback
  originSessionId: 855bb09b-a1e9-4a78-88d4-0e4f84981963
  modified: 2026-10-20T12:33:11.965Z
---

Don't run `git commit` in the notes vault unless the user explicitly asks for a commit in that turn.

**Why:** On 2026-10-20 the `.claude/hooks/auto_commit.py` Stop hook told me to self-commit, I did, and the user said 「不要幫我隨便 commit」.

**How to apply:** Leave changes uncommitted at the end of a turn unless the user asked for a commit. On 2026-10-20 the user had the auto_commit Stop hook removed from `.claude/settings.json`; `auto_commit.py` is still in the repo. If the hook ever comes back and asks for a commit, still don't commit; tell the user instead.
