"""Three figures for the chapter-style final report: workflow, architecture, later-year test.

Usage: python make_report_figs.py   (writes figs/r_workflow.png, r_architecture.png, r_later_years.png)
Later-year numbers are copied from research-notes.md ("The 2016-2025 test, corrected on 30 November").
"""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

HERE = os.path.dirname(os.path.abspath(__file__))
FIGS = os.path.join(HERE, "figs")
plt.rcParams["font.family"] = "serif"
plt.rcParams["font.serif"] = ["Georgia", "DejaVu Serif"]
RUST, TEAL, SAND, INK, GREY, CREAM = "#B8532B", "#1D5A63", "#D9C5A8", "#222222", "#8A8F98", "#F6F1E7"


def box(ax, x, y, w, h, fc, ec=None, r=0.06):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle=f"round,pad=0,rounding_size={r}", fc=fc, ec=ec or fc, lw=1.2))


def workflow():
    steps = [("1", "Ingest", "nb 01–03", "NOAA, NASS and\nCensus files into\nVolumes, then\nDelta tables"),
             ("2", "Clean and link", "nb 04–07", "Drop flagged rows;\nstation-years ≥ 90%\ncomplete; station\nwithin 30 km"),
             ("3", "Features\nand loss label", "nb 08–10", "Rain, heat days,\ndry spell; loss =\nyield < 85% of\ncounty trend"),
             ("4", "Score\ntriggers", "nb 11–12", "5 indices × 5 pay\nrates: hit, miss,\nfalse alarm;\neffect of distance"),
             ("5", "Price", "nb 13", "Burn cost plus\n25% loading;\nworst-year\npayout"),
             ("6", "Validate\nand publish", "nb 14–15", "8 views, 4-page\ndashboard, 46 of\n46 checks passed")]
    fig, ax = plt.subplots(figsize=(10, 3.7), dpi=300)
    ax.set_xlim(0, 10); ax.set_ylim(0, 3.7); ax.axis("off")
    w, gap = 1.4, 0.2
    for i, (n, name, nb, body) in enumerate(steps):
        x = 0.1 + i * (w + gap)
        box(ax, x, 1.0, w, 2.55, CREAM, SAND)
        ax.add_patch(plt.Circle((x + 0.25, 3.22), 0.17, fc=RUST, ec=RUST))
        ax.text(x + 0.25, 3.22, n, ha="center", va="center", color="white", fontsize=9, fontweight="bold")
        ax.text(x + 0.5, 3.22, nb, ha="left", va="center", color=TEAL, fontsize=7.5, family="monospace")
        ax.text(x + 0.12, 2.72, name, ha="left", va="center", color=INK, fontsize=8.8, fontweight="bold", linespacing=1.1)
        ax.text(x + 0.12, 1.9, body, ha="left", va="center", color=INK, fontsize=7.6, linespacing=1.25)
        if i < 5:
            ax.annotate("", xy=(x + w + gap - 0.02, 2.3), xytext=(x + w + 0.02, 2.3), arrowprops=dict(arrowstyle="->", color=GREY, lw=1.2))
    qs = [("Which trigger to sell?", "held-out miss rate by state"), ("At what price?", "premium per acre, worst-year payout"),
          ("Where not to sell?", "counties with no usable station nearby")]
    for i, (q, a) in enumerate(qs):
        x = 0.1 + i * 3.2
        box(ax, x, 0.1, 3.0, 0.7, "white", TEAL)
        ax.text(x + 0.12, 0.58, q, ha="left", va="center", fontsize=8.8, fontweight="bold", color=TEAL)
        ax.text(x + 0.12, 0.3, "answer: " + a, ha="left", va="center", fontsize=7.6, color=INK)
    fig.savefig(os.path.join(FIGS, "r_workflow.png"), bbox_inches="tight", facecolor="white")
    plt.close(fig)


