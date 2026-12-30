#!/usr/bin/env python3
"""Verify SHA-256 integrity of rule templates and print citation coverage.

Use --write after an intentional rule edit to regenerate data/MANIFEST.json.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from collections import Counter
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
MANIFEST = ROOT / "data" / "MANIFEST.json"
TEMPLATES = ["templates/paving_ada_rules.yaml"]


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def coverage(data: dict) -> dict:
    rules = data["rules"]
    cited = [r for r in rules if r.get("cites") and all(
        c.get("source") in data["sources"] and c.get("ref") and c.get("anchor") for c in r["cites"])]
    return {
        "rules": len(rules),
        "cited": len(cited),
        "uncited_ids": [r["id"] for r in rules if r not in cited],
        "hold_points": sum(r["type"] == "hold_point" for r in rules),
        "by_stage": dict(sorted(Counter(r["stage"] for r in rules).items())),
        "by_basis": dict(Counter(r["basis"] for r in rules)),
        "citations_by_source": dict(Counter(c["source"] for r in rules for c in r["cites"])),
    }


def write_manifest() -> None:
    old = json.loads(MANIFEST.read_text(encoding="utf-8")) if MANIFEST.exists() else {}
    old_sources = old.get("sources", {})
    data = yaml.safe_load((ROOT / TEMPLATES[0]).read_text(encoding="utf-8"))
    sources = {}
    for key, src in data["sources"].items():
        entry = {**src, "accessed": data["accessed"]}
        # Source hashes are recorded by verify_sources.py --record; keep them across rewrites.
        if old_sources.get(key, {}).get("url") == src["url"]:
            entry["sha256"] = old_sources[key].get("sha256")
        sources[key] = entry
    manifest = {
        "templates": {t: {"sha256": sha256(ROOT / t)} for t in TEMPLATES},
        "sources": sources,
    }
    MANIFEST.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8", newline="\n")


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write", action="store_true")
    args = p.parse_args(argv)
    if args.write:
        write_manifest()
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))

    failed = False
    for rel, meta in manifest["templates"].items():
        ok = (ROOT / rel).is_file() and sha256(ROOT / rel) == meta["sha256"]
        failed |= not ok
        print(f"{'OK  ' if ok else 'FAIL'} {rel}")
        if not ok:
            continue
        stats = coverage(yaml.safe_load((ROOT / rel).read_text(encoding="utf-8")))
        print(f"     citation coverage: {stats['cited']}/{stats['rules']} "
              f"({100 * stats['cited'] / stats['rules']:.0f}%)")
        print(f"     hold points:       {stats['hold_points']}")
        print(f"     items by stage:    {stats['by_stage']}")
        print(f"     items by basis:    {stats['by_basis']}")
        print(f"     citations/source:  {stats['citations_by_source']}")
        if stats["uncited_ids"]:
            failed = True
            print(f"FAIL uncited rules: {stats['uncited_ids']}")
    return int(failed)


if __name__ == "__main__":
    raise SystemExit(main())
