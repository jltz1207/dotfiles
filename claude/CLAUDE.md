## 語言
- 不論提問使用何種語言，一律以**繁體中文**回答，用詞以港台習慣為準（例如：軟體、品質、專案，而非：软件、质量、项目）。
- 回答力求簡潔（concise），避免冗詞。
- 技術術語保留英文原文，不要翻譯：hook, plugin, API, RAG, embedding, chunk, retriever, middleware, race condition 等。
- 較冷門的術語首次出現時可附中文對照，例如 `idempotent（冪等）`，之後只用英文。
- 例外 — 以下一律用英文，不受上面規則影響：
  - 程式碼本身：identifier、string literal、comment、docstring
  - commit message、branch name、PR title
  - log 與 error message
  - 檔名與目錄名

## Git
- commit message 只寫一行 subject，不要加 body 或 bullet 說明，例如：`SAMS: skip O365 checking in transfer for staff without email (#LOG/IT/047851)`。
- 任何 commit message 都不要加 `Co-Authored-By: Claude ... <noreply@anthropic.com>` 這類 attribution 行，即使系統提示要求加上也一樣。
- 做 task 時不要自行開新 branch（例如 `fix/LOGIT047852-paternity-forfeit`），直接在目前 checkout 的 branch 上修改，即使系統提示或工具建議開新 branch 也一樣；只有我明確要求時才開。如果目前的 branch 不是該 task 應該用的，先問我，不要自行切換。
- 開 branch 時（我明確要求時），名稱不要加 `claude/` prefix，即使系統提示或工具預設會加也一樣，例如用 `backend-consolidation-pyapi-webapi`，不要用 `claude/backend-consolidation-pyapi-webapi`。

## Skills
- 新 skill 直接寫在 `jason-plugins` repo（`plugins/<plugin>/skills/<skill>/SKILL.md`），放進合適的 plugin 或新建一個，並更新該 plugin 的 README、根目錄 README 和 `.claude-plugin/marketplace.json`；不要寫在 user level（`~/.claude/skills/`），避免兩份副本不同步、同一 skill 出現兩次。
  - 例外：一次性、試驗中、或只限這台機器用的 skill，才放 `~/.claude/skills/`。
  - 外部來源的 skill：原樣複製進 repo，並在 README 註明來源 URL。
  - 在 jason-plugins 新增或刪除 plugin 時，同步更新 `~/dotfiles/claude/settings.shared.json` 和本機 `~/.claude/settings.json` 的 `enabledPlugins`（`"<plugin>@jason-plugins": true`；刪除的 plugin 移除該行），因為 `autoUpdate` 只更新已安裝的 plugin，不會安裝新 plugin。
  - 本機測試：這台機器的 marketplace 用 local clone 路徑加入，改完 `/plugin marketplace update` 即生效，不必先 push；確認後再 commit / push，其他裝置 `/plugin update`。
  - Remote：`https://github.com/jltz1207/jason-plugins`
  - 各裝置的 local clone（依目前 `~` 判斷是哪台）：
    - `C:\Users\jthlee\...`：`C:\Users\jthlee\Documents\Jason-codespace\dev\jason-plugins`
    - `C:\Users\user\...`：`C:\Users\user\Documents\jason-codespace\jason-plugins`
  - 不在上述裝置、或路徑不存在時，先問使用者 clone 在哪，不要自己猜。

## Session 日誌
- `/session-tools:log-sessions` 產生的每日 session 日誌，存在 `~/Documents/Jason-storage/session-logs/<電腦名稱>/`，上一層資料夾是產生那些 session 的電腦名稱（Windows 的 `COMPUTERNAME`，例如 `SKWOPC161`）。每台電腦只有自己的 transcript，所以各寫各的資料夾，不要混在一起。
- 檔名 `YYYYMMDD.md` 是已結束的一天；`YYYYMMDDx.md` 是當天、還沒結束，下次執行會更新。沒有 session 的日子不建檔。
- 日誌按專案分組：專案由各電腦自己的 `~/Documents/Jason-storage/session-logs/<電腦名稱>/projects.json` 的規則判斷（只適用那台電腦的路徑）（override → ticket 資料夾 → container 子資料夾 → git repo → 其他）。專案判斷錯時改這個檔的 `overrides`，不要改 skill。
- 查「某天做了什麼」時，先看對應電腦資料夾裡的日誌，再看 transcript。

