---
name: no-branch-without-consent
description: Never create a git branch without asking the user first
metadata:
  node_type: memory
  type: feedback
  originSessionId: bf27de02-78d5-40ac-8476-fb14434d956b
  modified: 2026-12-19T16:36:16.727Z
---

Do not create a git branch (git checkout -b / git switch -c / git branch <name>) unless the user has explicitly agreed to that branch in this turn.

**Why:** On 2026-12-20 the user had to clean up branches Claude created on its own (docs/readme-run-and-debug, fix/healthcheck-version) and asked that branches never be created without consent.

**How to apply:** When a commit is requested, commit on the current branch, or ask first ("commit on master, or on a new branch named X?"). Choosing "Commit on a branch" from a wrap_up button counts as consent only for that one branch.
