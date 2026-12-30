#!/usr/bin/env python3
"""Download the cited public documents and confirm every anchor phrase appears in them.

Needs network access and pypdf. --record stores each download's SHA-256 in the manifest.
A changed hash means the publisher revised the file: re-review the affected rules.
"""
from __future__ import annotations

import argparse
import hashlib
import html
import json
import re
import sys
import unicodedata
import urllib.request
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
RULES = ROOT / "templates" / "paving_ada_rules.yaml"
MANIFEST = ROOT / "data" / "MANIFEST.json"


def normalize(text: str) -> str:
    text = unicodedata.normalize("NFKC", text).replace("\u00ad", "")
    return re.sub(r"\s+", " ", text).strip().lower()


def extract(path: Path) -> str:
    if path.suffix == ".pdf":
        from pypdf import PdfReader
        return " ".join(page.extract_text() or "" for page in PdfReader(path).pages)
    raw = path.read_text(encoding="utf-8", errors="replace")
    raw = re.sub(r"(?s)<(script|style).*?</\1>", "", raw)
    return html.unescape(re.sub(r"<[^>]+>", "", raw))


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--cache", type=Path, default=ROOT / ".source_cache")
    p.add_argument("--record", action="store_true")
    args = p.parse_args(argv)
    args.cache.mkdir(parents=True, exist_ok=True)
    data = yaml.safe_load(RULES.read_text(encoding="utf-8"))
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))

    texts, failed = {}, False
    for key, src in data["sources"].items():
        path = args.cache / (key + (".pdf" if src["url"].endswith(".pdf") else ".html"))
        if not path.exists():
            req = urllib.request.Request(src["url"], headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(req, timeout=300) as resp:
                path.write_bytes(resp.read())
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        recorded = manifest["sources"][key].get("sha256")
        if args.record:
            manifest["sources"][key]["sha256"] = digest
        elif recorded and recorded != digest:
            print(f"WARN {key}: file differs from the recorded SHA-256", file=sys.stderr)
        texts[key] = normalize(extract(path))

    total = found = 0
    for rule in data["rules"]:
        for cite in rule["cites"]:
            total += 1
            if normalize(cite["anchor"]) in texts[cite["source"]]:
                found += 1
            else:
                failed = True
                print(f"FAIL {rule['id']} {cite['source']}: {cite['anchor']!r}")
    print(f"anchors found: {found}/{total}")
    if args.record:
        MANIFEST.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8", newline="\n")
    return int(failed)


if __name__ == "__main__":
    raise SystemExit(main())
