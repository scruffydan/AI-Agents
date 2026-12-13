#!/usr/bin/env python3
"""Add read_file rules for external Git configs to ~/.gemini/antigravity-cli/settings.json."""

import argparse
from datetime import datetime
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile


def external_git_files(home: Path) -> list[Path]:
    default = home.resolve() / ".gitconfig"
    env = {**os.environ, "HOME": str(home), "GIT_CONFIG_NOSYSTEM": "1"}
    paths: list[Path] = []

    def git_config(*args: str) -> list[str]:
        # Keep the caller's repository context for includeIf. Filter by scope below.
        result = subprocess.run(
            ["git", "config", "--includes", "--show-scope", "--null", *args],
            env=env, capture_output=True,
        )
        if result.returncode == 1 and "--get-all" in args and not result.stderr:
            return []  # Optional key is unset.
        if result.returncode:
            raise ValueError(f"git config {' '.join(args)} failed (exit {result.returncode}). "
                             "Check your Git configuration before retrying.")
        return os.fsdecode(result.stdout).split("\0")[:-1]

    parts = git_config("--list", "--show-origin", "--name-only")
    for scope, origin in zip(parts[::3], parts[1::3]):
        if scope == "global" and origin.startswith("file:"):
            paths.append(Path(origin.removeprefix("file:")).expanduser().resolve())

    for key in ("core.excludesfile", "core.attributesfile"):
        parts = git_config("--path", "--get-all", key)
        for scope, raw in zip(parts[::2], parts[1::2]):
            if scope == "global" and raw:
                paths.append(Path(raw).expanduser().resolve())

    xdg_raw = os.environ.get("XDG_CONFIG_HOME", "")
    xdg_git = (Path(xdg_raw) if xdg_raw.startswith("/") else home / ".config") / "git"
    for name in ("ignore", "attributes"):
        if (xdg_git / name).exists():
            paths.append((xdg_git / name).resolve())

    return [p for p in dict.fromkeys(paths) if p != default]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("-y", "--yes", action="store_true",
                        help="Update existing settings without prompting (backs up first).")
    args = parser.parse_args()
    home = Path.home()
    rules = [f"read_file({p.as_posix()})" for p in external_git_files(home)]
    if not rules:
        print("No external Git config files detected; nothing to add.")
        return 0

    dest = home / ".gemini/antigravity-cli/settings.json"
    if dest.is_symlink():
        raise ValueError(f"Refusing to update symlink: {dest}")
    if dest.exists() and not dest.is_file():
        raise ValueError(f"Not a regular file: {dest}")
    original = dest.read_bytes() if dest.exists() else None
    data = json.loads(original) if original is not None else {}
    allow = data.setdefault("permissions", {}).setdefault("allow", [])
    added = [r for r in rules if r not in allow]
    if not added:
        dest.chmod(0o600)
        print(f"Unchanged: {dest}")
        return 0

    if original is not None:
        if not args.yes:
            try:
                answer = input(f"Add Git read permissions to {dest} (backup first)? [y/N]: ")
            except EOFError:
                print("Aborted: no confirmation received.")
                return 1
            if answer.strip().lower() not in {"y", "yes"}:
                print("Aborted.")
                return 0
            if dest.is_symlink() or dest.read_bytes() != original:
                raise ValueError("Settings changed during confirmation. Run setup again.")
        backups = home / ".ai-agents-backups"
        backups.mkdir(exist_ok=True)
        prefix = datetime.now().strftime("antigravity-%Y%m%d-%H%M%S-")
        backup = Path(tempfile.mkdtemp(dir=backups, prefix=prefix)) / dest.name
        backup.write_bytes(original)
        print(f"Backed up: {dest} -> {backup}")

    allow.extend(added)
    dest.parent.mkdir(parents=True, exist_ok=True)
    # Finish writing privately before replacing the active settings.
    with tempfile.TemporaryDirectory(dir=dest.parent) as staging:
        pending = Path(staging) / dest.name
        pending.write_text(json.dumps(data, indent=2) + "\n")
        pending.replace(dest)
    print(f"Updated: {dest}")
    for rule in added:
        print(f"  + {rule}")
    return 0


if __name__ == "__main__":
    os.umask(0o077)
    try:
        raise SystemExit(main())
    except (OSError, ValueError) as exc:
        sys.exit(f"Antigravity setup failed: {exc}")
