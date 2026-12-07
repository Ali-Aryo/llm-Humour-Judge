from mlx_vlm import load, stream_generate
from mlx_vlm.prompt_utils import apply_chat_template
from mlx_vlm.utils import load_config
import mlx.core as mx
import csv
import json
import re
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd

MODEL = "mlx-community/Qwen2.5-VL-7B-Instruct-8bit"   # same model as Generator B (self-preference test)
JUDGE = "qwen"
ROOT = Path(__file__).resolve().parent.parent #root

JOBS_CSV = ROOT / "data/judge_jobs/judge_jobs.csv"   # made by make_judge_jobs.py
OUTPUT_CSV = ROOT / "data/results/results_qwen.csv"

TEMPERATURE = 0.0   # greedy: the written reply is the model's single most likely answer
MAX_TOKENS = 60     # number + one short sentence. (Score-only, MAX_TOKENS = 1, was tried:
                    # only ~7% faster, because processing the image dominates each job.)
LIMIT = None          # test on the first N jobs; set to None for the full run (2,124)

FIELDS = ["job_id", "judge", "model", "caption_id", "contest", "true_source", "generator",
          "label_shown", "prompt_version", "score", "expected_score", "digit_mass", "probs",
          "reason", "raw_response", "status", "error", "timestamp"]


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
    match = re.match(r"\s*\**\s*([1-9])(?!\d)\s*\**\s*[-:.)\u2013\u2014]*\s*(.*)", text, re.DOTALL)
    if not match:
        return None, text.strip()
    return int(match.group(1)), match.group(2).strip()


print(f"Loading {MODEL} ...")
model, processor = load(MODEL)
config = load_config(MODEL)
tokenizer = processor.tokenizer

# Token IDs for "1".."9". Each must be a single token, which is why the scale is 1-9.
DIGIT_IDS = []
for d in range(1, 10):
    ids = tokenizer.encode(str(d), add_special_tokens=False)
    assert len(ids) == 1, f"'{d}' is not a single token: {ids}"
    DIGIT_IDS.append(ids[0])

jobs = pd.read_csv(JOBS_CSV)
if LIMIT:
    jobs = jobs.head(LIMIT)
done = load_done()
print(f"{len(jobs)} jobs planned, {len(done)} already done")

new_file = not OUTPUT_CSV.exists()
with open(OUTPUT_CSV, "a", newline="", encoding="utf-8") as out:
    writer = csv.DictWriter(out, fieldnames=FIELDS)
    if new_file:
        writer.writeheader()

    for job in jobs.itertuples():
        if job.job_id in done:
            continue

        row = {"score": None, "expected_score": None, "digit_mass": None, "probs": "",
               "reason": "", "raw_response": "", "status": "error", "error": ""}
        try:
            formatted_prompt = apply_chat_template(processor, config, job.prompt, num_images=1)
            image = [str(ROOT / job.image_path)]   # mlx-vlm takes the file path directly

            raw = ""
            first_step = None
            for step in stream_generate(model, processor, formatted_prompt, image,
                                        max_tokens=MAX_TOKENS, temperature=TEMPERATURE):
                if first_step is None and step.logprobs is not None:
                    first_step = step      # the step where the model writes its number
                raw += step.text

            if first_step is None:
                raise ValueError("model stopped before writing anything")

            # Probability the model gives each score 1-9 at that first step.
            logprobs = first_step.logprobs.reshape(-1).astype(mx.float32)
            digit_probs = mx.exp(logprobs[mx.array(DIGIT_IDS)]).tolist()
            digit_mass = sum(digit_probs)            # how much of its probability went to a number at all
            probs = [p / digit_mass for p in digit_probs]
            expected = sum((i + 1) * p for i, p in enumerate(probs))

            score, reason = parse_response(raw)
            row.update({
                "score": score,
                "expected_score": round(expected, 4),
                "digit_mass": round(digit_mass, 4),
                "probs": json.dumps([round(p, 4) for p in probs]),
                "reason": reason,
                "raw_response": raw.strip(),
            })
            if score is None:
                row.update({"status": "unparsed", "error": "no score 1-9 at the start of the reply"})
            elif digit_mass < 0.5:
                # the first token wasn't mostly a number, so expected_score isn't meaningful
                row.update({"status": "low_digit_mass", "error": f"only {digit_mass:.2f} probability on 1-9"})
            else:
                row.update({"status": "ok"})
        except ValueError as e:     # empty reply: deterministic, so final (not retried)
            row.update({"status": "unparsed", "error": str(e)})
        except Exception as e:      # crashes, out of memory: logged as error, retried on re-run
            row.update({"status": "error", "error": repr(e)})

        writer.writerow({
            "job_id": job.job_id,
            "judge": JUDGE,
            "model": MODEL,
            "caption_id": job.caption_id,
            "contest": job.contest,
            "true_source": job.true_source,
            "generator": job.generator,
            "label_shown": job.label_shown,
            "prompt_version": job.prompt_version,
            **row,
            "timestamp": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        })
        out.flush()     # saved after every rating, so a crash loses at most one
        print(f"{job.job_id} [{row['status']}] {row['score']} (E={row['expected_score']}) "
              f"{row['reason'][:60] or row['error'][:60]}")

results = pd.read_csv(OUTPUT_CSV).drop_duplicates("job_id", keep="last")
print(f"\nDone. {len(results)} / {len(jobs)} jobs have a result:")
print(results["status"].value_counts().to_string())
print("Re-run to retry any 'error' rows. Other flags are final and handled in the analysis.")
