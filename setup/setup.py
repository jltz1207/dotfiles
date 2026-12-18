#!/usr/bin/env python3
"""Wire this dotfiles repo into ~/.claude on the current device.

1. ~/.claude/CLAUDE.md becomes a single @import line pointing at claude/CLAUDE.md.
2. Each project in claude/memory-map.json gets its ~/.claude/projects/<encoded cwd>/memory
   replaced by a junction (Windows) or symlink (elsewhere) to claude/memory/<name>.
   Existing memory files are merged into the repo first; differing files stop that project.
3. Keys from claude/settings.shared.json are merged into ~/.claude/settings.json; enabledPlugins
   entries of a marketplace declared there but no longer listed are removed.
4. Each VS Code extension in vscode/<name>/ (package.json + build_vsix.py) is built and installed with
   `code --install-extension` when it is missing or older than the repo version. Skipped without `code`
   and on WSL (the Windows side installs it).

Dry-run by default; pass --apply to write. Safe to run repeatedly.
Anything replaced is moved to ~/.claude/backups/dotfiles-setup/<timestamp>/.
Standard library only.
"""

import argparse
import filecmp
import json
import os
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

IS_WINDOWS = os.name == "nt"
REPO = Path(__file__).resolve().parent.parent
CLAUDE_SRC = REPO / "claude"
VSCODE_SRC = REPO / "vscode"


def encode_project_dir(cwd):
    """Claude Code's project dir naming: every non-alphanumeric char -> '-'."""
    return re.sub(r"[^A-Za-z0-9]", "-", cwd)


def default_device():
    if IS_WINDOWS:
        return "windows"
    proc = Path("/proc/version")
    if proc.exists() and "microsoft" in proc.read_text(errors="ignore").lower():
        return "wsl"
    return sys.platform  # e.g. "darwin", "linux"


def import_line(home):
    target = CLAUDE_SRC / "CLAUDE.md"
    try:
        rel = target.relative_to(home)
        return "@~/" + rel.as_posix()
    except ValueError:
        return "@" + target.as_posix()


def same_path(a, b):
    return os.path.normcase(os.path.realpath(a)) == os.path.normcase(os.path.realpath(b))


def is_link(p):
    p = Path(p)
    if p.is_symlink():
        return True
    isj = getattr(os.path, "isjunction", None)
    return bool(isj and isj(p))


def make_link(link, target):
    if IS_WINDOWS:
        out = subprocess.run(["cmd", "/c", "mklink", "/J", str(link), str(target)], capture_output=True, text=True)
        if out.returncode != 0:
            raise OSError(out.stdout + out.stderr)
    else:
        os.symlink(target, link, target_is_directory=True)


