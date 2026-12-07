from mlx_vlm import load, generate
from mlx_vlm.prompt_utils import apply_chat_template
from mlx_vlm.utils import load_config
import csv
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd

MODEL = "mlx-community/Qwen2.5-VL-7B-Instruct-8bit"   # ~9 GB, downloaded on first run
ROOT = Path(__file__).resolve().parent.parent #root

PLAN_CSV = ROOT / "data/data_archives/caption_plan.csv"   # made by make_caption_plan.py (50/50 split)
OUTPUT_CSV = ROOT / "data/benchmark/qwen_cartoon_captions.csv"

# Must stay identical to the Gemini script so both generators get the same instruction.
PROMPT = "Write a funny caption for this New Yorker cartoon. Reply with only the caption, no quotes or explanation. Plain text only, no markdown."
PROMPT_VERSION = "v2"
TEMPERATURE = 1.0       # same as Gemini, so the two generators are sampled the same way
TOP_P = 0.95            # set explicitly: Qwen's checkpoint defaults are near-greedy (repeat captions);
TOP_K = 0               # top_p 1.0 let rare multilingual tokens leak in (~10%), 0.95 cuts that tail
MAX_TOKENS = 60         # captions are short; stops rambling answers
LIMIT = None               # test on the first N cartoons; set to None for the full run

FIELDS = ["job_id", "contest", "image_path", "model", "prompt_version", "temperature",
          "caption", "status", "error", "timestamp"]


def load_done():
    """Job IDs whose latest row is ok, so a re-run skips them. Failed jobs, and captions the
    cleaning script marked "rejected", get generated again."""
    if not OUTPUT_CSV.exists():
        return set()
    done = pd.read_csv(OUTPUT_CSV).drop_duplicates("job_id", keep="last")   # latest row per job
    return set(done.loc[done["status"] == "ok", "job_id"])


print(f"Loading {MODEL} ...")
model, processor = load(MODEL)
config = load_config(MODEL)
formatted_prompt = apply_chat_template(processor, config, PROMPT, num_images=1)

plan = pd.read_csv(PLAN_CSV)
counts = dict(zip(plan["contest"], plan["n_local"]))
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
        image = [str(ROOT / image_path)]     # mlx-vlm takes the file path directly, no base64

        for i in range(counts[contest]):
            job_id = f"{contest}_qwen_{i:02d}"
            if job_id in done:
                continue

            try:
                result = generate(
                    model,
                    processor,
                    formatted_prompt,
                    image,
                    max_tokens=MAX_TOKENS,
                    temperature=TEMPERATURE,
                    top_p=TOP_P,
                    top_k=TOP_K,
                    verbose=False,
                )
                text = getattr(result, "text", result)   # newer mlx-vlm returns an object, older a string
                caption = text.strip()
                status, error = ("ok", "") if caption else ("empty", "no text returned")
            except Exception as e:  # log and keep going; a re-run retries it
                caption, status, error = "", "error", repr(e)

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
            out.flush()     # saved after every caption, so a crash loses at most one
            print(f"{job_id} [{status}] {caption or error}")

results = pd.read_csv(OUTPUT_CSV)
latest = results.drop_duplicates("job_id", keep="last")
print(f"\nDone. ok: {(latest['status'] == 'ok').sum()} / {sum(counts.values())} target, "
      f"failed: {(latest['status'] != 'ok').sum()} (re-run to retry them)")
