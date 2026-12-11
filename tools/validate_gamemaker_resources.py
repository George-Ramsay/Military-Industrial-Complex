#!/usr/bin/env python3
"""Fail when a GameMaker .yy/.yyp resource path does not resolve on disk.

Agents run this headlessly to verify GameMaker resource references
without opening GameMaker Studio. Exit 1 lists every missing path.
"""
import json
import sys
from pathlib import Path

GMS_FOLDERS = {
    "sprites", "objects", "scripts", "rooms", "sounds", "fonts", "paths",
    "timelines", "shaders", "notes", "extensions", "datafiles", "tilesets",
    "options",
}
EXTENSIONS = (".yy", ".png", ".gml", ".txt", ".ogg", ".wav", ".mp3", ".json", ".csv", ".vert", ".frag", ".fsh", ".vsh")

root = Path(__file__).resolve().parent.parent
projects = sorted(root.rglob("*.yyp"))
missing = set()
total = 0

def walk(node):
    global total
    if isinstance(node, dict):
        for value in node.values():
            walk(value)
    elif isinstance(node, list):
        for value in node:
            walk(value)
    elif isinstance(node, str):
        candidate = node.replace("\\", "/")
        head = candidate.split("/", 1)[0]
        if head in GMS_FOLDERS and candidate.lower().endswith(EXTENSIONS):
            total += 1
            yield candidate

for project_file in projects:
    base = project_file.parent
    for yy in sorted(base.rglob("*.yy")) + [project_file]:
        try:
            data = json.loads(yy.read_text(encoding="utf-8-sig"))
        except (OSError, ValueError):
            continue
        for rel in walk(data):
            if not (base / rel).exists():
                missing.add(rel)

print(f"checked {total} GameMaker resource paths in {len(projects)} project(s) under {root}")
for rel in sorted(missing):
    print(f"MISSING {rel}")
sys.exit(1 if missing else 0)
