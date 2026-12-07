"""Build the cleaned human-caption half of the benchmark.

Input:  data/data_archives/full_sample_misha.csv  (25 contests x 15 captions: 5 top / 5 middle / 5 bottom)
Output: data/benchmark/benchmark_human.csv

Run from anywhere:  python scripts/build_human_set.py

Steps
1. Normalise text (curly quotes, stray unmatched quotes, ellipsis, spacing).
2. Drop captions listed in DROP (hand-reviewed; reason recorded for the report).
3. Drop captions over MAX_WORDS. LLM judges have a known length bias, and AI captions
   are generated to roughly human length, so very long outliers are removed.
"""
from pathlib import Path
import re

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent #root
SRC = ROOT / "data/data_archives/full_sample_misha.csv"
OUT = ROOT / "data/benchmark/benchmark_human.csv"
MAX_WORDS = 25

# Row index in full_sample_misha.csv -> reason. Reviewed by hand, 2026-11-29.
# Deliberate wordplay/neologisms are kept; only clear typos, junk, truncation,
# and content likely to trigger model refusals are removed.
DROP = {
    29:  "typo ('stop be before')",
    47:  "typo + duplicate joke of row 49 ('dysfuntion')",
    56:  "fragment ('It is interest in')",
    58:  "typo ('nigh of the week')",
    116: "junk/gibberish ('snakeeeeeee')",
    117: "garbled sentence",
    132: "spam/meta (Instagram handle)",
    145: "truncated + abusive",
    190: "slur-adjacent; refusal risk",
    205: "typos ('Snd', 'Grlls')",
    207: "sexual content involving a minor; refusal risk",
    209: "truncated ('ignore the f')",
    224: "typo ('Lookslike')",
    250: "garbled sentence",
    253: "typo ('tress')",
    355: "typo ('opinions about to')",
}

# Hand fixes where the automatic rules would lose meaning. Keyed by original text.
FIX = {
    "Get adopted,\u201d they said. \u201cIt\u2019ll be fun,\u201d they said":
        '"Get adopted," they said. "It\'ll be fun," they said',
}

TRANS = str.maketrans({
    "‘": "'", "’": "'", "“": '"', "”": '"', "`": "'",
    "…": "...", "–": "-", "—": " - ", " ": " ",
})


def clean(text: str) -> str:
    if text in FIX:
        return FIX[text]
    s = text.translate(TRANS)
    s = re.sub(r"\s+([,!?.;:])", r"\1", s)      # "Ann ,"  -> "Ann,"
    s = re.sub(r"\s+", " ", s).strip()
    s = re.sub(r"(?<!\.)\.\.$", ".", s)          # "you. ." -> "you.." -> "you." (keeps "...")
    if len(s) > 1 and s[0] == s[-1] == '"' and s.count('"') == 2:
        s = s[1:-1]                              # caption wrapped in double quotes
    if s.count('"') % 2:                         # unmatched quote -> drop quotes
        s = s.replace('"', "")
    if len(s) > 1 and s[0] == s[-1] == "'":      # caption wrapped in single quotes
        s = s[1:-1]
    return s.strip()


def main() -> None:
    df = pd.read_csv(SRC)
    df["caption"] = df["caption"].map(clean)
    df["n_words"] = df["caption"].str.split().str.len()

    dropped = df.loc[list(DROP)].assign(drop_reason=lambda d: d.index.map(DROP))
    too_long = df[(df["n_words"] > MAX_WORDS) & ~df.index.isin(DROP)]
    dropped = pd.concat([dropped, too_long.assign(drop_reason=f"over {MAX_WORDS} words")])

    keep = df.drop(index=dropped.index).copy()
    keep = keep.rename(columns={"level": "tier", "mean": "human_mean"})
    keep["true_source"] = "human"
    keep["generator"] = ""
    keep["image_path"] = keep["contest"].map(lambda c: f"data/cartoons/{c}.jpg")
    tier_order = {"top": 0, "middle": 1, "bottom": 2}
    keep = keep.sort_values(["contest", "tier"], key=lambda s: s.map(tier_order) if s.name == "tier" else s)
    keep["caption_id"] = [f"{c}_h{i:02d}" for c, i in
                          zip(keep["contest"], keep.groupby("contest").cumcount())]

    cols = ["caption_id", "contest", "image_path", "caption", "true_source", "generator",
            "tier", "human_mean", "votes", "precision", "funny", "somewhat_funny",
            "not_funny", "n_words"]
    keep[cols].to_csv(OUT, index=False)
    dropped[["contest", "level", "caption", "drop_reason"]].to_csv(
        ROOT / "data/data_archives/benchmark_human_dropped.csv", index_label="src_row")

    print(f"Kept {len(keep)} / {len(df)}  ->  {OUT}")
    print(keep["tier"].value_counts().to_string())
    print(f"Per contest: min {keep.groupby('contest').size().min()}, "
          f"max {keep.groupby('contest').size().max()}")


if __name__ == "__main__":
    main()
