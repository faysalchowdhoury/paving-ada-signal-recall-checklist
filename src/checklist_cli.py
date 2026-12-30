#!/usr/bin/env python3
"""Generate field-ready handover checklists from templates/paving_ada_rules.yaml."""
from __future__ import annotations

import argparse
import csv
import io
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
RULES = ROOT / "templates" / "paving_ada_rules.yaml"

BASIS_LABEL = {
    "standard": "Standard",
    "spec": "GDOT spec",
    "guidance": "Guidance",
    "practice": "Derived practice",
}
DISCLAIMER = (
    "Grounded in public MUTCD / PROWAG / DOT specifications - reference workflow, "
    "not agency-specific SOP. The contract documents and the engineer of record govern."
)


def load_rules(path: Path = RULES) -> dict:
    return yaml.safe_load(path.read_text(encoding="utf-8"))


def select(data: dict, scopes: list[str]) -> list[dict]:
    """Rules that apply to any requested scope, ordered by stage, hold points first."""
    unknown = sorted(set(scopes) - set(data["scopes"]))
    if unknown:
        raise ValueError(f"unknown scope(s): {', '.join(unknown)}")
    picked = [r for r in data["rules"] if set(r["scopes"]) & set(scopes)]
    return sorted(picked, key=lambda r: (r["stage"], r["type"] != "hold_point"))


def citation(data: dict, cite: dict) -> str:
    src = data["sources"][cite["source"]]
    short = {"MUTCD": "MUTCD", "Publi": "PROWAG", "Stand": "GDOT 2021", "Suppl": "GDOT Supp. 2024"}
    return f"{short[src['title'][:5]]} {cite['ref']}"


def to_markdown(data: dict, scopes: list[str], project: str = "") -> str:
    rules = select(data, scopes)
    names = ", ".join(data["scopes"][s] for s in scopes)
    out = [
        "# Paving / ADA / Signal Handover Checklist",
        "",
        f"**Scope:** {names}  ",
        f"**Project / intersection:** {project or '______________________'}  ",
        "**Inspector:** ______________________  **Date:** ______________",
        "",
        f"> {DISCLAIMER}",
        "",
    ]
    for stage in data["stages"]:
        rows = [r for r in rules if r["stage"] == stage["id"]]
        if not rows:
            continue
        out += [f"## Stage {stage['id']}: {stage['name']}", ""]
        for r in rows:
            kind = "HOLD POINT" if r["type"] == "hold_point" else "Check"
            gate = f" - {r['gate']}" if r.get("gate") else ""
            cites = "; ".join(citation(data, c) for c in r["cites"])
            out += [
                f"- [ ] **{r['id']} {kind}{gate}:** {r['text']}",
                f"  - Basis: {BASIS_LABEL[r['basis']]} | {cites}",
                f"  - Record ({r['record']}): ______________________",
            ]
            if r["type"] == "hold_point":
                out.append("  - Released by: ______________  Date/time: ______________")
        out.append("")
    return "\n".join(out)


def _safe(value: str) -> str:
    """Stop spreadsheet programs from reading user text as a formula."""
    return "'" + value if value.startswith(("=", "+", "-", "@")) else value


def to_csv(data: dict, scopes: list[str], project: str = "") -> str:
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(["project", "stage", "stage_name", "id", "type", "gate", "item", "basis",
                "citations", "record_required", "result", "initials", "datetime"])
    stages = {s["id"]: s["name"] for s in data["stages"]}
    for r in select(data, scopes):
        w.writerow([_safe(project), r["stage"], stages[r["stage"]], r["id"], r["type"],
                    r.get("gate", ""), r["text"], BASIS_LABEL[r["basis"]],
                    "; ".join(citation(data, c) for c in r["cites"]), r["record"], "", "", ""])
    return buf.getvalue()


def main(argv: list[str] | None = None) -> int:
    data = load_rules()
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--scope", action="append", choices=list(data["scopes"]),
                   help="project scope; repeat to combine")
    p.add_argument("--format", choices=["md", "csv"], default="md")
    p.add_argument("--project", default="", help="project or intersection label")
    p.add_argument("--out", type=Path, help="output file (default: stdout)")
    p.add_argument("--list-scopes", action="store_true")
    args = p.parse_args(argv)

    if args.list_scopes:
        for key, name in data["scopes"].items():
            print(f"{key:22} {name} ({len(select(data, [key]))} items)")
        return 0
    if not args.scope:
        p.error("at least one --scope is required (see --list-scopes)")

    render = to_markdown if args.format == "md" else to_csv
    text = render(data, list(dict.fromkeys(args.scope)), args.project)
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(text, encoding="utf-8", newline="\n")
        print(f"wrote {args.out}", file=sys.stderr)
    else:
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stdout.write(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
