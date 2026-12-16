#!/usr/bin/env python3
"""Install Enhanced Convention into a project without overwriting local edits."""
import argparse
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills" / "enhanced-convention"
START = "<!-- enhanced-convention:start -->"
END = "<!-- enhanced-convention:end -->"
BLOCK = f"""{START}
## Enhanced Convention

Gitを使う開発作業では [Enhanced Convention](docs/enhanced-convention.md) を参照する。
既存の明示的なプロジェクト方針を優先し、導入時に設定欄を確認する。
ブランチ作成時にDescriptionへ目的・範囲・完了条件を明記し、大きな目的は分割する。
AI向けの適用手順は `.agents/skills/enhanced-convention/SKILL.md` にある。
{END}
"""


def plan(target):
    target = target.resolve()
    if not target.is_dir():
        raise ValueError("Target must be an existing project directory")
    files = {target / ".agents" / "skills" / "enhanced-convention" / p.relative_to(SKILL): p.read_bytes()
             for p in SKILL.rglob("*") if p.is_file()}
    files[target / "docs" / "enhanced-convention.md"] = (SKILL / "assets" / "convention.md").read_bytes()
    changes = {}
    for path, content in files.items():
        if not path.resolve().is_relative_to(target) or path.is_symlink():
            raise ValueError(f"Refusing path outside target or symlink: {path}")
        if path.exists():
            if not path.is_file() or path.read_bytes() != content:
                raise ValueError(f"Existing customized file; merge manually: {path}")
        else:
            changes[path] = content
    agents = target / "AGENTS.md"
    if agents.is_symlink() or not agents.resolve().is_relative_to(target):
        raise ValueError("Refusing symlinked AGENTS.md")
    raw = agents.read_bytes() if agents.exists() else b""
    text = raw.decode("utf-8-sig")
    normalized = text.replace("\r\n", "\n")
    if START in text or END in text:
        if normalized.count(START) != 1 or normalized.count(END) != 1 or BLOCK.rstrip() not in normalized:
            raise ValueError("Existing Enhanced Convention block was modified; merge manually")
    else:
        separator = b"\n\n" if raw else b""
        changes[agents] = raw + separator + BLOCK.encode("utf-8")
    return changes


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project", required=True, type=Path)
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()
    try:
        changes = plan(args.project)
        for path, content in changes.items():
            print(f"{'Would write' if args.dry_run else 'Write'}: {path}")
            if not args.dry_run:
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(content)
        print("No changes needed." if not changes else "Review docs/enhanced-convention.md project settings before adoption.")
        return 0
    except (ValueError, OSError, UnicodeError) as exc:
        print(f"Installation stopped: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
