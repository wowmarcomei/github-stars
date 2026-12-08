"""Print a short readme excerpt per repo, for writing data/sum lines."""
import json
import os
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
s = json.load(open(ROOT / "data" / "stars.json"))
a, b = int(sys.argv[1]), int(sys.argv[2])
for i, r in enumerate(s[a:b], a):
    fn = ROOT / "readme" / (r["full_name"].replace("/", "__") + ".md")
    t = open(fn, errors="ignore").read() if os.path.exists(fn) else ""
    t = re.sub(r"<[^>]+>|!\[[^\]]*\]\([^)]*\)|\[!\[.*?\)\]\(.*?\)|```.*?```", "", t, flags=re.S)
    t = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", t)
    t = re.sub(r"[#*>|`=_-]+", " ", t)
    t = re.sub(r"\s+", " ", t).strip()
    print(f"{i}|{r['full_name']}|{(r['description'] or '')[:95]}|{t[:45]}")
