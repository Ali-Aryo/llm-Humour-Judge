"""Download the New Yorker ranking CSVs for the benchmark contests.

Run from anywhere:  python scripts/download_contests.py
Writes data/raw/<contest>.csv (one file per contest, all captions + crowd ratings).
"""
from pathlib import Path
import shutil

from huggingface_hub import hf_hub_download

REPO_ID = "yguooo/newyorker_caption_ranking"
# The 25 contests Misha sampled (images in data/cartoons/).
CONTESTS = [522, 528, 568, 583, 587, 616, 651, 684, 703, 705, 709, 710, 713,
            714, 731, 732, 733, 738, 748, 784, 805, 838, 867, 870, 876]
ROOT = Path(__file__).resolve().parent.parent #root
OUT = ROOT / "data/raw"


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    for c in CONTESTS:
        dest = OUT / f"{c}.csv"
        if dest.exists():
            continue
        src = hf_hub_download(REPO_ID, f"ranking/source/{c}.csv", repo_type="dataset")
        shutil.copy(src, dest)
        print(f"  {c}.csv")
    print(f"Done: {len(list(OUT.glob('*.csv')))} contest files in {OUT}/")


if __name__ == "__main__":
    main()
