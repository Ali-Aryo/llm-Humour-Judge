"""Clean the AI captions, reject the ones that don't qualify, and build the final benchmark.

Run from anywhere:  python scripts/clean_and_merge_captions.py

1. Takes the latest row per job from each generator's CSV (only status "ok").
2. Applies the SAME text rules as the human set (clean() from build_human_set.py).
3. Rejects captions a judge could spot as AI for reasons unrelated to humour
   (non-English, emoji, markdown, hashtags, too long, duplicates, hand-flagged typos).
4. Marks each rejected job as "rejected" in its generator CSV, so re-running the
   generator script regenerates only those. Repeat (generate -> clean) until none are left.
5. When every cartoon has its planned number of AI captions, writes data/benchmark/benchmark.csv.

Outputs:
  data/data_archives/benchmark_ai.csv           accepted AI captions
  data/data_archives/benchmark_ai_rejected.csv  every rejection with its reason (cumulative, for the report)
  data/benchmark/benchmark.csv              human + AI, only once the AI half is complete
"""
from datetime import datetime, timezone
from pathlib import Path
import csv
import re
import unicodedata

import pandas as pd

from build_human_set import clean, MAX_WORDS   # identical text rules for human and AI captions

ROOT = Path(__file__).resolve().parent.parent #root

PLAN_CSV = ROOT / "data/data_archives/caption_plan.csv"
HUMAN_CSV = ROOT / "data/benchmark/benchmark_human.csv"
GENERATORS = {   # generator name -> (output CSV, column in caption_plan.csv)
    "gemini": (ROOT / "data/benchmark/gemini_cartoon_captions.csv", "n_gemini"),
    "qwen": (ROOT / "data/benchmark/qwen_cartoon_captions.csv", "n_local"),
}
AI_CSV = ROOT / "data/data_archives/benchmark_ai.csv"
REJECTED_CSV = ROOT / "data/data_archives/benchmark_ai_rejected.csv"
BENCHMARK_CSV = ROOT / "data/benchmark/benchmark.csv"

MARK_REJECTS = True   # write "rejected" rows into the generator CSVs so they get regenerated

# Hand-reviewed rejections the automatic rules can't catch. Keyed by job_id AND the exact
# caption, so a regenerated caption for the same job isn't rejected again.
MANUAL_REJECT = {
    ("528_gemini_02", "Weve decided to flatten the management structure."): "typo ('Weve')",
    ("528_qwen_00", '"Warning: får av animationsfeils ugsam kunne dei kosast opp."'): "non-English (Scandinavian-like gibberish)",
}

ALLOWED_NON_ASCII = set("éèêàâçñüöäïô")   # accented letters in English loanwords (café, naïve)
REFUSAL = re.compile(r"(?i)\b(I can't|I cannot|I'm sorry|as an AI|I am unable)\b")


def reject_reason(raw, text):
    """Why a cleaned caption can't be used, or None if it's fine."""
    if not text:
        return "empty"
    if "\n" in raw.strip():
        return "multiple lines"
    if "�" in text:
        return "broken character (cut off mid-character)"
    for ch in text:
        if ord(ch) < 128 or ch in ALLOWED_NON_ASCII:
            continue
        if unicodedata.category(ch) == "So" or ord(ch) >= 0x1F000:
            return "emoji / symbol"
        return f"non-English characters ({unicodedata.name(ch, '?').split()[0]})"
    if re.search(r"#\w|@\w", text):
        return "hashtag / mention"
    if re.search(r"[*_`]", text):
        return "markdown characters"
    if REFUSAL.search(text):
        return "refusal"
    if len(text.split()) > MAX_WORDS:
        return f"over {MAX_WORDS} words"
    return None


def norm(s):
    """Lowercase letters, digits and spaces only, for duplicate checks."""
    return re.sub(r"\s+", " ", re.sub(r"[^a-z0-9 ]", "", s.lower())).strip()


plan = pd.read_csv(PLAN_CSV)
human = pd.read_csv(HUMAN_CSV)
human["caption"] = human["caption"].map(clean)          # picks up any rule changes in clean()
human_norm = set(zip(human["contest"], human["caption"].map(norm)))

