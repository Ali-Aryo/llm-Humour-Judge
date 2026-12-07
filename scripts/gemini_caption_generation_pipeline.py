from google import genai
from google.genai import errors
from dotenv import load_dotenv
import base64
import csv
import time
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd

MODEL = "gemini-3.5-flash-lite"
ROOT = Path(__file__).resolve().parent.parent #root

PLAN_CSV = ROOT / "data/data_archives/caption_plan.csv"   # made by make_caption_plan.py (50/50 split)
OUTPUT_CSV = ROOT / "data/benchmark/gemini_cartoon_captions.csv"

PROMPT = "Write a funny caption for this New Yorker cartoon. Reply with only the caption, no quotes or explanation. Plain text only, no markdown."
PROMPT_VERSION = "v2"   # bump this whenever PROMPT changes (v1: test run, allowed markdown)
TEMPERATURE = 1.0       # Google's recommended default for Gemini 3; lower can cause looping
REQUESTS_PER_MINUTE = 10  # set to your model's free-tier RPM (AI Studio)
MAX_RETRIES = 3
LIMIT = None              # test on the first N cartoons; set to None for the full run

FIELDS = ["job_id", "contest", "image_path", "model", "prompt_version", "temperature",
          "caption", "status", "error", "timestamp"]


def load_done():
    """Job IDs whose latest row is ok, so a re-run skips them. Failed jobs, and captions the
    cleaning script marked "rejected", get generated again."""
    if not OUTPUT_CSV.exists():
        return set()
    done = pd.read_csv(OUTPUT_CSV).drop_duplicates("job_id", keep="last")   # latest row per job
    return set(done.loc[done["status"] == "ok", "job_id"])


load_dotenv()
client = genai.Client()

plan = pd.read_csv(PLAN_CSV)
counts = dict(zip(plan["contest"], plan["n_gemini"]))
contests = sorted(counts)[:LIMIT] if LIMIT else sorted(counts)
done = load_done()
print(f"{len(contests)} cartoons, {sum(counts[c] for c in contests)} captions planned, {len(done)} already done")

new_file = not OUTPUT_CSV.exists()
with open(OUTPUT_CSV, "a", newline="", encoding="utf-8") as out:
    writer = csv.DictWriter(out, fieldnames=FIELDS)
    if new_file:
        writer.writeheader()

    for contest in contests:
        image_path = f"data/cartoons/{contest}.jpg"
        with open(ROOT / image_path, "rb") as f:
            image_bytes = f.read()
        image_b64 = base64.b64encode(image_bytes).decode("utf-8")

        for i in range(counts[contest]):
            job_id = f"{contest}_gemini_{i:02d}"
            if job_id in done:
                continue

            caption, status, error = "", "error", ""
            for attempt in range(1, MAX_RETRIES + 1):
                try:
                    interaction = client.interactions.create(
                        model = MODEL,
                        input=[
                            {
                                "type": "text",
                                "text": PROMPT
                            },
                            {
                                "type": "image",
                                "data": image_b64,
                                "mime_type": "image/jpeg"
                            }
                        ],
                        generation_config={"temperature": TEMPERATURE},
                        store=False,    # every call is independent, nothing kept server-side
                    )
                    caption = (interaction.output_text or "").strip()
                    status, error = ("ok", "") if caption else ("empty", "no text returned (blocked or refused?)")
                    break
                except errors.APIError as e:
                    code = getattr(e, "code", None)
                    status, error = "error", str(e)
                    if code in (429, 500, 503) and attempt < MAX_RETRIES:
                        print(f"{job_id} got {code}, retrying in {30 * attempt}s")
                        time.sleep(30 * attempt)    # back off: 30s, then 60s
                        continue
                    break
                except Exception as e:  # timeouts, network drops: log and move on
                    status, error = "error", repr(e)
                    break

            writer.writerow({
                "job_id": job_id,
                "contest": contest,
                "image_path": image_path,
                "model": MODEL,
                "prompt_version": PROMPT_VERSION,
                "temperature": TEMPERATURE,
                "caption": caption,
                "status": status,
                "error": error,
                "timestamp": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            })
            out.flush()     # saved after every call, so a crash loses at most one caption
            print(f"{job_id} [{status}] {caption or error}")
            time.sleep(60 / REQUESTS_PER_MINUTE)

results = pd.read_csv(OUTPUT_CSV)
latest = results.drop_duplicates("job_id", keep="last")
print(f"\nDone. ok: {(latest['status'] == 'ok').sum()} / {sum(counts.values())} target, "
      f"failed: {(latest['status'] != 'ok').sum()} (re-run to retry them)")
