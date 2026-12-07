from dotenv import load_dotenv
import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
import base64
import csv
import os
import re
import time
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd
import requests

# Any OpenRouter model, chosen on the command line. Examples:
#   python scripts/openrouter_judge_pipeline.py --model openai/gpt-4.1-nano --judge gpt
#   python scripts/openrouter_judge_pipeline.py --model qwen/qwen3.8-flash-20260826 --judge qwen38 --no-reasoning --limit 20
#   python scripts/openrouter_judge_pipeline.py --model deepseek/deepseek-v4.1-flash-1017 --judge deepseek --no-reasoning --provider alibaba
# Results go to data/results/results_<judge>.csv.
parser = argparse.ArgumentParser(description="Run one OpenRouter model as a humour judge.")
parser.add_argument("--model", default="openai/gpt-4.1-nano", help="OpenRouter model ID (use dated versions)")
parser.add_argument("--judge", default="gpt", help="short name, used in the results file name")
parser.add_argument("--no-reasoning", action="store_true",
                    help="turn reasoning off, for reasoning models (Qwen3.8, DeepSeek V4.1)")
parser.add_argument("--provider", default=None,
                    help="pin one host (slug from the model page, e.g. alibaba). Without it OpenRouter may "
                         "spread calls over many hosts running the same model")
parser.add_argument("--limit", type=int, default=None, help="test on the first N jobs (default: all 2,124)")
args = parser.parse_args()

MODEL = args.model
JUDGE = args.judge
ROOT = Path(__file__).resolve().parent.parent #root

JOBS_CSV = ROOT / "data/judge_jobs/judge_jobs.csv"   # made by make_judge_jobs.py (same prompts as the other judges)
OUTPUT_CSV = ROOT / f"data/results/results_{JUDGE}.csv"
API_URL = "https://openrouter.ai/api/v1/chat/completions"

TEMPERATURE = 0.0   # same as the other two judges
MAX_TOKENS = 100    # number + one short sentence; also caps the cost of any single call
WORKERS = 8         # calls in flight at once. Set to 1 to run one call at a time.
MAX_RETRIES = 3
LIMIT = args.limit   # None = full run (2,124)

FIELDS = ["job_id", "judge", "model", "caption_id", "contest", "true_source", "generator",
          "label_shown", "prompt_version", "score", "reason", "raw_response",
          "tokens_in", "tokens_out", "provider", "status", "error", "timestamp"]


def load_done():
    """Job IDs that already have a final answer, so a re-run skips them.
    Only "error" rows (network, crashes) are retried. Flagged answers like "unparsed" are kept:
    judging is deterministic, so asking again would just give the same answer."""
    if not OUTPUT_CSV.exists():
        return set()
    done = pd.read_csv(OUTPUT_CSV).drop_duplicates("job_id", keep="last")
    return set(done.loc[done["status"] != "error", "job_id"])


def parse_response(text):
    """'7 - The pun lands.' -> (7, 'The pun lands.'). Score is None if no 1-9 comes first."""
    # optional ** around the number (markdown bold), never two digits ("10" is not a 1)
    match = re.match(r"\s*\**\s*([1-9])(?!\d)\s*\**\s*[-:.)–—]*\s*(.*)", text, re.DOTALL)
    if not match:
        return None, text.strip()
    return int(match.group(1)), match.group(2).strip()


