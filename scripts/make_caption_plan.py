"""Write data/data_archives/caption_plan.csv: how many AI captions each generator writes per cartoon.

Each cartoon gets as many AI captions as it has human captions, split 50/50 between
Gemini and the local model. For odd counts the extra caption goes to whichever
generator is behind on the running total (Gemini on a tie), so totals come out equal.

Run once from anywhere:  python scripts/make_caption_plan.py
Both caption scripts read this file, so they always agree on the split.
"""
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent #root
HUMAN_CSV = ROOT / "data/benchmark/benchmark_human.csv"
PLAN_CSV = ROOT / "data/data_archives/caption_plan.csv"

human = pd.read_csv(HUMAN_CSV)

rows = []
gemini_total = local_total = 0
for contest, n in human.groupby("contest").size().items():
    extra = n % 2 if gemini_total <= local_total else 0
    n_gemini = n // 2 + extra
    n_local = n - n_gemini
    gemini_total += n_gemini
    local_total += n_local
    rows.append({"contest": contest, "image_path": f"data/cartoons/{contest}.jpg",
                 "n_human": n, "n_gemini": n_gemini, "n_local": n_local})

plan = pd.DataFrame(rows)
plan.to_csv(PLAN_CSV, index=False)
print(f"{len(plan)} cartoons | human {plan['n_human'].sum()} | "
      f"gemini {plan['n_gemini'].sum()} | local {plan['n_local'].sum()}  ->  {PLAN_CSV}")
