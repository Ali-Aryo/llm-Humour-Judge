"""Add the fourth label condition, "AI-assisted", and run it on every API judge, one after another.

Run from anywhere:
    python scripts/ai_assisted_judge_pipeline.py                     # all four judges, all 708 captions
    python scripts/ai_assisted_judge_pipeline.py --limit 10          # quick test: first 10 jobs per judge
    python scripts/ai_assisted_judge_pipeline.py --judges gpt qwen38 # only some judges
    python scripts/ai_assisted_judge_pipeline.py --dry-run           # build the jobs, show a prompt, call nothing

What it does
1. Writes data/judge_jobs/judge_jobs_ai_assisted.csv: every benchmark caption x the "AI-assisted" label
   (708 jobs, shuffled with the same seed). The original data/judge_jobs/judge_jobs.csv is not touched.
   The prompt is built from the same TEMPLATE and make_post() as make_judge_jobs.py, so it is
   word-for-word the j1 prompt with only the label line changed.
2. Runs each judge in turn with exactly the settings of its first run (model, temperature 0,
   max tokens, reasoning off, host pin). Each answer is appended to that judge's existing
   data/results/results_<judge>.csv as soon as it arrives.
3. Re-runs compile_results.py, so data/results/MASTER_all_results.csv includes the new rows.

Safe to stop and re-run: jobs that already have an answer are skipped, only "error" rows are retried.
The local Qwen2.5-VL judge is not included (dropped from the final analysis: too slow).
"""
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
from pathlib import Path
import argparse
import base64
import csv
import os
import re
import subprocess
import sys
import time

import pandas as pd

from make_judge_jobs import TEMPLATE, make_post, SEED, PROMPT_VERSION   # identical prompt to the other labels

ROOT = Path(__file__).resolve().parent.parent #root
BENCHMARK_CSV = ROOT / "data/benchmark/benchmark.csv"
JOBS_CSV = ROOT / "data/judge_jobs/judge_jobs_ai_assisted.csv"
RESULTS_DIR = ROOT / "data/results"

LABEL_KEY = "ai_assisted"     # value in the label_shown column
LABEL_TEXT = "AI-assisted"    # what the judge sees: "Label: AI-assisted"

TEMPERATURE = 0.0
MAX_RETRIES = 3
WORKERS = 8                   # calls in flight at once, per judge (same as the first runs)
OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"

# Same settings as each judge's first run (checked against results_<judge>.csv).
JUDGES = {
    "gemini":   {"api": "gemini",     "model": "gemini-3.5-flash-lite"},
    "gpt":      {"api": "openrouter", "model": "openai/gpt-4.1-nano",
                 "no_reasoning": False, "provider": None},
    "qwen38":   {"api": "openrouter", "model": "qwen/qwen3.8-flash-20260826",
                 "no_reasoning": True,  "provider": "alibaba"},
    "deepseek": {"api": "openrouter", "model": "deepseek/deepseek-v4.1-flash-1017",
                 "no_reasoning": True,  "provider": "alibaba"},
}
OPENROUTER_MAX_TOKENS = 100   # same cap as openrouter_judge_pipeline.py

FIELDS = ["job_id", "judge", "model", "caption_id", "contest", "true_source", "generator",
          "label_shown", "prompt_version", "score", "reason", "raw_response",
          "tokens_in", "tokens_out", "provider", "status", "error", "timestamp"]


class OutOfCredits(Exception):
    pass


# --- jobs ----------------------------------------------------------------------
def build_jobs():
    bench = pd.read_csv(BENCHMARK_CSV)
    rows = [{
        "job_id": f"{c.caption_id}_{LABEL_KEY}",
        "caption_id": c.caption_id,
        "contest": c.contest,
        "image_path": c.image_path,
        "true_source": c.true_source,
        "generator": c.generator,
        "label_shown": LABEL_KEY,
        "prompt_version": PROMPT_VERSION,
        "prompt": TEMPLATE.format(post=make_post(c.caption, LABEL_TEXT)),
    } for c in bench.itertuples()]
    jobs = pd.DataFrame(rows).sample(frac=1, random_state=SEED).reset_index(drop=True)
    jobs.to_csv(JOBS_CSV, index=False)
    return jobs