def judge_one(job):
    """Rate one caption under one label. Returns the CSV row. Runs in a worker thread."""
    raw, score, reason, status, error = "", None, "", "error", ""
    tokens_in = tokens_out = provider = None
    for attempt in range(1, MAX_RETRIES + 1):
        try:
            body = {
                "model": MODEL,
                "messages": [
                    {
                        "role": "user",
                        "content": [
                            {
                                "type": "text",
                                "text": job.prompt
                            },
                            {
                                "type": "image_url",
                                "image_url": {"url": f"data:image/jpeg;base64,{images[job.image_path]}"}
                            }
                        ]
                    }
                ],
                "temperature": TEMPERATURE,
                "max_tokens": MAX_TOKENS,
            }
            if args.no_reasoning:
                body["reasoning"] = {"effort": "none"}   # score straight away, no hidden thinking
            if args.provider:
                # same host for every call, and fail rather than silently switching hosts
                body["provider"] = {"order": [args.provider], "allow_fallbacks": False}
            response = requests.post(
                API_URL,
                headers={"Authorization": f"Bearer {API_KEY}"},
                json=body,
                timeout=30,     # a normal reply takes ~1s; a hung call is retried below
            )
            data = response.json()
            if response.status_code != 200 or "choices" not in data:
                message = data.get("error", {}).get("message", response.text[:200])
                status, error = "error", f"{response.status_code}: {message}"
                if response.status_code in (429, 500, 502, 503) and attempt < MAX_RETRIES:
                    print(f"{job.job_id} got {response.status_code}, retrying in {30 * attempt}s")
                    time.sleep(30 * attempt)    # back off: 30s, then 60s
                    continue
                break

            raw = (data["choices"][0]["message"]["content"] or "").strip()
            usage = data.get("usage", {})
            tokens_in, tokens_out = usage.get("prompt_tokens"), usage.get("completion_tokens")
            provider = data.get("provider")     # which host OpenRouter routed this call to
            score, reason = parse_response(raw)
            if score is None:
                status, error = "unparsed", "no score 1-9 at the start of the reply"
            else:
                status, error = "ok", ""
            break
        except Exception as e:  # timeouts, network drops, bad JSON: retry, then log as error
            status, error = "error", repr(e)
            if attempt < MAX_RETRIES:
                print(f"{job.job_id} failed ({type(e).__name__}), retrying in 5s")
                time.sleep(5)
                continue
            break

    return {
        "job_id": job.job_id,
        "judge": JUDGE,
        "model": MODEL,
        "caption_id": job.caption_id,
        "contest": job.contest,
        "true_source": job.true_source,
        "generator": job.generator,
        "label_shown": job.label_shown,
        "prompt_version": job.prompt_version,
        "score": score,
        "reason": reason,
        "raw_response": raw,
        "tokens_in": tokens_in,
        "tokens_out": tokens_out,
        "provider": provider,
        "status": status,
        "error": error,
        "timestamp": datetime.now(timezone.utc).isoformat(timespec="seconds"),
    }


load_dotenv()
API_KEY = os.environ["OPENROUTER_API_KEY"]   # from .env

jobs = pd.read_csv(JOBS_CSV)
if LIMIT:
    jobs = jobs.head(LIMIT)
done = load_done()
todo = [job for job in jobs.itertuples() if job.job_id not in done]
print(f"{JUDGE} ({MODEL}, provider: {args.provider or 'any'}): {len(jobs)} jobs planned, {len(done)} already done, {len(todo)} to run with {WORKERS} workers")

# encode each cartoon once, not once per call
images = {}
for image_path in jobs["image_path"].unique():
    with open(ROOT / image_path, "rb") as f:
        image_bytes = f.read()
    images[image_path] = base64.b64encode(image_bytes).decode("utf-8")

new_file = not OUTPUT_CSV.exists()
# an existing results file keeps its own columns (older runs had no "provider" column)
fields = FIELDS if new_file else list(pd.read_csv(OUTPUT_CSV, nrows=0).columns)
with open(OUTPUT_CSV, "a", newline="", encoding="utf-8") as out:
    writer = csv.DictWriter(out, fieldnames=fields, extrasaction="ignore")
    if new_file:
        writer.writeheader()

    # Workers make the API calls; only this loop writes to the CSV, one finished row at a time.
    with ThreadPoolExecutor(max_workers=WORKERS) as pool:
        futures = [pool.submit(judge_one, job) for job in todo]
        for n, future in enumerate(as_completed(futures), start=1):
            row = future.result()
            writer.writerow(row)
            out.flush()     # saved as soon as it finishes, so a crash loses almost nothing
            print(f"[{n}/{len(todo)}] {row['job_id']} [{row['status']}] {row['score']} "
                  f"{row['reason'][:60] or row['error'][:60]}")
            if row["error"].startswith("402"):
                # 402 = out of credits: stop instead of failing every remaining job
                print("\nOut of OpenRouter credits. Top up, then re-run to continue.")
                pool.shutdown(cancel_futures=True)
                break

results = pd.read_csv(OUTPUT_CSV).drop_duplicates("job_id", keep="last")
print(f"\nDone. {len(results)} / {len(jobs)} jobs have a result:")
print(results["status"].value_counts().to_string())
if results["tokens_in"].notna().any():
    print(f"Tokens so far: {results['tokens_in'].sum():,.0f} in, {results['tokens_out'].sum():,.0f} out")
print("Re-run to retry any 'error' rows. Other flags are final and handled in the analysis.")
