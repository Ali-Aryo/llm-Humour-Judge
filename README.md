# llm-Humour-Judge
Does an AI-generated label change how LLMs judge humour?

CMPT 419 (Computational Humour), SFU, Fall 2026 · Ali Shamsi, Misha Zoubarev

708 New Yorker cartoon captions (354 human, 354 AI) are rated 1–9 by four LLM judges. The same caption is shown
with no label, "Human-written", "AI-assisted" or "AI-generated", so any change in score comes from the label.
A second run (prompt `j2`) tells the judges to ignore the label.

## Setup
```bash
pip install -r requirements.txt
cp env_template.txt .env      # add your GEMINI_API_KEY and OPENROUTER_API_KEY
```

## File structure
```
llm-Humour-Judge/
├── README.md
├── requirements.txt
├── env_template.txt                     # copy to .env (gitignored) and add API keys
├── assets/
│   └── CMPT 419 Presentaion.pdf          # progress presentation (Dec 1)
├── scripts/
│   │   # 1. Benchmark (captions)
│   ├── explore.ipynb                     # first look at the New Yorker dataset
│   ├── download_contests.py              # raw contest CSVs -> data/raw/ (gitignored)
│   ├── build_human_set.py                # clean the human captions -> benchmark_human.csv
│   ├── make_caption_plan.py              # AI captions per cartoon, 50/50 Gemini / Qwen
│   ├── gemini_caption_generation_pipeline.py
│   ├── local_caption_generation_pipeline.py   # Qwen2.5-VL 7B via MLX (Apple Silicon)
│   ├── clean_and_merge_captions.py       # filter AI captions, merge -> benchmark.csv
│   │   # 2. Judging
│   ├── make_judge_jobs.py                # caption x label jobs + prompt templates (j1, j2)
│   ├── gemini_judge_pipeline.py          # Gemini judge (j1)
│   ├── openrouter_judge_pipeline.py      # any OpenRouter judge (j1)
│   ├── local_judge_pipeline.py           # local Qwen2.5-VL judge (partial, not in final analysis)
│   ├── ai_assisted_judge_pipeline.py     # adds the "AI-assisted" label, all API judges (j1)
│   ├── debias_judge_pipeline.py          # ignore-the-label prompt, all judges x all labels (j2)
│   ├── compile_results.py                # judge files -> MASTER csv (--csv 1 | 2)
│   │   # 3. Analysis
│   ├── analyze_results.py                # tables + figures for the paper (--csv 1 | 2, --compare)
│   ├── prelim_result_analysys.py         # quick bar chart (progress presentation)
│   └── gemini_api_debugger.py            # API connection test
└── data/
    ├── cartoons/                         # 25 cartoon images (<contest>.jpg)
    ├── benchmark/                        # the captions
    │   ├── benchmark_human.csv           # 354 cleaned human captions
    │   ├── gemini_cartoon_captions.csv   # Gemini gen log (every call, incl. rejected)
    │   ├── qwen_cartoon_captions.csv     # Qwen generation log
    │   └── benchmark.csv                 # final benchmark: 708 captions (354 human, 354 AI)
    ├── judge_jobs/                       # what each judge is asked (full prompt per job)
    │   ├── judge_jobs.csv                # j1: 708 x 3 labels
    │   ├── judge_jobs_ai_assisted.csv    # j1: 708 x "AI-assisted"
    │   └── judge_jobs_j2.csv             # j2: 708 x 4 labels
    ├── results/                          # prompt j1
    │   ├── results_<judge>.csv           # gemini, gpt, qwen38, deepseek, qwen (local)
    │   └── MASTER_all_results.csv        # all judges, one row per judge x caption x label
    ├── results_j2/                       # prompt j2 (debias)
    │   ├── results_<judge>.csv
    │   └── MASTER2_all_results.csv
    ├── analysis/                         # output of analyze_results.py
    │   ├── csv1/                         # j1: summary.md, prompts.txt, tables/, figures/ (png + pdf)
    │   ├── csv2/                         # j2: same layout
    │   └── compare/                      # j1 vs j2
    └── data_archives/                    # superseded / intermediate files, kept for the report
        ├── full_sample_misha.csv         # original human sample (25 x 15 captions)
        ├── benchmark_human_dropped.csv   # dropped human captions + reason
        ├── caption_plan.csv              # AI captions per cartoon per generator
        ├── benchmark_ai.csv              # accepted AI captions
        ├── benchmark_ai_rejected.csv     # rejected AI captions + reason
        └── *_test_*.csv, *_discarded.csv # test runs, not used in results
```

## Run order
```bash
# benchmark
python scripts/download_contests.py
python scripts/build_human_set.py
python scripts/make_caption_plan.py
python scripts/gemini_caption_generation_pipeline.py
python scripts/local_caption_generation_pipeline.py
python scripts/clean_and_merge_captions.py      # repeat generate -> clean until complete
# judging (j1)
python scripts/make_judge_jobs.py
python scripts/gemini_judge_pipeline.py
python scripts/openrouter_judge_pipeline.py --model <openrouter id> --judge <name> [--no-reasoning --provider alibaba]
python scripts/ai_assisted_judge_pipeline.py
python scripts/compile_results.py
# judging (j2)
python scripts/debias_judge_pipeline.py
# analysis
python scripts/analyze_results.py --csv 1
python scripts/analyze_results.py --csv 2
python scripts/analyze_results.py --compare
```
All judge scripts save each answer as it arrives and skip finished jobs on a re-run.