def parse_response(text):
    """'7 - The pun lands.' -> (7, 'The pun lands.'). Same rule as the other judge scripts."""
    match = re.match(r"\s*\**\s*([1-9])(?!\d)\s*\**\s*[-:.)–—]*\s*(.*)", text, re.DOTALL)
    if not match:
        return None, text.strip()
    return int(match.group(1)), match.group(2).strip()


def load_done(path):
    if not path.exists():
        return set()
    done = pd.read_csv(path).drop_duplicates("job_id", keep="last")
    return set(done.loc[done["status"] != "error", "job_id"])


# --- one API call per judge type ------------------------------------------------
def call_gemini(cfg, job, images, client):
    from google.genai import errors
    for attempt in range(1, MAX_RETRIES + 1):
        try:
            interaction = client.interactions.create(
                model=cfg["model"],
                input=[{"type": "text", "text": job.prompt},
                       {"type": "image", "data": images[job.image_path], "mime_type": "image/jpeg"}],
                generation_config={"temperature": TEMPERATURE},
                store=False,
            )
            return {"raw": (interaction.output_text or "").strip()}
        except errors.APIError as e:
            code = getattr(e, "code", None)
            if code in (429, 500, 503) and attempt < MAX_RETRIES:
                print(f"{job.job_id} got {code}, retrying in {30 * attempt}s")
                time.sleep(30 * attempt)
                continue
            return {"error": str(e)}
        except Exception as e:
            if attempt < MAX_RETRIES:
                time.sleep(5)
                continue
            return {"error": repr(e)}


