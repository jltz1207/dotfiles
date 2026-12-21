---
name: no-exitplanmode-write-md-instead
description: User rejects the ExitPlanMode approval dialog; wants plans written directly as markdown files into docs/design/ instead.
metadata:
  type: feedback
---

不要用 `ExitPlanMode` 的核准對話框收尾。使用者在這個專案已經連續拒絕三次。要交付計畫時，直接用 Write 工具把 markdown 寫進 `docs/design/`，並遵守 `docs/design/CLAUDE.md`（frontmatter `status`、日期後綴、provenance table）。

**Why:** 使用者要的是可以留在 repo 裡、之後能重讀與 review 的文件，不是一次性的核准 UI。

**How to apply:** 被要求「plan / 規劃 / output 成 markdown」時，先讀 `docs/design/CLAUDE.md`，還沒開工的設 `status: backlog`，然後簡短說明寫了什麼、放在哪。檔名用英文，內容用繁體中文。舊位置 `docs/plans/`、`plans/<status>/` 已不存在；2026-12-18 起 plan 統一放 `docs/design/`（平放，不分 status 資料夾）。
