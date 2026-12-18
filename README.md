# dotfiles

跨裝置同步 Claude Code 的個人設定：全域 `CLAUDE.md`、memory、可攜的 settings，以及自製的 VS Code extension。這個 repo 要保持 **private**。

Skill、agent、hook 不放這裡，放在 [`jason-plugins`](https://github.com/jltz1207/jason-plugins) marketplace，各裝置用 `/plugin install` 安裝。

各樣東西怎麼同步、改完要做什麼，見 [SYNC.md](SYNC.md)。

## 結構

```
dotfiles/
├── SYNC.md                   同步機制說明
├── claude/
│   ├── CLAUDE.md             全域指示的真正內容
│   ├── settings.shared.json  合併進 ~/.claude/settings.json 的鍵（不含 env）
│   ├── memory-map.json       專案名稱 → 各裝置的 cwd
│   └── memory/<name>/        各專案的 memory
├── vscode/
│   └── markdown-table-style/ 本機 VS Code extension：Markdown preview 的 table / mermaid 黑色邊框
│       ├── package.json      extension 定義（markdown.previewStyles）與版本號
│       ├── markdown-table.css
│       └── build_vsix.py     打包成 .vsix（stdlib only；.vsix 不進 git）
└── setup/
    ├── setup.py              核心邏輯（Python 3，只用 stdlib）
    ├── setup.ps1             Windows wrapper
    └── setup.sh              WSL / macOS / Linux wrapper
```

## 安裝到一台裝置

```powershell
git clone <private repo url> $env:USERPROFILE\dotfiles
powershell -File $env:USERPROFILE\dotfiles\setup\setup.ps1          # dry-run
powershell -File $env:USERPROFILE\dotfiles\setup\setup.ps1 -Apply   # 寫入
```

WSL / macOS / Linux：

```sh
git clone <private repo url> ~/dotfiles
sh ~/dotfiles/setup/setup.sh            # dry-run
sh ~/dotfiles/setup/setup.sh --apply    # 寫入
```

Script 可重複執行（idempotent），每次做四件事：

1. **CLAUDE.md**：把 `~/.claude/CLAUDE.md` 改成一行 `@~/dotfiles/claude/CLAUDE.md`。Repo 不在 `~` 底下時改用絕對路徑。
2. **Memory**：依 `memory-map.json` 算出這台裝置的 `~/.claude/projects/<編碼後的 cwd>/memory`，換成指向 `claude/memory/<name>` 的 junction（Windows）或 symlink（其他系統）。
   - 原位置有 repo 沒有的檔案：先合併進 repo。
   - 原位置有同名但內容不同的檔案：標成 `CONFLICT`，這個專案不動，讓你決定要留哪份。
3. **Settings**：把 `settings.shared.json` 的鍵合併進 `~/.claude/settings.json`，其他鍵（例如 `env`）不動。`enabledPlugins` 裡屬於 jason-plugins 但已不在 `settings.shared.json` 的項目會被移除。
4. **VS Code extensions**：`vscode/` 底下每個有 `package.json` 的 extension，若這台裝置還沒裝、或已裝版本比 repo 的舊，就用 `build_vsix.py` 打包，再 `code --install-extension --force` 安裝。之後在 VS Code 執行 `Developer: Reload Window`。
   - 找不到 `code` 指令，或在 WSL：跳過（由 Windows 那邊安裝）。

被取代的檔案會移到 `~/.claude/backups/dotfiles-setup/<timestamp>/`。

`--device <key>` 指定要用 `memory-map.json` 的哪個 key（預設自動判斷 `windows` / `wsl` / 平台名稱），`--skip claude-md|memory|settings|vscode` 跳過某一步。

## 日常使用

- 改 `CLAUDE.md` 或 memory：直接改 repo 裡的檔案，或照常讓 Claude 寫 memory（junction 會寫進 repo），然後 commit + push。
- 其他裝置：`git pull`。CLAUDE.md 和 memory 透過 import / link 立即生效，不用重跑 setup。
- 新增專案的 memory：在 `memory-map.json` 加一筆，然後重跑 setup。
- 改 VS Code extension（例如 `markdown-table.css`）：**一定要把 `package.json` 的 `version` 加一**，再 commit + push；setup 只看版本號判斷要不要重裝。其他裝置 `git pull` 後重跑 setup，再 reload VS Code。
- 新增 VS Code extension：在 `vscode/<name>/` 放 `package.json`、資源檔，並複製一份 `build_vsix.py`。

## 不同步的東西

不要放進這個 repo：

- `.credentials.json`、各種 token
- `projects/*.jsonl` 的 session transcript（要同步 WSL ↔ Windows 的 session，用 `jason-plugins` 的 `/sync:sync-wsl`）
- `file-history/`、`backups/`、`settings.local.json`、`history.jsonl`
- `settings.json` 的 `env`

`.gitignore` 已經擋掉其中大部分，作為保險。
