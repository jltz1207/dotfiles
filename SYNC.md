# Claude Code 跨裝置同步說明

這份文件說明 `~/.claude` 裡各樣東西怎麼在各裝置之間同步：同步經過哪個 repo、用什麼機制、改完之後要做什麼、什麼時候生效。

> 最後確認：2026-12-18，Claude Code 2.1.332，Windows 11。plugin 自動安裝和 `autoUpdate` 的行為整理自 code.claude.com 官方文件，未全部實測。

## 1. 總覽

```mermaid
flowchart LR
    subgraph D["dotfiles（private）"]
        D1["claude/CLAUDE.md"]
        D2["claude/memory/name/"]
        D3["claude/settings.shared.json"]
    end
    subgraph P["jason-plugins（GitHub）"]
        P1[".claude-plugin/marketplace.json"]
        P2["plugins/plugin/skills/..."]
    end
    subgraph C["~/.claude（每台裝置）"]
        C1["CLAUDE.md（一行 @import）"]
        C2["projects/encoded-cwd/memory（junction / symlink）"]
        C3["settings.json"]
        C4["plugins/cache/jason-plugins/..."]
    end
    D1 -->|"@import，即時生效"| C1
    D2 -->|"junction，即時生效"| C2
    D3 -->|"setup.py 合併，要重跑 setup"| C3
    C3 -->|"enabledPlugins + extraKnownMarketplaces"| C4
    P -->|"Claude Code 啟動時下載 / autoUpdate"| C4
```

| 東西 | 來源 | 機制 | 改完後其他裝置要做什麼 |
|---|---|---|---|
| 全域指示 | `dotfiles/claude/CLAUDE.md` | `~/.claude/CLAUDE.md` 只有一行 `@~/dotfiles/claude/CLAUDE.md` | `git pull` |
| 專案 memory | `dotfiles/claude/memory/<name>/` | junction（Windows）或 symlink 指向 repo | `git pull`；新增專案要先加進 `memory-map.json` 再重跑 setup |
| settings | `dotfiles/claude/settings.shared.json` | `setup.py` 把這些 key 合併進 `~/.claude/settings.json` | `git pull` 加重跑 setup |
| skills | `jason-plugins/plugins/<plugin>/skills/` | 以 plugin 安裝，存在 `~/.claude/plugins/cache/` | 已安裝的 plugin 由 `autoUpdate` 自動更新；新 plugin 見 Section 5 |
| VS Code extension | `dotfiles/vscode/<name>/` | `setup.py` 打包成 `.vsix`，`code --install-extension` 安裝到 `~/.vscode/extensions/` | 改內容時把 `package.json` 版本號加一；其他裝置 `git pull` 加重跑 setup，再 reload VS Code |
| session transcript | `~/.claude/projects/*.jsonl` | 不經 git；WSL ↔ Windows 用 `/sync:sync-wsl` | 手動執行 |

## 2. CLAUDE.md

- 真正的內容在 `claude/CLAUDE.md`。`~/.claude/CLAUDE.md` 只有一行 import，由 setup 寫入。
- 直接改 repo 裡的檔案就會生效，Claude Code 下次讀取時就是新內容。
- 其他裝置 `git pull` 後即時生效，不用重跑 setup。

## 3. Memory

```mermaid
flowchart LR
    A["memory-map.json: notes.windows = c:\\Users\\jthlee\\Documents\\Jason-storage\\notes"] --> B["編碼後：c--Users-jthlee-Documents-Jason-storage-notes"]
    B --> C["~/.claude/projects/c--Users-jthlee-Documents-Jason-storage-notes/memory"]
    C -->|"junction"| D["dotfiles/claude/memory/notes"]
```

- Claude Code 依專案的 cwd 存 memory，cwd 裡每個非英數字元都換成 `-`。同一個專案在不同裝置路徑不同，所以要用 `memory-map.json` 對照各裝置的路徑：

  | key | 裝置 |
  |---|---|
  | `windows` | 這台，`C:\Users\jthlee` |
  | `wsl` | 這台的 WSL |
  | `windows-laptop` | 筆電，`C:\Users\user`；執行 setup 時要加 `--device windows-laptop` |

- Claude 寫 memory 時，會經由 junction 直接寫進 repo，之後 commit 並 push 即可。
- 新增專案：在 `memory-map.json` 加一筆，然後重跑 setup。
- 目前同步的專案：`asistai`、`notes`。其他專案的 memory 只留在本機。

## 4. Settings

`setup.py` 讀取 `settings.shared.json`，合併進 `~/.claude/settings.json`：

- 最外層的 key 直接覆蓋。
- 值是 object 的 key（例如 `enabledPlugins`），用 `dict.update` 合併：新增或覆蓋。
- **例外，會刪除項目**：`enabledPlugins` 裡屬於 `settings.shared.json` 宣告的 marketplace（目前是 `@jason-plugins`）、但已經不在 `settings.shared.json` 的項目，會被移除。log 會顯示 `[remove]`。其他 marketplace 的項目（例如 `@claude-plugins-official`）不受影響。
- 不在 `settings.shared.json` 裡的 key（例如 `env`、`modelSettings`）保持原樣，不會被改動。
- 寫入前會備份到 `~/.claude/backups/dotfiles-setup/<timestamp>/settings.json`。

