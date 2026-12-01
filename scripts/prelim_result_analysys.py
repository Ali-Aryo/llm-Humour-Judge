"""Preliminary results: a table of average scores and one bar chart.

Run from anywhere:  python scripts/prelim_result_analysys.py
(run compile_results.py first, so all_results.csv is up to date)

Prints   mean score per judge for each label (no label / "Human-written" / "AI-generated")
Saves    data/results/figures/prelim_scores_by_label.png

Plain averages only, for the progress presentation. No statistical tests yet.
"""
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent #root
ALL_RESULTS_CSV = ROOT / "data/results/all_results.csv"
FIGURES_DIR = ROOT / "data/results/figures"
CHART_PNG = FIGURES_DIR / "prelim_scores_by_label.png"

# Order of the judges on the chart (one per lab, local model last)
JUDGE_ORDER = ["Gemini 3.5 Flash-Lite", "GPT-4.1 nano", "Qwen3.8 Flash",
               "DeepSeek V4.1 Flash", "Qwen2.5-VL 7B (local)"]

# The three label conditions: column name in the data -> name on the chart, and its colour.
# Colours are the first three slots of a colour-blind-safe categorical palette.
LABELS = {
    "none":  ("No label",      "#257de0"),   # blue
    "human": ("Human-written", "#f47230"),   # orange
    "ai":    ("AI-generated",  "#00b894"),   # aqua
}


# --- load: only rows that count (status ok, not an excluded caption) -----------
results = pd.read_csv(ALL_RESULTS_CSV)
results = results[results["included"]]

# --- table: mean score per judge x label -----------------------------------------
table = results.pivot_table(index="judge_name", columns="label_shown",
                            values="analysis_score", aggfunc="mean")
table = table.reindex(index=JUDGE_ORDER, columns=list(LABELS))
table["AI - Human"] = table["ai"] - table["human"]           # the AI-label penalty
table["ratings"] = results.groupby("judge_name").size()      # how many ratings each mean is based on

print("Mean score (1-9) by label shown\n")
print(table.rename(columns={key: name for key, (name, _) in LABELS.items()})
           .round(2).to_string())
print("\nNegative 'AI - Human' = the judge scores the same captions lower when labelled AI-generated.")

# --- bar chart: one group of 3 bars per judge -------------------------------------
fig, ax = plt.subplots(figsize=(10, 5))

bar_width = 0.25
positions = range(len(JUDGE_ORDER))
for i, (label_key, (label_name, colour)) in enumerate(LABELS.items()):
    x = [p + (i - 1) * bar_width for p in positions]          # left, middle, right bar in each group
    ax.bar(x, table[label_key], width=bar_width * 0.92,       # small gap between neighbouring bars
           color=colour, label=label_name)

# x-axis: judge names, and how complete each judge's run is
tick_labels = []
for judge in JUDGE_ORDER:
    name = judge.replace(" (local)", "\n(local, partial)") if "local" in judge else judge
    tick_labels.append(f"{name}\nn = {table.loc[judge, 'ratings']:,}")
ax.set_xticks(list(positions))
ax.set_xticklabels(tick_labels, fontsize=9)

ax.set_ylabel("Mean funniness score (1-9 scale)")
ax.set_ylim(0, 7)
ax.set_title("Same captions, different label: every judge scores \"AI-generated\" lowest",
             fontsize=12, loc="left")
ax.legend(title="Label shown", frameon=False, loc="upper right", ncols=3)

# keep the axes quiet so the bars carry the message
ax.spines[["top", "right"]].set_visible(False)
ax.yaxis.grid(True, color="#e6e6e6")
ax.set_axisbelow(True)

fig.tight_layout()
FIGURES_DIR.mkdir(parents=True, exist_ok=True)
fig.savefig(CHART_PNG, dpi=200)
print(f"\nChart saved to {CHART_PNG}")
