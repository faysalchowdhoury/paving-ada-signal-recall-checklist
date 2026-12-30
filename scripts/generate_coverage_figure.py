#!/usr/bin/env python3
"""Render the coverage figure: items by scope and stage, and evidence basis by stage."""
from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import yaml
from matplotlib.colors import LinearSegmentedColormap

ROOT = Path(__file__).resolve().parent.parent
BASES = [("spec", "GDOT spec", "#2A7DE1"), ("standard", "Standard", "#1B365D"),
         ("guidance", "Guidance", "#A9A9A0"), ("practice", "Derived practice", "#D62755")]


def main() -> None:
    data = yaml.safe_load((ROOT / "templates" / "paving_ada_rules.yaml").read_text(encoding="utf-8"))
    rules, scopes = data["rules"], list(data["scopes"])
    stages = [s["id"] for s in data["stages"]]
    plt.rcParams.update({"font.family": "serif", "font.serif": ["Times New Roman", "Georgia"],
                         "font.size": 11, "pdf.fonttype": 42})
    fig, (a, b) = plt.subplots(1, 2, figsize=(13, 4.4), facecolor="#FFFFFF",
                               gridspec_kw={"width_ratios": [1.15, 1]}, layout="constrained")

    grid = [[sum(r["stage"] == st and sc in r["scopes"] for r in rules) for st in stages]
            for sc in scopes]
    a.imshow(grid, aspect="auto", cmap=LinearSegmentedColormap.from_list("m", ["#F0F0EC", "#2A7DE1"]))
    top = max(map(max, grid))
    for i, row in enumerate(grid):
        for j, n in enumerate(row):
            a.text(j, i, str(n), ha="center", va="center",
                   color="#FFFFFF" if n > 0.6 * top else "#000000")
    a.set_xticks(range(len(stages)), [f"Stage {s}" for s in stages])
    a.set_yticks(range(len(scopes)), [data["scopes"][s] for s in scopes])
    a.tick_params(length=0)
    a.spines[:].set_visible(False)
    a.set_title("(a) Checklist items by project scope and stage", loc="left", fontweight="bold")

    bottom = [0] * len(stages)
    for key, label, color in BASES:
        counts = [sum(r["stage"] == st and r["basis"] == key for r in rules) for st in stages]
        b.bar([f"Stage {s}" for s in stages], counts, bottom=bottom, color=color,
              label=label, edgecolor="#FFFFFF", width=0.62)
        bottom = [x + y for x, y in zip(bottom, counts)]
    for i, n in enumerate(bottom):
        b.text(i, n + 0.2, str(n), ha="center", va="bottom")
    b.set_ylim(0, max(bottom) + 4)
    b.set_ylabel("Items")
    b.spines[["top", "right"]].set_visible(False)
    b.legend(frameon=False, ncol=4, loc="upper center", fontsize=9.5)
    b.set_title("(b) Evidence basis by stage", loc="left", fontweight="bold")

    out = ROOT / "assets" / "coverage_matrix"
    fig.savefig(f"{out}.png", dpi=300, facecolor="#FFFFFF")
    fig.savefig(f"{out}.pdf", facecolor="#FFFFFF", metadata={"CreationDate": None})
    plt.close(fig)


if __name__ == "__main__":
    main()