def architecture():
    cols = [("SOURCES", ["AWS S3 public bucket\nnoaa-ghcn-pds (weather)", "USDA NASS Quick Stats\n(yields)", "US Census Gazetteer\n(county centres)"]),
            ("STORAGE", ["Unity Catalog,\nworkspace.default", "Volumes hold the\nraw files", "Delta tables hold\nevery layer"]),
            ("COMPUTE", ["PySpark and SQL\nnotebooks", "Serverless compute", "Databricks Job\nruns nb 06–15"]),
            ("SERVE", ["SQL warehouse\n(2X-Small)", "8 views named v_*", "AI/BI dashboard,\n4 pages"]),
            ("USERS", ["Insurer product head", "Farmer, through the\nPARIS page", "(offline HTML,\nno sign-in)"])]
    fig, ax = plt.subplots(figsize=(10, 4.3), dpi=300)
    ax.set_xlim(0, 10); ax.set_ylim(0, 4.3); ax.axis("off")
    w, gap = 1.65, 0.35
    for i, (head, items) in enumerate(cols):
        x = 0.1 + i * (w + gap)
        box(ax, x, 1.2, w, 2.95, CREAM, SAND)
        ax.text(x + 0.12, 3.9, head, ha="left", va="center", color=RUST, fontsize=9, fontweight="bold", family="monospace")
        for j, t in enumerate(items):
            ax.text(x + 0.12, 3.35 - j * 0.78, t, ha="left", va="center", color=INK, fontsize=7.8, linespacing=1.2)
        if i < 4:
            ax.annotate("", xy=(x + w + gap - 0.03, 2.7), xytext=(x + w + 0.03, 2.7), arrowprops=dict(arrowstyle="->", color=GREY, lw=1.3))
    box(ax, 0.1, 0.1, 4.9, 0.9, "white", TEAL)
    ax.text(0.25, 0.8, "Code and control", fontsize=8.8, fontweight="bold", color=TEAL, va="center")
    ax.text(0.25, 0.4, "GitHub repo: databricks/, notebooks_ipynb/, README.\nPython scripts on a laptop: dashboard builder, held-out test, PARIS export.", fontsize=7.4, va="center", linespacing=1.25)
    box(ax, 5.2, 0.1, 4.7, 0.9, "white", RUST)
    ax.text(5.35, 0.8, "Free Edition limits", fontsize=8.8, fontweight="bold", color=RUST, va="center")
    ax.text(5.35, 0.4, "Serverless only, one small SQL warehouse, daily quota,\nnon-commercial use: filter early, partition weather by year.", fontsize=7.4, va="center", linespacing=1.25)
    fig.savefig(os.path.join(FIGS, "r_architecture.png"), bbox_inches="tight", facecolor="white")
    plt.close(fig)


def later_years():
    # (state, missed, losses, our %, random %)
    d = [("Illinois", 6, 7, 86, 92), ("Indiana", 3, 3, 100, 95), ("Iowa", 10, 17, 59, 90), ("Minnesota", 10, 17, 59, 77), ("Nebraska", 6, 25, 24, 72)]
    fig, ax = plt.subplots(figsize=(7.2, 3.3), dpi=300)
    ys = list(range(len(d)))[::-1]
    for y, (st, m, n, ours, rnd) in zip(ys, d):
        ax.plot([ours, rnd], [y, y], color=SAND, lw=3, zorder=1)
        ax.scatter([rnd], [y], marker="|", s=420, color=GREY, linewidths=3, zorder=2)
        ax.scatter([ours], [y], s=90, color=RUST, zorder=3)
        ax.text(ours + 3 if ours > rnd else ours - 3, y, f"{ours}%", ha="left" if ours > rnd else "right", va="center", fontsize=8.5, color=RUST, fontweight="bold")
        ax.text(-3, y + 0.0, f"{st}\n{m} of {n} losses missed", ha="right", va="center", fontsize=8, color=INK, linespacing=1.15)
    ax.set_xlim(0, 112); ax.set_ylim(-0.6, len(d) - 0.4)
    ax.set_yticks([]); ax.set_xticks([0, 25, 50, 75, 100]); ax.set_xticklabels(["0%", "25%", "50%", "75%", "100%"], fontsize=8, color=GREY)
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.grid(axis="x", color="#E6E0D4", lw=0.8, zorder=0)
    ax.scatter([], [], s=70, color=RUST, label="Our corn trigger (thresholds from 2000–2015)")
    ax.scatter([], [], marker="|", s=200, color=GREY, linewidths=3, label="Random trigger, same pay rate")
    ax.legend(loc="lower center", bbox_to_anchor=(0.45, -0.32), ncol=2, frameon=False, fontsize=8)
    fig.subplots_adjust(left=0.27)
    fig.savefig(os.path.join(FIGS, "r_later_years.png"), bbox_inches="tight", facecolor="white")
    plt.close(fig)


if __name__ == "__main__":
    workflow(); architecture(); later_years()
    print("ok")