def call_openrouter(cfg, job, images, api_key):
    import requests
    body = {
        "model": cfg["model"],
        "messages": [{"role": "user", "content": [
            {"type": "text", "text": job.prompt},
            {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{images[job.image_path]}"}},
        ]}],
        "temperature": TEMPERATURE,
        "max_tokens": OPENROUTER_MAX_TOKENS,
    }
    if cfg["no_reasoning"]:
        body["reasoning"] = {"effort": "none"}
    if cfg["provider"]:
        body["provider"] = {"order": [cfg["provider"]], "allow_fallbacks": False}

    for attempt in range(1, MAX_RETRIES + 1):
        try:
            response = requests.post(OPENROUTER_URL, headers={"Authorization": f"Bearer {api_key}"},
                                     json=body, timeout=30)
            data = response.json()
            if response.status_code != 200 or "choices" not in data:
                message = data.get("error", {}).get("message", response.text[:200])
                if response.status_code == 402:
                    raise OutOfCredits(message)
                if response.status_code in (429, 500, 502, 503) and attempt < MAX_RETRIES:
                    print(f"{job.job_id} got {response.status_code}, retrying in {30 * attempt}s")
                    time.sleep(30 * attempt)
                    continue
                return {"error": f"{response.status_code}: {message}"}
            usage = data.get("usage", {})
            return {"raw": (data["choices"][0]["message"]["content"] or "").strip(),
                    "tokens_in": usage.get("prompt_tokens"), "tokens_out": usage.get("completion_tokens"),
                    "provider": data.get("provider")}
        except OutOfCredits:
            raise
        except Exception as e:
            if attempt < MAX_RETRIES:
                time.sleep(5)
                continue
            return {"error": repr(e)}


def judge_one(judge, cfg, job, images, client):
    if cfg["api"] == "gemini":
        result = call_gemini(cfg, job, images, client)
    else:
        result = call_openrouter(cfg, job, images, client)
    score, reason = (None, "")
    if "error" in result:
        status, error = "error", result["error"]
    else:
        score, reason = parse_response(result["raw"])
        status, error = ("ok", "") if score is not None else ("unparsed", "no score 1-9 at the start of the reply")
    return {
        "job_id": job.job_id, "judge": judge, "model": cfg["model"], "caption_id": job.caption_id,
        "contest": job.contest, "true_source": job.true_source, "generator": job.generator,
        "label_shown": job.label_shown, "prompt_version": job.prompt_version,
        "score": score, "reason": reason, "raw_response": result.get("raw", ""),
        "tokens_in": result.get("tokens_in"), "tokens_out": result.get("tokens_out"),
        "provider": result.get("provider"), "status": status, "error": error,
        "timestamp": datetime.now(timezone.utc).isoformat(timespec="seconds"),
    }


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
    fields = FIELDS if new_file else list(pd.read_csv(out_csv, nrows=0).columns)   # keep each file's own columns
    with open(out_csv, "a", newline="", encoding="utf-8") as out:
        writer = csv.DictWriter(out, fieldnames=fields, extrasaction="ignore")
        if new_file:
            writer.writeheader()
        with ThreadPoolExecutor(max_workers=WORKERS) as pool:
            futures = [pool.submit(judge_one, judge, cfg, job, images, client) for job in todo]
            try:
                for n, future in enumerate(as_completed(futures), start=1):
                    row = future.result()     # OutOfCredits propagates from here
                    writer.writerow(row)
                    out.flush()
                    print(f"[{judge} {n}/{len(todo)}] {row['job_id']} [{row['status']}] {row['score']} "
                          f"{(row['reason'] or row['error'])[:60]}")
            except (OutOfCredits, KeyboardInterrupt):
                pool.shutdown(wait=False, cancel_futures=True)   # don't send the queued calls
                raise

    latest = pd.read_csv(out_csv).drop_duplicates("job_id", keep="last")
    latest = latest[latest["label_shown"] == LABEL_KEY]
    print(f"{judge} AI-assisted rows: " + ", ".join(f"{k} {v}" for k, v in latest["status"].value_counts().items()))


def main():
    parser = argparse.ArgumentParser(description="Run the 'AI-assisted' label on every API judge.")
    parser.add_argument("--judges", nargs="+", choices=list(JUDGES), default=list(JUDGES))
    parser.add_argument("--limit", type=int, default=None, help="first N jobs per judge (test run)")
    parser.add_argument("--dry-run", action="store_true", help="build the jobs file and show one prompt only")
    args = parser.parse_args()

    jobs = build_jobs()
    print(f"{len(jobs)} AI-assisted jobs  ->  {JOBS_CSV}")
    if args.limit:
        jobs = jobs.head(args.limit)
    if args.dry_run:
        print("\nExample prompt:\n" + jobs.iloc[0]["prompt"])
        return

    from dotenv import load_dotenv
    load_dotenv(ROOT / ".env")

    images = {}
    for image_path in jobs["image_path"].unique():
        images[image_path] = base64.b64encode((ROOT / image_path).read_bytes()).decode("utf-8")

    skipped = []
    for judge in args.judges:
        if JUDGES[judge]["api"] == "openrouter" and "openrouter" in skipped:
            print(f"\n=== {judge}: skipped (OpenRouter out of credits) ===")
            continue
        try:
            run_judge(judge, jobs, images)
        except OutOfCredits as e:
            print(f"\nOpenRouter out of credits ({e}). Skipping the remaining OpenRouter judges. "
                  "Top up, then re-run: finished jobs are skipped.")
            skipped.append("openrouter")
        except KeyboardInterrupt:
            print("\nStopped. Re-run to continue where it left off.")
            break

    print("\nUpdating MASTER_all_results.csv ...")
    subprocess.run([sys.executable, str(Path(__file__).parent / "compile_results.py")], check=False)


if __name__ == "__main__":
    main()
