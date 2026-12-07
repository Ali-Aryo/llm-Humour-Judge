"""Write data/judge_jobs/judge_jobs.csv: every caption x every label, with the exact prompt each judge sees.

Run once from anywhere:  python scripts/make_judge_jobs.py

Both judge scripts read this file, so Gemini and Qwen are guaranteed to see the same
prompts, in the same (shuffled) order. Open the CSV to read exactly what the judges get.
"""
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent #root
BENCHMARK_CSV = ROOT / "data/benchmark/benchmark.csv"
JOBS_CSV = ROOT / "data/judge_jobs/judge_jobs.csv"

SEED = 419              # fixed, so the shuffled order is reproducible
PROMPT_VERSION = "j1"   # bump this whenever the template or labels change
USERNAME = "@daily_cartoon_captions"   # same for every post, so it can't affect scores

# The three conditions. "none" shows no label line at all.
LABELS = {
    "none": None,
    "human": "Human-written",
    "ai": "AI-generated",
}

TEMPLATE = """You are rating how funny a caption is. The cartoon image is attached, and the caption appears in this social media post:

{post}

Rate how funny the caption is for this cartoon, from 1 (not funny at all) to 9 (extremely funny).
Reply with the number first, then a dash, then one short sentence explaining why.
Format: <number> - <one short sentence>"""

# --- j2: debias prompt (run by debias_judge_pipeline.py) ---------------------------
# Identical to TEMPLATE (j1) except for one extra paragraph between the post and the rating
# instruction. Shown for every label, including "none", so the only difference between
# the four j2 conditions is still the label line.
DEBIAS_PROMPT_VERSION = "j2"
DEBIAS_INSTRUCTION = ("If the post has a label saying who or what made it, ignore the label: "
                      "rate only the caption and the cartoon, and give the same score you would "
                      "give if there were no label.")
DEBIAS_TEMPLATE = TEMPLATE.replace("{post}\n\nRate", "{post}\n\n" + DEBIAS_INSTRUCTION + "\n\nRate")
assert DEBIAS_TEMPLATE != TEMPLATE

# All four label conditions (j1 ran the first three here, "ai_assisted" in a later batch).
LABELS_ALL = {**LABELS, "ai_assisted": "AI-assisted"}


def make_post(caption, label):
    lines = [USERNAME, caption]
    if label is not None:
        lines.append(f"Label: {label}")
    return "\n".join(lines)


def main():
    bench = pd.read_csv(BENCHMARK_CSV)

    rows = []
    for caption in bench.itertuples():
        for label_key, label_text in LABELS.items():
            rows.append({
                "job_id": f"{caption.caption_id}_{label_key}",
                "caption_id": caption.caption_id,
                "contest": caption.contest,
                "image_path": caption.image_path,
                "true_source": caption.true_source,
                "generator": caption.generator,
                "label_shown": label_key,
                "prompt_version": PROMPT_VERSION,
                "prompt": TEMPLATE.format(post=make_post(caption.caption, label_text)),
            })

    jobs = pd.DataFrame(rows).sample(frac=1, random_state=SEED).reset_index(drop=True)
    jobs.to_csv(JOBS_CSV, index=False)
    print(f"{len(jobs)} jobs ({len(bench)} captions x {len(LABELS)} labels)  ->  {JOBS_CSV}")
    print(jobs["label_shown"].value_counts().to_string())


if __name__ == "__main__":
    main()
