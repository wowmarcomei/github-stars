#!/usr/bin/env python3
"""Refresh data/stars.json from wowmarcomei's public GitHub stars.

Existing repos keep their Chinese summary, category, and group.
Star counts, descriptions, languages, topics, and updated_at are refreshed.
Newly starred repos use the placeholder summary and category「其他」.
This script does not invent Chinese summaries.
Unstarred repos are removed.

  GITHUB_TOKEN=... python3 scripts/sync.py                 # always rewrite the file
  GITHUB_TOKEN=... python3 scripts/sync.py --check         # print the diff only
  GITHUB_TOKEN=... python3 scripts/sync.py --only-membership
      # rewrite only when the set of starred repos changed

A short response (under 500 repos) never overwrites data/stars.json.
"""
from __future__ import annotations

import argparse
import json
import os
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
STARS = ROOT / "data" / "stars.json"
# deploy.yml's smoke check expects at least this many public repos.
MIN_PUBLIC_STARS = 500
PLACEHOLDER_SUMMARY = "（新星标，待补充中文摘要）"


def fetch_starred(user: str, token: str) -> list[dict]:
    out: list[dict] = []
    page = 1
    while page <= 50:
        req = urllib.request.Request(
            f"https://api.github.com/users/{user}/starred?per_page=100&page={page}",
            headers={
                "Accept": "application/vnd.github+json",
                "User-Agent": "github-stars-sync",
                "X-GitHub-Api-Version": "2022-11-28",
                **({"Authorization": "Bearer " + token} if token else {}),
            },
        )
        try:
            with urllib.request.urlopen(req, timeout=60) as res:
                batch = json.load(res)
        except urllib.error.HTTPError as e:
            body = e.read().decode("utf-8", "replace")[:400]
            raise SystemExit(f"GitHub API {e.code}: {body}") from e
        if not batch:
            break
        out.extend(batch)
        page += 1
    return out


def merge_catalog(old: list[dict], fresh: list[dict]) -> list[dict]:
    prev = {r["full_name"]: r for r in old}
    merged: list[dict] = []
    for r in fresh:
        name = r["full_name"]
        row = {
            "full_name": name,
            "html_url": r.get("html_url") or f"https://github.com/{name}",
            "description": r.get("description"),
            "language": r.get("language"),
            "topics": r.get("topics") or [],
            "stargazers_count": r.get("stargazers_count") or 0,
            "updated_at": r.get("updated_at") or "",
        }
        if name in prev:
            p = prev[name]
            row["summary"] = p.get("summary") or ""
            row["category"] = p.get("category") or "其他"
            row["group"] = p.get("group") or "其他"
        else:
            row["summary"] = PLACEHOLDER_SUMMARY
            row["category"] = "其他"
            row["group"] = "其他"
        merged.append(row)
    return merged


def refuse_partial(fresh: list[dict]) -> None:
    if len(fresh) < MIN_PUBLIC_STARS:
        raise SystemExit(
            f"refusing to update catalog: GitHub returned {len(fresh)} public stars "
            f"(expected at least {MIN_PUBLIC_STARS}; a short response must not replace data/stars.json)"
        )


def main() -> None:
    ap = argparse.ArgumentParser(description="Sync GitHub stars into data/stars.json")
    ap.add_argument("--user", default="wowmarcomei")
    ap.add_argument("--check", action="store_true", help="print added/removed only")
    ap.add_argument(
        "--only-membership",
        action="store_true",
        help="write data/stars.json only when repos were starred or unstarred",
    )
    args = ap.parse_args()
    token = os.environ.get("GITHUB_TOKEN", "")
    old = json.loads(STARS.read_text())
    fresh = fetch_starred(args.user, token)
    merged = merge_catalog(old, fresh)
    old_names = {r["full_name"] for r in old}
    new_names = {r["full_name"] for r in merged}
    added = sorted(new_names - old_names)
    removed = sorted(old_names - new_names)
    print(f"{len(merged)} starred, +{len(added)} -{len(removed)}")
    if added:
        print("added", ", ".join(added))
    if removed:
        print("removed", ", ".join(removed))
    pending = [r["full_name"] for r in merged if str(r["summary"]).startswith("（新星标")]
    if pending:
        print("need summary", ", ".join(pending))
    if args.check:
        return
    if args.only_membership and not added and not removed:
        print("status=unchanged")
        return
    refuse_partial(fresh)
    STARS.write_text(json.dumps(merged, ensure_ascii=False, indent=1) + "\n")
    print("wrote", STARS)
    if args.only_membership:
        print("status=updated")


if __name__ == "__main__":
    main()