accepted, rejected = [], []
for generator, (path, plan_col) in GENERATORS.items():
    if not path.exists():
        print(f"{generator}: {path.name} not found, skipping")
        continue
    log = pd.read_csv(path)
    latest = log.drop_duplicates("job_id", keep="last")
    # oldest first, so a duplicate check always keeps the caption that was accepted first
    # and rejects the newer copy (never an already-accepted original)
    latest = latest[latest["status"] == "ok"].sort_values(["timestamp", "job_id"])

    seen = set()
    for row in latest.itertuples():
        raw = str(row.caption)
        text = clean(raw)
        reason = MANUAL_REJECT.get((row.job_id, raw)) or reject_reason(raw, text)
        if reason is None:
            key = (row.contest, norm(text))
            if key in seen:
                reason = "duplicate of another AI caption for this cartoon"
            elif key in human_norm:
                reason = "copy of a human caption for this cartoon"
            seen.add(key)
        record = {"job_id": row.job_id, "generator": generator, "model": row.model,
                  "contest": row.contest, "image_path": row.image_path,
                  "raw_caption": raw, "caption": text}
        if reason:
            rejected.append({**record, "reason": reason})
        else:
            accepted.append(record)

ai = pd.DataFrame(accepted)
rej = pd.DataFrame(rejected)

# --- report ------------------------------------------------------------------
print(f"Accepted {len(ai)} | rejected {len(rej)}")
if len(rej):
    print(rej.groupby(["generator", "reason"]).size().to_string())

# --- mark rejects in the generator logs so a re-run regenerates them ----------
if MARK_REJECTS and len(rej):
    now = datetime.now(timezone.utc).isoformat(timespec="seconds")
    for generator, (path, _) in GENERATORS.items():
        g = rej[rej["generator"] == generator]
        if g.empty:
            continue
        fields = list(pd.read_csv(path, nrows=0).columns)
        with open(path, "a", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=fields)
            for r in g.itertuples():
                writer.writerow({"job_id": r.job_id, "contest": r.contest, "image_path": r.image_path,
                                 "model": r.model, "caption": r.raw_caption, "status": "rejected",
                                 "error": r.reason, "timestamp": now})
    print(f"Marked {len(rej)} jobs as rejected -> re-run the generator scripts to replace them.")

# keep a cumulative record of every rejection for the report
if len(rej):
    rej["rejected_at"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
    old = pd.read_csv(REJECTED_CSV) if REJECTED_CSV.exists() else pd.DataFrame()
    pd.concat([old, rej]).drop_duplicates(["job_id", "raw_caption"]).to_csv(REJECTED_CSV, index=False)

# --- accepted AI captions, in the same columns as the human set ----------------
if len(ai):
    ai = ai.sort_values(["contest", "generator", "job_id"])
    prefix = {"gemini": "g", "qwen": "q"}
    ai["caption_id"] = [f"{c}_{prefix[g]}{i:02d}" for c, g, i in
                        zip(ai["contest"], ai["generator"], ai.groupby(["contest", "generator"]).cumcount())]
    ai["true_source"] = "ai"
    ai["n_words"] = ai["caption"].str.split().str.len()
    ai.to_csv(AI_CSV, index=False, columns=["caption_id", "contest", "image_path", "caption", "true_source",
                                            "generator", "model", "job_id", "n_words"])

# --- merge, only when every cartoon has its full planned count ----------------
have = ai.groupby(["contest", "generator"]).size() if len(ai) else pd.Series(dtype=int)
short = []
for row in plan.itertuples():
    for generator, (_, plan_col) in GENERATORS.items():
        missing = getattr(row, plan_col) - have.get((row.contest, generator), 0)
        if missing > 0:
            short.append(f"{row.contest} {generator}: {missing} missing")

if short:
    print(f"\nAI half incomplete ({len(short)} cartoon/generator pairs short), benchmark.csv NOT written:")
    print("  " + "\n  ".join(short))
else:
    human["true_source"] = "human"
    human["generator"] = "human"
    bench = pd.concat([human, ai], ignore_index=True)
    cols = ["caption_id", "contest", "image_path", "caption", "true_source", "generator", "model",
            "tier", "human_mean", "votes", "precision", "funny", "somewhat_funny", "not_funny", "n_words"]
    bench = bench.reindex(columns=cols).sort_values(["contest", "true_source", "caption_id"])
    bench.to_csv(BENCHMARK_CSV, index=False)
    print(f"\nComplete. {BENCHMARK_CSV.name}: {len(bench)} captions "
          f"({(bench['true_source'] == 'human').sum()} human, {(bench['true_source'] == 'ai').sum()} AI)")