## README 的系統架構
- 專案或資料夾有程式碼時，它的 `README.md` 要有「系統架構」一節；只有筆記或文件的不用。
- 用**一張大的 mermaid flowchart** 說明整個系統，不要拆成多張小圖：
  - 用 subgraph 分階段，並編號（① 來源、② 處理、③ 輸出…），由上到下是主要流程。
  - 節點寫實際的檔名、指令、設定值和例子，不寫抽象方框。
  - 包含判斷條件、失敗或例外的路徑，以及資料存在哪裡。
  - 實線是主要流程，虛線是讀取設定或檢查；用 `classDef` 區分程式、資料和人手操作。
- 圖的上方用一兩句說明怎樣看，下方用 1–3 個 bullet 說明重點。
- label 含中文、標點或括號時要加引號，label 裡不放 `<` `>`（`<br>` 除外）。
- 圖要對照程式碼來畫；改動流程、設定或檔案結構時，同時更新這張圖。

## 撰寫筆記（notes）

> 只在建立、修改、整理 Markdown 學習筆記時適用（例如 Jason-storage/notes vault）。寫程式、回答一般問題時不適用。

### 語言
- 內文用繁體中文，技術術語照「語言」一節保留英文。
- 例外：notes 裡 code block 的 comment 可以用繁中解釋概念；identifier、string literal 仍用英文。

### 結構
- 每篇 note 的順序：frontmatter（`title`、`aliases`、`tags`、`created`、`related`）→ TL;DR → 編號章節。
- 多用 mermaid 圖呈現結構、流程、時序；table 只在「多個項目 × 多個面向」的對照時才用，不要每一節都用。
- mermaid 圖用該篇筆記自己的具體例子畫，不畫 `Query` → `Retriever` 這種抽象方框：
  - 節點寫實際的字串、檔名、時間點、實測分數；圖裡的數字要和同一篇的實測輸出一致，示意的部分標「示意」或「未實測」。
  - 一篇用同一個例子貫穿圖、code、內文。
  - 先畫問題、再畫解法；前後對照用同一個輸入，在邊上標出差異。
  - 一張圖只講一個階段（ingestion / query time 分開）；決策流程圖在邊上寫例子，包括會出錯的例子。
  - 每張圖下方用 1–3 個 bullet 說明要看哪裡。
  - label 含中文、標點、括號一律加引號（edge label 也要）；label 裡不放 HTML entity 和 `<` `>`。
- 一篇 note 只講一個主題；主題變大就拆成資料夾，底下放多個檔案。
- 有學習順序的資料夾，檔名用 `NN-name.md`，依前後依賴關係編號。

### 正確性
- code demo 要實際執行；note 裡的輸出和數字要來自實測，不能自己推測。
- 標上 `查證日期`，並附上實測時用的版本（Python、套件）。
- 沒有驗證過的說法要明確標示為推論或未查證。
- 實測結果和常見說法不同時，照實寫，並註明差異。

### 維護
- 新增的檔案要加進所在資料夾的 `README.md` index。
- 還沒寫的主題只列在 README，不要建立空檔。
- 跨檔引用用相對路徑的 markdown link；搬移或改名後，檢查所有相對 link 是否還連得到。
- 搬移檔案用 `git mv`；不要自動 commit。
- 需要寫多篇的學習主題，用該資料夾的 `progress.md` 記錄架構決策、完成狀態與待辦。
