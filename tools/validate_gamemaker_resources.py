#!/usr/bin/env python3
"""Fail when a GameMaker .yy/.yyp resource path does not resolve on disk.

GameMaker writes lenient JSON (trailing commas), so this scanner uses a
regex over file text instead of a strict JSON parser. Folder entries
(folders/...) are virtual metadata inside the .yyp and are skipped.
Agents run it headlessly without opening GameMaker Studio.
Exit 1 lists missing paths.
"""
import re
import sys
from pathlib import Path

root = Path(__file__).resolve().parent.parent
projects = sorted(root.rglob("*.yyp"))
pattern = re.compile(
    r'"((?!folders/)(?:sprites|objects|scripts|rooms|sounds|fonts|paths|timelines|shaders|notes|extensions|datafiles|tilesets|options)/[^"]+)"'
)
extensions = (".yy", ".png", ".gml", ".txt", ".ogg", ".wav", ".mp3", ".json", ".csv", ".vert", ".frag", ".fsh", ".vsh")
missing = set()
total = 0

for project_file in projects:
    base = project_file.parent
    files = [p for p in sorted(base.rglob("*.yy")) if ".old." not in p.name] + [project_file]
    for path in files:
        try:
            text = path.read_text(encoding="utf-8-sig", errors="ignore")
        except OSError:
            continue
        for rel in pattern.findall(text):
            if not rel.lower().endswith(extensions):
                continue
            total += 1
            if not (base / rel).exists():
                missing.add(rel)

print(f"checked {total} GameMaker resource paths in {len(projects)} project(s) under {root}")
for rel in sorted(missing):
    print(f"MISSING {rel}")
sys.exit(1 if missing else 0)
