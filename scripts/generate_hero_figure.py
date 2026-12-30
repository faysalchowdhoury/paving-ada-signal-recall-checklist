#!/usr/bin/env python3
"""Render the gate-timeline hero figure (PNG 300 DPI and PDF) from the ruleset."""
from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import yaml
from matplotlib.lines import Line2D
from matplotlib.patches import FancyBboxPatch, Rectangle

ROOT = Path(__file__).resolve().parent.parent
WHITE, BAND, CRIMSON, BLUE, BLACK, GRAY = "#FFFFFF", "#F0F0EC", "#D62755", "#2A7DE1", "#000000", "#6E6E6E"
FOOTER = ("Grounded in public MUTCD / PROWAG / DOT specifications — "
          "reference workflow, not agency-specific SOP.")
STAGE_TITLES = {
    1: "Pre-Milling &\nController Backup",
    2: "Active Paving /\nUtility Coordination",
    3: "Sidewalk & ADA Ramp\nCompliance (PROWAG)",
    4: "Post-Construction\nVerification & Sign-Off",
}
W, H = 13.0, 7.3          # inches; data coordinates equal inches
LEFT, BAND_W, GAP = 0.25, 3.05, 0.1
AXIS_Y = 3.55


def band_x(stage: int) -> float:
    return LEFT + (stage - 1) * (BAND_W + GAP)


def build() -> plt.Figure:
    data = yaml.safe_load((ROOT / "templates" / "paving_ada_rules.yaml").read_text(encoding="utf-8"))
    plt.rcParams.update({"font.family": "serif", "font.serif": ["Times New Roman", "Georgia"],
                         "pdf.fonttype": 42})
    fig = plt.figure(figsize=(W, H), facecolor=WHITE)
    ax = fig.add_axes((0, 0, 1, 1))
    ax.set_xlim(0, W)
    ax.set_ylim(0, H)
    ax.axis("off")

    ax.text(LEFT, 7.0, "Paving, ADA Ramp and Signal-Detection Handover Gates",
            fontsize=19, fontweight="bold", va="center")

    hold_x: dict[str, float] = {}
    for stage in data["stages"]:
        n, x = stage["id"], band_x(stage["id"])
        ax.add_patch(Rectangle((x, 1.05), BAND_W, 5.6, color=BAND, lw=0, zorder=0))
        ax.text(x + BAND_W / 2, 6.55, f"STAGE {n}", fontsize=10, color=GRAY, ha="center", va="top")
        ax.text(x + BAND_W / 2, 6.3, STAGE_TITLES[n], fontsize=12.5, fontweight="bold",
                ha="center", va="top", linespacing=1.15)

        rules = [r for r in data["rules"] if r["stage"] == n]
        holds = [r for r in rules if r["type"] == "hold_point"]
        checks = [r for r in rules if r["type"] == "check"]
        for i, r in enumerate(holds):
            hx = x + BAND_W * (i + 0.5) / len(holds)
            hold_x[r["id"]] = hx
            ax.plot(hx, AXIS_Y, "D", ms=13, color=CRIMSON, mec=WHITE, mew=1.2, zorder=4)
            ax.text(hx, AXIS_Y - 0.22, r["id"].split("-")[1], fontsize=9, color=CRIMSON,
                    ha="center", va="top", fontweight="bold")
            ax.text(x + 0.14, 2.95 - i * 0.24, f"{r['id'].split('-')[1]}  {r['short']}",
                    fontsize=10.5, va="center")

        ax.text(x + 0.14, 2.05, f"{len(checks)} verification checks", fontsize=10.5,
                color=BLUE, va="center")
        for i in range(len(checks)):
            ax.plot(x + 0.22 + (i % 9) * 0.32, 1.7 - (i // 9) * 0.3, "o", ms=9, color=BLUE, zorder=4)

    ax.plot([LEFT, W - LEFT], [AXIS_Y, AXIS_Y], color=BLACK, lw=1.2, zorder=2)
    ax.annotate("", xy=(W - 0.08, AXIS_Y), xytext=(W - LEFT - 0.05, AXIS_Y),
                arrowprops={"arrowstyle": "-|>", "color": BLACK, "lw": 1.2})

    def callout(left: float, bottom: float, width: float, label: str, sub: str,
                targets: list[tuple[str, float]]) -> None:
        ax.add_patch(FancyBboxPatch((left, bottom), width, 0.6, boxstyle="round,pad=0,rounding_size=0.05",
                                    fc=WHITE, ec=CRIMSON, lw=1.6, zorder=5))
        ax.text(left + width / 2, bottom + (0.4 if sub else 0.3), label, fontsize=11, fontweight="bold",
                ha="center", va="center", zorder=6)
        ax.text(left + width / 2, bottom + 0.17, sub, fontsize=9, color=GRAY,
                ha="center", va="center", zorder=6)
        for rule_id, start_x in targets:
            ax.plot([start_x, hold_x[rule_id]], [bottom, AXIS_Y + 0.14], color=BLACK, lw=0.9, zorder=3)

    s1, s3 = band_x(1), band_x(3)
    callout(s1 + 0.08, 4.85, 2.2, "Backup Verified †", "timing + detector settings saved",
            [("S1-HP1", hold_x["S1-HP1"])])
    callout(s1 + 0.74, 4.0, 2.25, "Recall Active Before Milling †", "or temporary detection working",
            [("S1-HP2", hold_x["S1-HP2"])])
    callout(s3 + 0.2, 4.45, 2.65, "PROWAG Slope &\nDetectable Warning Check", "",
            [("S3-HP2", hold_x["S3-HP2"]), ("S3-HP3", hold_x["S3-HP3"])])

    handles = [
        Line2D([], [], marker="D", ls="", ms=10, color=CRIMSON, label="Hard hold point (HP)"),
        Line2D([], [], marker="o", ls="", ms=9, color=BLUE, label="Verification check"),
        Line2D([], [], color=BLACK, lw=1, label="Critical failure-prevention gate callout"),
    ]
    ax.legend(handles=handles, loc="center left", bbox_to_anchor=(LEFT - 0.06, 0.72),
              bbox_transform=ax.transData, ncol=3, frameon=False, fontsize=10.5)
    ax.text(W - LEFT, 0.72, "† Derived workflow gate: supported by cited text, not stated in it.",
            fontsize=10, ha="right", va="center")
    ax.text(W / 2, 0.25, FOOTER, fontsize=10, color=GRAY, ha="center", va="center")
    return fig


def main() -> None:
    assets = ROOT / "assets"
    assets.mkdir(exist_ok=True)
    fig = build()
    fig.savefig(assets / "hero_paving_ada_timeline.png", dpi=300, facecolor=WHITE)
    fig.savefig(assets / "hero_paving_ada_timeline.pdf", facecolor=WHITE,
                metadata={"CreationDate": None})
    plt.close(fig)


if __name__ == "__main__":
    main()
