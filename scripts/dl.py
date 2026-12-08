"""Download READMEs into readme/ (gitignored) so scripts/dig.py can excerpt them."""
import json
import os
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
s = json.load(open(ROOT / "data" / "stars.json"))
readme = ROOT / "readme"
readme.mkdir(exist_ok=True)


def get(r):
    fn = readme / (r["full_name"].replace("/", "__") + ".md")
    if os.path.exists(fn):
        return 1
    for n in [
        "README.md",
        "readme.md",
        "Readme.md",
        "README.rst",
        "README",
        "README_EN.md",
        "README.en.md",
        "README_CN.md",
        "README.zh-CN.md",
    ]:
        try:
            t = urllib.request.urlopen(
                f"https://raw.githubusercontent.com/{r['full_name']}/HEAD/{n}", timeout=20
            ).read()
            open(fn, "wb").write(t)
            return 1
        except Exception:
            pass
    return 0


with ThreadPoolExecutor(24) as ex:
    res = list(ex.map(get, s))
print(sum(res), len(s))
