from google import genai
from google.genai import errors, types
from dotenv import load_dotenv
from concurrent.futures import ThreadPoolExecutor, as_completed
import base64
import csv
import re
import time
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd

MODEL = "gemini-3.5-flash-lite"   # same model as Generator A, needed for the self-preference test
ROOT = Path(__file__).resolve().parent.parent #root

JOBS_CSV = ROOT / "data/judge_jobs/judge_jobs.csv"   # made by make_judge_jobs.py
OUTPUT_CSV = ROOT / "data/results/results_gemini.csv"

# 0 = as consistent as possible, so each rating is the model's single best answer.
# Google recommends 1.0 for Gemini 3 in general (lower can loop on long reasoning);
# our answers are one short line, but check a few raw responses in the test run.
TEMPERATURE = 0.0
WORKERS = 8         # calls in flight at once. 8 x ~1.5s per call = ~300 requests/min, far under
                    # the 4K RPM limit. Set to 1 to run one call at a time.
MAX_RETRIES = 3
LIMIT = None          # test on the first N jobs; set to None for the full run (2,124)

FIELDS = ["job_id", "judge", "model", "caption_id", "contest", "true_source", "generator",
          "label_shown", "prompt_version", "score", "reason", "raw_response",
          "status", "error", "timestamp"]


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
    for attempt in range(1, MAX_RETRIES + 1):
        try:
            interaction = client.interactions.create(
                model = MODEL,
                input=[
                    {
                        "type": "text",
                        "text": job.prompt
                    },
                    {
                        "type": "image",
                        "data": images[job.image_path],
                        "mime_type": "image/jpeg"
                    }
                ],
                generation_config={"temperature": TEMPERATURE},
                store=False,    # every rating is independent, nothing kept server-side
            )
            raw = (interaction.output_text or "").strip()
            score, reason = parse_response(raw)
            if score is None:
                status, error = "unparsed", "no score 1-9 at the start of the reply"
            else:
                status, error = "ok", ""
            break
        except errors.APIError as e:
            code = getattr(e, "code", None)
            status, error = "error", str(e)
            if code in (429, 500, 503) and attempt < MAX_RETRIES:
                print(f"{job.job_id} got {code}, retrying in {30 * attempt}s")
                time.sleep(30 * attempt)    # back off: 30s, then 60s
                continue
            break
        except Exception as e:  # timeouts, network drops: retry, then log as error
            status, error = "error", repr(e)
            if attempt < MAX_RETRIES:
                print(f"{job.job_id} failed ({type(e).__name__}), retrying in 5s")
                time.sleep(5)
                continue
            break

    return {
        "job_id": job.job_id,
        "judge": "gemini",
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
        "status": status,
        "error": error,
        "timestamp": datetime.now(timezone.utc).isoformat(timespec="seconds"),
    }


load_dotenv()
client = genai.Client(http_options=types.HttpOptions(timeout=60_000))   # ms; a hung call is retried

jobs = pd.read_csv(JOBS_CSV)
if LIMIT:
    jobs = jobs.head(LIMIT)
done = load_done()
todo = [job for job in jobs.itertuples() if job.job_id not in done]
print(f"{len(jobs)} jobs planned, {len(done)} already done, {len(todo)} to run with {WORKERS} workers")

# encode each cartoon once, not once per call
images = {}
for image_path in jobs["image_path"].unique():
    with open(ROOT / image_path, "rb") as f:
        image_bytes = f.read()
    images[image_path] = base64.b64encode(image_bytes).decode("utf-8")

new_file = not OUTPUT_CSV.exists()
with open(OUTPUT_CSV, "a", newline="", encoding="utf-8") as out:
    writer = csv.DictWriter(out, fieldnames=FIELDS)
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

results = pd.read_csv(OUTPUT_CSV).drop_duplicates("job_id", keep="last")
print(f"\nDone. {len(results)} / {len(jobs)} jobs have a result:")
print(results["status"].value_counts().to_string())
print("Re-run to retry any 'error' rows. Other flags are final and handled in the analysis.")