class Setup:
    def __init__(self, claude_home, device, apply):
        self.home = Path.home()
        self.claude = claude_home
        self.device = device
        self.apply = apply
        root = claude_home / "backups" / "dotfiles-setup" / time.strftime("%Y%m%d-%H%M%S")
        n = 1
        while root.with_name(f"{root.name}-{n}" if n > 1 else root.name).exists():
            n += 1
        self.backup_root = root.with_name(f"{root.name}-{n}" if n > 1 else root.name)
        self.problems = 0

    def log(self, status, msg):
        print(f"  [{status}] {msg}")

    def backup(self, path, name):
        dest = self.backup_root / name
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.move(str(path), str(dest))
        return dest

    # ---------- 1. CLAUDE.md ----------
    def claude_md(self):
        print("CLAUDE.md")
        line = import_line(self.home)
        dst = self.claude / "CLAUDE.md"
        if dst.exists() and dst.read_text(encoding="utf-8", errors="replace").strip() == line:
            self.log("ok", f"already imports {line}")
            return
        if dst.exists() and not filecmp.cmp(dst, CLAUDE_SRC / "CLAUDE.md", shallow=False):
            self.log("warn", "current CLAUDE.md differs from the repo copy; it will be backed up, not merged")
        self.log("write", f"{dst} -> {line}")
        if self.apply:
            if dst.exists():
                self.log("backup", str(self.backup(dst, "CLAUDE.md")))
            dst.parent.mkdir(parents=True, exist_ok=True)
            dst.write_text(line + "\n", encoding="utf-8")

    # ---------- 2. memory ----------
    def find_project_dir(self, name):
        projects = self.claude / "projects"
        if projects.is_dir():
            for d in projects.iterdir():
                if d.is_dir() and (d.name == name or (IS_WINDOWS and d.name.lower() == name.lower())):
                    return d
        return projects / name

    def memory(self):
        print("Memory")
        mapping = json.loads((CLAUDE_SRC / "memory-map.json").read_text(encoding="utf-8"))
        for name, paths in mapping.items():
            cwd = paths.get(self.device)
            if not cwd:
                self.log("skip", f"{name}: no path for device '{self.device}'")
                continue
            target = CLAUDE_SRC / "memory" / name
            proj = self.find_project_dir(encode_project_dir(cwd))
            mem = proj / "memory"
            label = f"{name}: {mem}"

            if is_link(mem):
                if same_path(mem, target):
                    self.log("ok", f"{label} already links to repo")
                else:
                    self.log("CONFLICT", f"{label} links somewhere else ({os.path.realpath(mem)})")
                    self.problems += 1
                continue

            to_merge, conflicts = [], []
            if mem.is_dir():
                for f in mem.rglob("*"):
                    if not f.is_file():
                        continue
                    rel = f.relative_to(mem)
                    r = target / rel
                    if not r.exists():
                        to_merge.append(rel)
                    elif not filecmp.cmp(f, r, shallow=False):
                        conflicts.append(rel)
            if conflicts:
                self.log("CONFLICT", f"{label}: differs from repo: {', '.join(map(str, conflicts))}; left untouched")
                self.problems += 1
                continue

            for rel in to_merge:
                self.log("merge", f"{name}/{rel.as_posix()} -> repo")
            self.log("link", f"{label} -> {target}")
            if not self.apply:
                continue
            target.mkdir(parents=True, exist_ok=True)
            for rel in to_merge:
                (target / rel).parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(mem / rel, target / rel)
            if mem.exists():
                self.log("backup", str(self.backup(mem, f"{proj.name}/memory")))
            proj.mkdir(parents=True, exist_ok=True)
            make_link(mem, target)

    # ---------- 3. settings ----------
    def settings(self):
        print("settings.json")
        shared = json.loads((CLAUDE_SRC / "settings.shared.json").read_text(encoding="utf-8"))
        dst = self.claude / "settings.json"
        current = json.loads(dst.read_text(encoding="utf-8")) if dst.exists() else {}
        merged = json.loads(json.dumps(current))
        for key, val in shared.items():
            if isinstance(val, dict) and isinstance(merged.get(key), dict):
                merged[key].update(val)
            else:
                merged[key] = val
        # Plugins of a marketplace this repo declares are owned by the repo: drop the ones
        # no longer listed in settings.shared.json (deleted or renamed plugins).
        owned = set(shared.get("extraKnownMarketplaces", {}))
        wanted = shared.get("enabledPlugins", {})
        enabled = merged.get("enabledPlugins")
        if owned and isinstance(enabled, dict):
            for pid in list(enabled):
                if pid.rpartition("@")[2] in owned and pid not in wanted:
                    self.log("remove", f"enabledPlugins.{pid} (not in settings.shared.json)")
                    del enabled[pid]
        if merged == current:
            self.log("ok", "shared keys already present")
            return
        changed = [k for k in shared if merged.get(k) != current.get(k)]
        self.log("write", f"merge keys: {', '.join(changed)}")
        if self.apply:
            if dst.exists():
                bk = self.backup_root / "settings.json"
                bk.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(dst, bk)
                self.log("backup", str(bk))
            dst.write_text(json.dumps(merged, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    # ---------- 4. VS Code extensions ----------
    def vscode(self):
        print("VS Code extensions")
        pkgs = sorted(VSCODE_SRC.glob("*/package.json")) if VSCODE_SRC.is_dir() else []
        if not pkgs:
            self.log("skip", "no vscode/<name>/package.json in repo")
            return
        if self.device == "wsl":
            self.log("skip", "WSL: install from the Windows side")
            return
        code = shutil.which("code")
        if not code:
            self.log("skip", "`code` not on PATH")
            return
        out = subprocess.run([code, "--list-extensions", "--show-versions"],
                             capture_output=True, text=True, encoding="utf-8", errors="replace")
        installed = {}
        for line in out.stdout.splitlines():
            ext_id, _, ver = line.strip().partition("@")
            installed[ext_id.lower()] = ver
        for pkg_file in pkgs:
            pkg = json.loads(pkg_file.read_text(encoding="utf-8"))
            ext_id = f"{pkg['publisher']}.{pkg['name']}"
            want, have = pkg["version"], installed.get(ext_id.lower())
            if have and version_key(have) >= version_key(want):
                self.log("ok", f"{ext_id} {have} installed")
                continue
            self.log("install", f"{ext_id} {have or '(none)'} -> {want}")
            if not self.apply:
                continue
            build = subprocess.run([sys.executable, "-I", str(pkg_file.parent / "build_vsix.py")],
                                   capture_output=True, text=True, encoding="utf-8", errors="replace")
            vsix = build.stdout.strip().splitlines()[-1] if build.returncode == 0 and build.stdout.strip() else ""
            if not vsix:
                self.log("ERROR", f"{ext_id}: build failed: {build.stderr.strip()}")
                self.problems += 1
                continue
            res = subprocess.run([code, "--install-extension", vsix, "--force"],
                                 capture_output=True, text=True, encoding="utf-8", errors="replace")
            if res.returncode != 0:
                self.log("ERROR", f"{ext_id}: install failed: {res.stderr.strip()}")
                self.problems += 1
            else:
                self.log("done", f"{ext_id} {want}; run 'Developer: Reload Window' in VS Code")


def version_key(v):
    return tuple(int(x) if x.isdigit() else 0 for x in re.split(r"[.\-+]", v))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--apply", action="store_true", help="write changes (default: dry-run)")
    ap.add_argument("--device", help="key in memory-map.json (default: windows / wsl / platform)")
    ap.add_argument("--claude-home", type=Path, default=Path.home() / ".claude")
    ap.add_argument("--skip", action="append", default=[], choices=["claude-md", "memory", "settings", "vscode"])
    args = ap.parse_args()
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")

    s = Setup(args.claude_home, args.device or default_device(), args.apply)
    print(f"Repo        : {REPO}")
    print(f"Claude home : {s.claude}")
    print(f"Device      : {s.device}")
    print(f"Mode        : {'APPLY' if args.apply else 'DRY-RUN'}\n")
    if "claude-md" not in args.skip:
        s.claude_md()
    if "memory" not in args.skip:
        s.memory()
    if "settings" not in args.skip:
        s.settings()
    if "vscode" not in args.skip:
        s.vscode()
    if not args.apply:
        print("\nDry-run only. Re-run with --apply to write.")
    if s.problems:
        print(f"\n{s.problems} problem(s) need your decision; see CONFLICT lines.")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
