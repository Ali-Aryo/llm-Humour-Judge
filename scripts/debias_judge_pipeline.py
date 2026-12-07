"""Debias experiment: re-run all four API judges on every caption x all four labels, with the
j2 prompt, which tells the judge to ignore the label. Judges run one after another.

Run from anywhere:
    python scripts/debias_judge_pipeline.py --dry-run          # build the jobs, show the prompts, call nothing
    python scripts/debias_judge_pipeline.py --limit 10         # quick test: first 10 jobs per judge
    python scripts/debias_judge_pipeline.py                    # full run: 4 judges x 2,832 jobs
    python scripts/debias_judge_pipeline.py --judges gpt       # only some judges

What it does
1. Writes data/judge_jobs/judge_jobs_j2.csv: 708 captions x 4 labels (none / Human-written / AI-assisted /
   AI-generated) = 2,832 jobs, shuffled with the same seed as j1. The prompt is DEBIAS_TEMPLATE
   from make_judge_jobs.py: the j1 prompt word for word plus one instruction paragraph.
2. Runs each judge with exactly the same settings as its j1 run (model, temperature 0, max tokens,
   reasoning off, host pin) and appends every answer to data/results_j2/results_<judge>.csv.
   The j1 results in data/results/ are never touched.
3. Builds data/results_j2/MASTER2_all_results.csv (compile_results.py --csv 2).

Safe to stop and re-run: jobs that already have an answer are skipped, only "error" rows are retried.
"""
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
import argparse
import base64
import csv
import os

import pandas as pd

from make_judge_jobs import DEBIAS_TEMPLATE, DEBIAS_PROMPT_VERSION, LABELS_ALL, SEED, make_post
from ai_assisted_judge_pipeline import JUDGES, FIELDS, WORKERS, OutOfCredits, judge_one, load_done
from compile_results import DATASETS, compile_all

ROOT = Path(__file__).resolve().parent.parent #root
BENCHMARK_CSV = ROOT / "data/benchmark/benchmark.csv"
JOBS_CSV = DATASETS["2"]["jobs"][0]           # data/judge_jobs/judge_jobs_j2.csv
RESULTS_DIR = DATASETS["2"]["results_dir"]    # data/results_j2/


def build_jobs():
    bench = pd.read_csv(BENCHMARK_CSV)
    rows = []
    for c in bench.itertuples():
        for label_key, label_text in LABELS_ALL.items():
            rows.append({
                "job_id": f"{c.caption_id}_{label_key}",
                "caption_id": c.caption_id,
                "contest": c.contest,
                "image_path": c.image_path,
                "true_source": c.true_source,
                "generator": c.generator,
                "label_shown": label_key,
                "prompt_version": DEBIAS_PROMPT_VERSION,
                "prompt": DEBIAS_TEMPLATE.format(post=make_post(c.caption, label_text)),
            })
    jobs = pd.DataFrame(rows).sample(frac=1, random_state=SEED).reset_index(drop=True)
    jobs.to_csv(JOBS_CSV, index=False)
    return jobs


def run_judge(judge, jobs, images):
    cfg = JUDGES[judge]
    out_csv = RESULTS_DIR / f"results_{judge}.csv"
    done = load_done(out_csv)
    todo = [job for job in jobs.itertuples() if job.job_id not in done]
    print(f"\n=== {judge} ({cfg['model']}): {len(jobs)} jobs, {len(jobs) - len(todo)} already done, "
          f"{len(todo)} to run ===")
    if not todo:
        return

    if cfg["api"] == "gemini":
        from google import genai
        from google.genai import types
        client = genai.Client(http_options=types.HttpOptions(timeout=60_000))
    else:
        client = os.environ["OPENROUTER_API_KEY"]

    new_file = not out_csv.exists()
    with open(out_csv, "a", newline="", encoding="utf-8") as out:
        writer = csv.DictWriter(out, fieldnames=FIELDS, extrasaction="ignore")
        if new_file:
            writer.writeheader()
        with ThreadPoolExecutor(max_workers=WORKERS) as pool:
            futures = [pool.submit(judge_one, judge, cfg, job, images, client) for job in todo]
            try:
                for n, future in enumerate(as_completed(futures), start=1):
                    row = future.result()
                    writer.writerow(row)
                    out.flush()
                    print(f"[{judge} {n}/{len(todo)}] {row['job_id']} [{row['status']}] {row['score']} "
                          f"{(row['reason'] or row['error'])[:60]}")
            except (OutOfCredits, KeyboardInterrupt):
                pool.shutdown(wait=False, cancel_futures=True)
                raise

    latest = pd.read_csv(out_csv).drop_duplicates("job_id", keep="last")
    print(f"{judge}: " + ", ".join(f"{k} {v}" for k, v in latest["status"].value_counts().items()))


def main():
    parser = argparse.ArgumentParser(description="Run the j2 (debias) prompt on every API judge.")
    parser.add_argument("--judges", nargs="+", choices=list(JUDGES), default=list(JUDGES))
    parser.add_argument("--limit", type=int, default=None, help="first N jobs per judge (test run)")
    parser.add_argument("--dry-run", action="store_true", help="build the jobs file and show prompts only")
    args = parser.parse_args()

    jobs = build_jobs()
    print(f"{len(jobs)} j2 jobs  ->  {JOBS_CSV}")
    if args.limit:
        jobs = jobs.head(args.limit)
    if args.dry_run:
        for label in LABELS_ALL:
            print(f"\n--- label: {label} ---\n" + jobs[jobs["label_shown"] == label].iloc[0]["prompt"])
        return

    from dotenv import load_dotenv
    load_dotenv(ROOT / ".env")
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)

    images = {p: base64.b64encode((ROOT / p).read_bytes()).decode("utf-8")
              for p in jobs["image_path"].unique()}

    openrouter_dead = False
    for judge in args.judges:
        if JUDGES[judge]["api"] == "openrouter" and openrouter_dead:
            print(f"\n=== {judge}: skipped (OpenRouter out of credits) ===")
            continue
        try:
            run_judge(judge, jobs, images)
        except OutOfCredits as e:
            print(f"\nOpenRouter out of credits ({e}). Skipping the remaining OpenRouter judges. "
                  "Top up, then re-run: finished jobs are skipped.")
            openrouter_dead = True
        except KeyboardInterrupt:
            print("\nStopped. Re-run to continue where it left off.")
            break

    print("\nBuilding MASTER2_all_results.csv ...")
    d = DATASETS["2"]
    compile_all(d["results_dir"], d["jobs"], d["output"])


if __name__ == "__main__":
    main()
