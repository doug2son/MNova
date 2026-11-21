#!/usr/bin/env python3
"""Package the XRSEO kit as a skill zip that can be uploaded to Claude.

Usage:
    python3 package_skill.py [--out ../../dist/xrseo-skill.zip]

The zip holds one folder, xrseo/, with SKILL.md at its top, plus scripts/,
references/ and assets/. Installed packages, caches and local test output are
left out.
"""
import argparse, os, re, zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
KIT = os.path.normpath(os.path.join(HERE, ".."))
SKIP_DIRS = {"node_modules", "__pycache__", ".git", "dist"}
SKIP_FILES = {"package-lock.json", ".gitignore", ".DS_Store", "Thumbs.db"}


def check_skill_md(path):
    text = open(path, encoding="utf-8").read()
    m = re.match(r"---\n(.*?)\n---\n", text, re.S)
    if not m:
        raise SystemExit("SKILL.md needs a front matter block (--- name/description ---) at the top.")
    fm = m.group(1)
    name = re.search(r"^name:\s*(\S+)", fm, re.M)
    desc = re.search(r"^description:\s*(.+)", fm, re.M)
    if not name or not desc:
        raise SystemExit("SKILL.md front matter needs both name: and description:.")
    if len(desc.group(1)) > 1024:
        raise SystemExit(f"SKILL.md description is {len(desc.group(1))} characters; keep it to 1024 or less.")
    return name.group(1)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=os.path.join(KIT, "..", "dist", "xrseo-skill.zip"))
    a = ap.parse_args()
    name = check_skill_md(os.path.join(KIT, "SKILL.md"))
    out = os.path.normpath(a.out)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    n = 0
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        for root, dirs, files in os.walk(KIT):
            dirs[:] = sorted(d for d in dirs if d not in SKIP_DIRS)
            for f in sorted(files):
                if f in SKIP_FILES or f.endswith(".pyc"):
                    continue
                full = os.path.join(root, f)
                if os.path.abspath(full) == os.path.abspath(out):
                    continue
                z.write(full, os.path.join(name, os.path.relpath(full, KIT)).replace(os.sep, "/"))
                n += 1
    print(f"{out} ({n} files, {os.path.getsize(out) // 1024} KB)")


if __name__ == "__main__":
    main()
