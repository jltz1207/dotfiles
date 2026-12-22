---
name: no-worktree-or-branch-switch-without-asking
description: Never create a git worktree, create a branch, or switch branches unless the user has agreed first
metadata:
  type: feedback
---

Do not add a worktree or create/switch branches without the user's explicit consent; ask first.

**Why:** On 2026-12-21 the user asked for this after a note was committed on an app-created worktree branch (`claude/...`), so it was not visible in their main vault.
**How to apply:** Applies to `git worktree add`, `git switch`/`checkout <branch>`, `git branch <new>`, EnterWorktree, and sessions/agents started with worktree isolation. If the session already starts inside a worktree, say so and ask where to write before editing or committing. Throwaway demo repos in the scratchpad are fine. Related: [[no-commit-without-asking]].