例如 `skh-work` 改名為 `skh`：在 `settings.shared.json` 把 `skh-work@jason-plugins` 換成 `skh@jason-plugins`，其他裝置重跑 setup 之後，`settings.json` 會刪掉 `skh-work@jason-plugins`、加上 `skh@jason-plugins`。已下載的舊 plugin 檔案可能還留在 cache，可以用 `/plugin uninstall` 清掉（未實測）。

目前同步的 key：

```json
{
  "enabledPlugins": { "sync@jason-plugins": true, "skh@jason-plugins": true, "...": true },
  "extraKnownMarketplaces": {
    "jason-plugins": {
      "source": { "source": "github", "repo": "jltz1207/jason-plugins" },
      "autoUpdate": true
    }
  },
  "cleanupPeriodDays": 36500
}
```

## 5. Skills 與 plugins

Skill 不放在 dotfiles，也不放在 `~/.claude/skills/`，一律寫在 [`jason-plugins`](https://github.com/jltz1207/jason-plugins)，以 plugin 安裝。

```mermaid
flowchart TD
    A["改 jason-plugins，commit + push"] --> B{"改了什麼"}
    B -->|"已安裝 plugin 裡的 skill（改內容或新增 skill）"| C["其他裝置：開 session 後 autoUpdate 背景更新，再 /reload-plugins 或重開"]
    B -->|"新增 plugin"| D["dotfiles：settings.shared.json 的 enabledPlugins 加 name@jason-plugins: true"]
    D --> E["其他裝置：git pull dotfiles + 重跑 setup，重開後自動安裝"]
    B -->|"刪除或改名 plugin"| F["dotfiles：更新 settings.shared.json"]
    F --> G["其他裝置：git pull + 重跑 setup，舊的那一行會自動刪掉；必要時 /plugin uninstall 舊名"]
```

- `extraKnownMarketplaces` 告訴 Claude Code 去哪裡找 plugin，`enabledPlugins` 告訴它要開哪些。寫在 user settings 的 `true`，plugin 還沒安裝時，啟動後會自動下載。
- `autoUpdate` 只更新**已安裝**的 plugin，不會安裝 marketplace 新增的 plugin。所以新增 plugin 一定要同時更新 `settings.shared.json`。
- `plugin.json` 不寫 `version`，每個 commit 都算一個新版本，autoUpdate 才會抓到。
- 實際檔案在 `~/.claude/plugins/cache/jason-plugins/<plugin>/<commit hash>/`。不要直接改 cache，下次更新時會被蓋掉。
- 外部來源的 skill，原樣複製進 jason-plugins，並在 README 註明來源。

## 6. VS Code extension

目前只有 `markdown-table-style`：用 `markdown.previewStyles` 為 VS Code 內建 Markdown preview 的 table 和 mermaid 加黑色邊框，任何資料夾都會套用。

```mermaid
flowchart LR
    A["dotfiles/vscode/markdown-table-style/ version 0.0.1"] -->|"setup.py：未裝或版本較舊"| B["build_vsix.py 打包 .vsix"]
    B -->|"code --install-extension --force"| C["~/.vscode/extensions/jason-local.markdown-table-style-0.0.1/"]
    C -->|"Developer: Reload Window"| D["Markdown preview 套用樣式"]
```

- VS Code 讀的是安裝時複製到 `~/.vscode/extensions/` 的副本，不是 dotfiles 裡的檔案，所以改了 CSS 不會自動生效。
- setup 只比較版本號：**改內容一定要把 `package.json` 的 `version` 加一**，否則其他裝置不會重裝。
- 不用 `markdown.styles` 的原因：preview 只能從 workspace 資料夾和 extension 載入本機檔案，user settings 寫絕對路徑會出現 "Could not load 'markdown.styles'"。
- 在 WSL 或沒有 `code` 指令的裝置，setup 會跳過這一步。

## 7. 不同步的東西

| 東西 | 原因 |
|---|---|
| `.credentials.json`、各種 token | 機密 |
| `settings.json` 的 `env` | 可能含機密或只適用這台機器 |
| `settings.local.json` | 本機專用 |
| `projects/*.jsonl`（session transcript） | 太大、含對話內容；WSL ↔ Windows 用 `/sync:sync-wsl`，桌面 app 的其他帳號用 `/sync:sync-all-desk-session` |
| `file-history/`、`backups/`、`history.jsonl` | 本機暫存 |
| `~/.claude/skills/` | 只放一次性或限這台機器用的 skill |
| `Jason-storage/session-logs/<電腦名稱>/`（日誌和 `projects.json`） | 不在 dotfiles；放在 Jason-storage，每台電腦一個資料夾。`projects.json` 只寫那台電腦的路徑，新電腦要在自己的資料夾建一份，否則 log-sessions 只能用 git repo 和資料夾名稱判斷專案 |

## 8. 新裝置檢查清單

1. 把 dotfiles clone 到 `~/dotfiles`。
2. 先 dry-run 執行 `setup.ps1`，看 log 有沒有 `CONFLICT`，再用 `-Apply` 寫入。筆電要加 `--device windows-laptop`。
3. 開 Claude Code。依 `extraKnownMarketplaces` 和 `enabledPlugins`，jason-plugins 的 plugin 應該會自動安裝。
4. 用 `/plugin` 確認已安裝的 plugin，並把舊名或已刪除的 plugin uninstall 掉。
5. 開 VS Code 執行 `Developer: Reload Window`，確認 Markdown preview 的 table 有邊框（setup 已安裝 `markdown-table-style`）。
