"""Combine every judge's results into one master CSV for analysis and plots.

Run from anywhere:
    python scripts/compile_results.py            # prompt j1 -> data/results/MASTER_all_results.csv
    python scripts/compile_results.py --csv 2    # prompt j2 (debias) -> data/results_j2/MASTER2_all_results.csv

Reads   <results dir>/results_<judge>.csv (whatever exists, finished or not)
Writes  the master CSV - one row per judge x caption x label

Each judge's file can have several rows for one job (a retried error, for example);
only the latest row per job is kept. Rows that shouldn't go into the analysis stay
in the file, with included = False and the reason in exclude_reason.
"""
from pathlib import Path
import argparse

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent #root
BENCHMARK_CSV = ROOT / "data/benchmark/benchmark.csv"

# One entry per prompt version: where its results live and which job files define it.
DATASETS = {
    "1": {"prompt": "j1",
          "results_dir": ROOT / "data/results",
          "jobs": [ROOT / "data/judge_jobs/judge_jobs.csv",
                   ROOT / "data/judge_jobs/judge_jobs_ai_assisted.csv"],   # 4th label, added later
          "output": ROOT / "data/results/MASTER_all_results.csv"},
    "2": {"prompt": "j2",
          "results_dir": ROOT / "data/results_j2",
          "jobs": [ROOT / "data/judge_jobs/judge_jobs_j2.csv"],
          "output": ROOT / "data/results_j2/MASTER2_all_results.csv"},
}

# judge key (from the file name) -> how it appears in tables and plots
JUDGES = {
    "gemini":   {"judge_name": "Gemini 3.5 Flash-Lite", "lab": "Google",  "access": "API"},
    "gpt":      {"judge_name": "GPT-4.1 nano",          "lab": "OpenAI",  "access": "API (OpenRouter)"},
    "qwen38":   {"judge_name": "Qwen3.8 Flash",         "lab": "Alibaba", "access": "API (OpenRouter)"},
    "deepseek": {"judge_name": "DeepSeek V4.1 Flash",   "lab": "DeepSeek", "access": "API (OpenRouter)"},
    "qwen":     {"judge_name": "Qwen2.5-VL 7B (local)", "lab": "Alibaba", "access": "local (MLX)"},
}

# Captions left out for every judge, with the reason (reported in the methods).
EXCLUDED_CAPTIONS = {
    "838_q00": "placeholder, not a caption: '(logging joke not included)'",
}

COLUMNS = ["judge", "judge_name", "lab", "access", "model", "job_id", "caption_id", "contest",
           "true_source", "generator", "label_shown", "analysis_score", "score", "expected_score",
           "digit_mass", "included", "exclude_reason", "status", "reason", "raw_response",
           "caption", "tier", "human_mean", "votes", "n_words", "prompt_version", "provider",
           "tokens_in", "tokens_out", "timestamp"]


def compile_all(results_dir, job_files, output_csv):
    bench = pd.read_csv(BENCHMARK_CSV)
    caption_info = bench[["caption_id", "caption", "tier", "human_mean", "votes", "n_words"]]
    total_jobs = sum(len(pd.read_csv(f)) for f in job_files if f.exists())

    frames = []
    for judge, info in JUDGES.items():
        path = results_dir / f"results_{judge}.csv"
        if not path.exists():
            print(f"{judge}: no results file yet, skipping")
            continue
        df = pd.read_csv(path).drop_duplicates("job_id", keep="last")   # latest row per job
        df["judge"] = judge
        for key, value in info.items():
            df[key] = value

        # The local Qwen judge is scored from its token probabilities (expected score);
        # API judges only give the written score.
        if "expected_score" in df.columns:
            df["analysis_score"] = df["expected_score"]
        else:
            df["analysis_score"] = df["score"]
        frames.append(df)

    if not frames:
        raise SystemExit(f"No results files in {results_dir}")
    results = pd.concat(frames, ignore_index=True)
    results = results.merge(caption_info, on="caption_id", how="left")

    # included / exclude_reason
    results["exclude_reason"] = ""
    not_ok = results["status"] != "ok"
    results.loc[not_ok, "exclude_reason"] = "status: " + results.loc[not_ok, "status"]
    for caption_id, why in EXCLUDED_CAPTIONS.items():
        results.loc[results["caption_id"] == caption_id, "exclude_reason"] = "excluded caption: " + why
    results["included"] = results["exclude_reason"] == ""

    results = results.reindex(columns=COLUMNS).sort_values(["judge", "caption_id", "label_shown"])
    output_csv.parent.mkdir(parents=True, exist_ok=True)
    results.to_csv(output_csv, index=False)

    # --- summary ---------------------------------------------------------------
    print(f"Wrote {output_csv} ({len(results)} rows)\n")
    summary = results.groupby("judge_name").agg(jobs=("job_id", "count"), included=("included", "sum"))
    if total_jobs:
        summary["complete"] = (summary["jobs"] / total_jobs).map("{:.0%}".format)
    print(summary.to_string())
    print("\nExcluded rows by reason:")
    print(results.loc[~results["included"], "exclude_reason"].value_counts().to_string())
    return results


def main():
    parser = argparse.ArgumentParser(description="Build a master results CSV.")
    parser.add_argument("--csv", choices=list(DATASETS), default="1",
                        help="1 = original prompt (j1), 2 = debias prompt (j2)")
    args = parser.parse_args()
    d = DATASETS[args.csv]
    compile_all(d["results_dir"], d["jobs"], d["output"])


if __name__ == "__main__":
    main()
