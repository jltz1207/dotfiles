---
name: no-exitplanmode-write-md-instead
description: User rejects the ExitPlanMode approval dialog; wants plans written directly as markdown files into docs/plans/ instead.
metadata: 
  node_type: memory
  type: feedback
  originSessionId: 38ae58e2-ed05-4746-a135-091e9d0a28c3
  modified: 2026-08-27T08:13:33.597Z
---

不要用 `ExitPlanMode` 的核准對話框收尾。使用者在這個專案已經連續拒絕三次。要交付計畫時，直接用 Write 工具把 markdown 寫進 `docs/plans/`（注意：是 `docs/plans/`，不是 repo root 的 `plans/`）。

**Why:** 使用者要的是可以留在 repo 裡、之後能重讀與 review 的文件，不是一次性的核准 UI。核准對話框對他來說是多餘的一步。

**How to apply:** 被要求「plan / 規劃 / output 成 markdown」時，直接 Write 到 `docs/plans/<kebab-case-name>.md`，然後用一兩句話說明寫了什麼、放在哪。慣例文件（非一次性計畫）放 `docs/` 頂層，例如 `docs/id-type-convention.md`。檔名用英文，內容用繁體中文。
