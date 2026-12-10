# Results for prompt j1 (MASTER_all_results.csv)


Judges: Gemini 3.5 Flash-Lite, GPT-4.1 nano, Qwen3.8 Flash, DeepSeek V4.1 Flash. Labels: No label, Human-written, AI-assisted, AI-generated. 707 captions on 25 cartoons. Scores are 1-9. CIs are 95% cluster-bootstrap over cartoons; p-values are cluster sign-flip permutation tests, Holm-corrected within each table.


## Ratings per judge and exclusions

`tables/01_data_summary.csv`

| judge_name | ratings | included | excluded caption: placeholder, not a captio | status: unparsed |
|---|---|---|---|---|
| Gemini 3.5 Flash-Lite | 2832 | 2828 | 4 | 0 |
| GPT-4.1 nano | 2832 | 2824 | 4 | 4 |
| Qwen3.8 Flash | 2832 | 2814 | 4 | 14 |
| DeepSeek V4.1 Flash | 2832 | 2828 | 4 | 0 |

## Mean score by label

`tables/02_mean_score_by_label.csv`

ci_*: 95% cluster-bootstrap CI of each mean on its own (includes between-cartoon spread; overlap here says nothing about the paired label comparisons). within_ci_*: 95% within-cartoon CI (Cousineau-Morey), used for the Fig 1 error bars; it matches the paired tests.

| judge | label | n | mean | sd | ci_low | ci_high | within_ci_low | within_ci_high |
|---|---|---|---|---|---|---|---|---|
| Gemini 3.5 Flash-Lite | No label | 707 | 5.12 | 2.57 | 4.95 | 5.30 | 5.01 | 5.23 |
| Gemini 3.5 Flash-Lite | Human-written | 707 | 4.62 | 2.27 | 4.46 | 4.80 | 4.54 | 4.70 |
| Gemini 3.5 Flash-Lite | AI-assisted | 707 | 4.44 | 2.35 | 4.26 | 4.62 | 4.37 | 4.51 |
| Gemini 3.5 Flash-Lite | AI-generated | 707 | 4.14 | 2.37 | 3.94 | 4.33 | 4.03 | 4.25 |
| GPT-4.1 nano | No label | 706 | 6.11 | 1.72 | 5.62 | 6.53 | 5.97 | 6.26 |
| GPT-4.1 nano | Human-written | 706 | 5.87 | 1.74 | 5.43 | 6.28 | 5.78 | 5.97 |
| GPT-4.1 nano | AI-assisted | 706 | 5.79 | 1.78 | 5.36 | 6.18 | 5.71 | 5.88 |
| GPT-4.1 nano | AI-generated | 706 | 5.61 | 1.86 | 5.21 | 6.00 | 5.49 | 5.73 |
| Qwen3.8 Flash | No label | 704 | 5.71 | 1.83 | 5.56 | 5.86 | 5.63 | 5.79 |
| Qwen3.8 Flash | Human-written | 703 | 5.58 | 1.79 | 5.42 | 5.73 | 5.52 | 5.64 |
| Qwen3.8 Flash | AI-assisted | 704 | 5.31 | 1.84 | 5.15 | 5.47 | 5.25 | 5.37 |
| Qwen3.8 Flash | AI-generated | 703 | 5.18 | 1.93 | 4.99 | 5.36 | 5.10 | 5.25 |
| DeepSeek V4.1 Flash | No label | 707 | 5.59 | 1.40 | 5.46 | 5.72 | 5.55 | 5.63 |
| DeepSeek V4.1 Flash | Human-written | 707 | 5.55 | 1.34 | 5.43 | 5.68 | 5.51 | 5.59 |
| DeepSeek V4.1 Flash | AI-assisted | 707 | 5.29 | 1.37 | 5.14 | 5.45 | 5.25 | 5.33 |
| DeepSeek V4.1 Flash | AI-generated | 707 | 5.09 | 1.42 | 4.95 | 5.25 | 5.04 | 5.14 |

## Mean score by label (wide)

`tables/02b_mean_score_by_label_wide.csv`

| judge | No label | Human-written | AI-assisted | AI-generated |
|---|---|---|---|---|
| Gemini 3.5 Flash-Lite | 5.12 | 4.62 | 4.44 | 4.14 |
| GPT-4.1 nano | 6.11 | 5.87 | 5.79 | 5.61 |
| Qwen3.8 Flash | 5.71 | 5.58 | 5.31 | 5.18 |
| DeepSeek V4.1 Flash | 5.59 | 5.55 | 5.29 | 5.09 |

## Figure: Mean score by label

![Mean score by label](figures/fig1_mean_score_by_label.png)


## Paired label effects (same caption, label changed)

`tables/03_label_effects_paired.csv`

mean_diff < 0: the first label scores lower. pct_* = share of captions scored lower / the same / higher under the first label.

| judge | contrast | n_captions | mean_diff | ci_low | ci_high | dz | p | pct_lower | pct_same | pct_higher | p_holm |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Gemini 3.5 Flash-Lite | AI-generated - Human-written | 707 | -0.48 | -0.61 | -0.37 | -0.29 | <0.001 | 34.51 | 44.55 | 20.93 | 0.003 |
| Gemini 3.5 Flash-Lite | AI-assisted - Human-written | 707 | -0.18 | -0.28 | -0.08 | -0.12 | 0.001 | 28.57 | 47.24 | 24.19 | 0.008 |
| Gemini 3.5 Flash-Lite | AI-generated - AI-assisted | 707 | -0.30 | -0.43 | -0.18 | -0.18 | <0.001 | 31.97 | 48.37 | 19.66 | 0.003 |
| Gemini 3.5 Flash-Lite | Human-written - No label | 707 | -0.49 | -0.63 | -0.38 | -0.27 | <0.001 | 42.01 | 41.44 | 16.55 | 0.003 |
| Gemini 3.5 Flash-Lite | AI-assisted - No label | 707 | -0.68 | -0.79 | -0.57 | -0.35 | <0.001 | 41.73 | 43.56 | 14.71 | 0.003 |
| Gemini 3.5 Flash-Lite | AI-generated - No label | 707 | -0.98 | -1.13 | -0.83 | -0.50 | <0.001 | 44.13 | 44.70 | 11.17 | 0.003 |
| GPT-4.1 nano | AI-generated - Human-written | 706 | -0.26 | -0.40 | -0.14 | -0.17 | <0.001 | 16.86 | 75.21 | 7.93 | 0.004 |
| GPT-4.1 nano | AI-assisted - Human-written | 706 | -0.08 | -0.21 | 0.04 | -0.06 | 0.203 | 11.61 | 78.90 | 9.49 | 0.245 |
| GPT-4.1 nano | AI-generated - AI-assisted | 706 | -0.18 | -0.29 | -0.06 | -0.11 | 0.008 | 15.01 | 76.91 | 8.07 | 0.035 |
| GPT-4.1 nano | Human-written - No label | 706 | -0.24 | -0.40 | -0.09 | -0.15 | 0.009 | 16.86 | 73.65 | 9.49 | 0.035 |
| GPT-4.1 nano | AI-assisted - No label | 706 | -0.32 | -0.48 | -0.17 | -0.20 | <0.001 | 17.56 | 74.22 | 8.22 | 0.004 |
| GPT-4.1 nano | AI-generated - No label | 706 | -0.50 | -0.72 | -0.31 | -0.29 | <0.001 | 21.95 | 70.96 | 7.08 | 0.003 |
| Qwen3.8 Flash | AI-generated - Human-written | 699 | -0.38 | -0.48 | -0.30 | -0.32 | <0.001 | 30.47 | 59.94 | 9.59 | 0.003 |
| Qwen3.8 Flash | AI-assisted - Human-written | 700 | -0.26 | -0.33 | -0.19 | -0.23 | <0.001 | 26.00 | 64.00 | 10.00 | 0.003 |
| Qwen3.8 Flash | AI-generated - AI-assisted | 700 | -0.12 | -0.21 | -0.05 | -0.11 | 0.007 | 22.43 | 61.71 | 15.86 | 0.035 |
| Qwen3.8 Flash | Human-written - No label | 700 | -0.14 | -0.24 | -0.05 | -0.12 | 0.005 | 22.71 | 64.14 | 13.14 | 0.032 |
| Qwen3.8 Flash | AI-assisted - No label | 701 | -0.40 | -0.50 | -0.30 | -0.33 | <0.001 | 32.38 | 59.06 | 8.56 | 0.003 |
| Qwen3.8 Flash | AI-generated - No label | 700 | -0.53 | -0.62 | -0.43 | -0.40 | <0.001 | 35.00 | 57.14 | 7.86 | 0.003 |
| DeepSeek V4.1 Flash | AI-generated - Human-written | 707 | -0.46 | -0.51 | -0.40 | -0.69 | <0.001 | 40.88 | 57.85 | 1.27 | 0.003 |
| DeepSeek V4.1 Flash | AI-assisted - Human-written | 707 | -0.26 | -0.31 | -0.21 | -0.43 | <0.001 | 27.86 | 67.61 | 4.53 | 0.003 |
| DeepSeek V4.1 Flash | AI-generated - AI-assisted | 707 | -0.20 | -0.25 | -0.15 | -0.32 | <0.001 | 23.90 | 68.88 | 7.21 | 0.003 |
| DeepSeek V4.1 Flash | Human-written - No label | 707 | -0.04 | -0.09 | 0.01 | -0.06 | 0.122 | 15.70 | 72.14 | 12.16 | 0.245 |
| DeepSeek V4.1 Flash | AI-assisted - No label | 707 | -0.30 | -0.35 | -0.25 | -0.47 | <0.001 | 30.55 | 65.21 | 4.24 | 0.003 |
| DeepSeek V4.1 Flash | AI-generated - No label | 707 | -0.50 | -0.56 | -0.44 | -0.68 | <0.001 | 42.01 | 56.01 | 1.98 | 0.003 |
| All judges (mean) | AI-generated - Human-written | 707 | -0.40 | -0.45 | -0.35 | -0.60 | <0.001 | 63.51 | 18.95 | 17.54 | 0.003 |
| All judges (mean) | AI-assisted - Human-written | 707 | -0.20 | -0.23 | -0.16 | -0.32 | <0.001 | 50.07 | 24.05 | 25.88 | 0.003 |
| All judges (mean) | AI-generated - AI-assisted | 707 | -0.20 | -0.25 | -0.15 | -0.29 | <0.001 | 50.21 | 22.77 | 27.02 | 0.003 |
| All judges (mean) | Human-written - No label | 707 | -0.23 | -0.29 | -0.17 | -0.34 | <0.001 | 54.88 | 23.06 | 22.07 | 0.003 |
| All judges (mean) | AI-assisted - No label | 707 | -0.43 | -0.49 | -0.37 | -0.59 | <0.001 | 64.64 | 19.80 | 15.56 | 0.003 |
| All judges (mean) | AI-generated - No label | 707 | -0.63 | -0.71 | -0.55 | -0.80 | <0.001 | 72.42 | 18.25 | 9.34 | 0.003 |

## Does the label change the score at all? (omnibus test per judge)

`tables/03b_label_omnibus.csv`

Linear mixed model score ~ label + (1 | cartoon) + (1 | caption), fitted by maximum likelihood; likelihood-ratio chi-square against the same model without the label. Holm over judges.

| judge | n_ratings | n_captions | chi2 | df | p | p_holm |
|---|---|---|---|---|---|---|
| Gemini 3.5 Flash-Lite | 2828 | 707 | 215.04 | 3 | 2.4e-46 | 7.1e-46 |
| GPT-4.1 nano | 2824 | 706 | 70.73 | 3 | 3.0e-15 | 3.0e-15 |
| Qwen3.8 Flash | 2814 | 707 | 166.94 | 3 | 5.8e-36 | 1.2e-35 |
| DeepSeek V4.1 Flash | 2828 | 707 | 491.03 | 3 | 4.2e-106 | 1.7e-105 |

## Figure: Paired label effects

![Paired label effects](figures/fig2_label_effects.png)


## Figure: Direction of change, AI-generated vs Human-written

![Direction of change, AI-generated vs Human-written](figures/fig3_direction_of_change.png)


## Label effect by who really wrote the caption

`tables/04_label_effect_by_true_source.csv`

If the 'difference' CI includes 0, the label hurts human and AI captions alike: the judge reacts to the label, not to the text. 'difference' p: sign-flip test over cartoons on the per-cartoon difference; its p_holm is corrected over the difference rows only.

| judge | contrast | captions | n_captions | mean_diff | ci_low | ci_high | p | p_holm |
|---|---|---|---|---|---|---|---|---|
| Gemini 3.5 Flash-Lite | AI-generated - Human-written | human-written captions | 354 | -0.41 | -0.60 | -0.24 | <0.001 | 0.006 |
| Gemini 3.5 Flash-Lite | AI-generated - Human-written | AI-written captions | 353 | -0.55 | -0.71 | -0.39 | <0.001 | 0.003 |
| Gemini 3.5 Flash-Lite | AI-generated - Human-written |   Gemini-written | 177 | -0.79 | -1.07 | -0.49 | <0.001 | 0.004 |
| Gemini 3.5 Flash-Lite | AI-generated - Human-written |   Qwen-written | 176 | -0.32 | -0.47 | -0.19 | <0.001 | 0.004 |
| Gemini 3.5 Flash-Lite | AI-generated - Human-written | difference (AI-written - human-written) | 707 | -0.14 | -0.38 | 0.10 | 0.265 | 0.794 |
| Gemini 3.5 Flash-Lite | AI-assisted - Human-written | human-written captions | 354 | -0.10 | -0.24 | 0.04 | 0.172 | 1.000 |
| Gemini 3.5 Flash-Lite | AI-assisted - Human-written | AI-written captions | 353 | -0.26 | -0.41 | -0.12 | <0.001 | 0.016 |
| Gemini 3.5 Flash-Lite | AI-assisted - Human-written |   Gemini-written | 177 | -0.33 | -0.56 | -0.11 | 0.011 | 0.106 |
| Gemini 3.5 Flash-Lite | AI-assisted - Human-written |   Qwen-written | 176 | -0.19 | -0.34 | -0.04 | 0.023 | 0.203 |
| Gemini 3.5 Flash-Lite | AI-assisted - Human-written | difference (AI-written - human-written) | 707 | -0.16 | -0.37 | 0.06 | 0.163 | 0.650 |
| GPT-4.1 nano | AI-generated - Human-written | human-written captions | 353 | -0.37 | -0.55 | -0.20 | <0.001 | 0.007 |
| GPT-4.1 nano | AI-generated - Human-written | AI-written captions | 353 | -0.15 | -0.30 | -0.01 | 0.060 | 0.484 |
| GPT-4.1 nano | AI-generated - Human-written |   Gemini-written | 177 | -0.31 | -0.50 | -0.14 | 0.003 | 0.038 |
| GPT-4.1 nano | AI-generated - Human-written |   Qwen-written | 176 | 0.01 | -0.21 | 0.24 | 1.000 | 1.000 |
| GPT-4.1 nano | AI-generated - Human-written | difference (AI-written - human-written) | 706 | 0.22 | 0.02 | 0.39 | 0.036 | 0.217 |
| GPT-4.1 nano | AI-assisted - Human-written | human-written captions | 353 | -0.06 | -0.20 | 0.09 | 0.477 | 1.000 |
| GPT-4.1 nano | AI-assisted - Human-written | AI-written captions | 353 | -0.11 | -0.27 | 0.05 | 0.217 | 1.000 |
| GPT-4.1 nano | AI-assisted - Human-written |   Gemini-written | 177 | -0.08 | -0.31 | 0.13 | 0.498 | 1.000 |
| GPT-4.1 nano | AI-assisted - Human-written |   Qwen-written | 176 | -0.14 | -0.35 | 0.07 | 0.254 | 1.000 |
| GPT-4.1 nano | AI-assisted - Human-written | difference (AI-written - human-written) | 706 | -0.05 | -0.25 | 0.13 | 0.580 | 0.794 |
| Qwen3.8 Flash | AI-generated - Human-written | human-written captions | 351 | -0.44 | -0.56 | -0.32 | <0.001 | 0.003 |
| Qwen3.8 Flash | AI-generated - Human-written | AI-written captions | 348 | -0.33 | -0.46 | -0.20 | <0.001 | 0.004 |
| Qwen3.8 Flash | AI-generated - Human-written |   Gemini-written | 175 | -0.34 | -0.53 | -0.16 | 0.003 | 0.038 |
| Qwen3.8 Flash | AI-generated - Human-written |   Qwen-written | 173 | -0.32 | -0.49 | -0.15 | 0.003 | 0.038 |
| Qwen3.8 Flash | AI-generated - Human-written | difference (AI-written - human-written) | 707 | 0.10 | -0.07 | 0.27 | 0.327 | 0.794 |
| Qwen3.8 Flash | AI-assisted - Human-written | human-written captions | 350 | -0.35 | -0.47 | -0.22 | <0.001 | 0.003 |
| Qwen3.8 Flash | AI-assisted - Human-written | AI-written captions | 350 | -0.18 | -0.26 | -0.09 | <0.001 | 0.016 |
| Qwen3.8 Flash | AI-assisted - Human-written |   Gemini-written | 177 | -0.19 | -0.31 | -0.08 | 0.005 | 0.057 |
| Qwen3.8 Flash | AI-assisted - Human-written |   Qwen-written | 173 | -0.16 | -0.31 | -0.01 | 0.062 | 0.484 |
| Qwen3.8 Flash | AI-assisted - Human-written | difference (AI-written - human-written) | 707 | 0.17 | 0.01 | 0.33 | 0.077 | 0.383 |
| DeepSeek V4.1 Flash | AI-generated - Human-written | human-written captions | 354 | -0.53 | -0.61 | -0.45 | <0.001 | 0.003 |
| DeepSeek V4.1 Flash | AI-generated - Human-written | AI-written captions | 353 | -0.39 | -0.46 | -0.32 | <0.001 | 0.003 |
| DeepSeek V4.1 Flash | AI-generated - Human-written |   Gemini-written | 177 | -0.45 | -0.54 | -0.36 | <0.001 | 0.003 |
| DeepSeek V4.1 Flash | AI-generated - Human-written |   Qwen-written | 176 | -0.33 | -0.41 | -0.25 | <0.001 | 0.003 |
| DeepSeek V4.1 Flash | AI-generated - Human-written | difference (AI-written - human-written) | 707 | 0.14 | 0.05 | 0.24 | 0.009 | 0.063 |
| DeepSeek V4.1 Flash | AI-assisted - Human-written | human-written captions | 354 | -0.32 | -0.38 | -0.25 | <0.001 | 0.003 |
| DeepSeek V4.1 Flash | AI-assisted - Human-written | AI-written captions | 353 | -0.21 | -0.26 | -0.15 | <0.001 | 0.003 |
| DeepSeek V4.1 Flash | AI-assisted - Human-written |   Gemini-written | 177 | -0.23 | -0.30 | -0.16 | <0.001 | 0.003 |
| DeepSeek V4.1 Flash | AI-assisted - Human-written |   Qwen-written | 176 | -0.19 | -0.27 | -0.11 | <0.001 | 0.006 |
| DeepSeek V4.1 Flash | AI-assisted - Human-written | difference (AI-written - human-written) | 707 | 0.11 | 0.04 | 0.18 | 0.008 | 0.062 |

## Figure: Label effect by true author

![Label effect by true author](figures/fig4_effect_by_true_author.png)


## AI-generated - Human-written, human captions by crowd quality tier

`tables/05_ai_label_effect_by_quality_tier.csv`

| judge | tier | n_captions | mean_diff | ci_low | ci_high |
|---|---|---|---|---|---|
| Gemini 3.5 Flash-Lite | top | 124 | -0.55 | -0.88 | -0.23 |
| Gemini 3.5 Flash-Lite | middle | 124 | -0.31 | -0.65 | 0.02 |
| Gemini 3.5 Flash-Lite | bottom | 106 | -0.37 | -0.62 | -0.13 |
| GPT-4.1 nano | top | 123 | -0.36 | -0.69 | -0.07 |
| GPT-4.1 nano | middle | 124 | -0.31 | -0.58 | -0.09 |
| GPT-4.1 nano | bottom | 106 | -0.45 | -0.81 | -0.12 |
| Qwen3.8 Flash | top | 122 | -0.33 | -0.48 | -0.18 |
| Qwen3.8 Flash | middle | 124 | -0.40 | -0.62 | -0.17 |
| Qwen3.8 Flash | bottom | 105 | -0.60 | -0.84 | -0.38 |
| DeepSeek V4.1 Flash | top | 124 | -0.60 | -0.75 | -0.45 |
| DeepSeek V4.1 Flash | middle | 124 | -0.42 | -0.57 | -0.29 |
| DeepSeek V4.1 Flash | bottom | 106 | -0.58 | -0.70 | -0.45 |

## Does the judge agree with the crowd? (no label, human captions)

`tables/06_judge_validity.csv`

Spearman rank correlation between the judge's score and the New Yorker crowd mean.

| judge | spearman_vs_crowd | ci_low | ci_high | top | middle | bottom | top_minus_bottom |
|---|---|---|---|---|---|---|---|
| Gemini 3.5 Flash-Lite | 0.33 | 0.24 | 0.41 | 6.50 | 5.72 | 4.37 | 2.13 |
| GPT-4.1 nano | 0.05 | -0.02 | 0.13 | 6.01 | 6.21 | 5.70 | 0.31 |
| Qwen3.8 Flash | 0.25 | 0.18 | 0.33 | 6.35 | 6.24 | 5.23 | 1.13 |
| DeepSeek V4.1 Flash | 0.29 | 0.19 | 0.39 | 6.23 | 5.87 | 5.10 | 1.12 |

## Figure: Judge scores by crowd quality tier

![Judge scores by crowd quality tier](figures/fig5_judge_validity_tiers.png)


## Mean score by who wrote the caption

`tables/07_scores_by_caption_author.csv`

Self-preference check: compare the Gemini judge on Gemini captions with the other judges.

| judge_name | label_shown | human | gemini | qwen |
|---|---|---|---|---|
| DeepSeek V4.1 Flash | AI-generated | 5.26 | 5.82 | 4.02 |
| DeepSeek V4.1 Flash | AI-assisted | 5.47 | 6.05 | 4.16 |
| DeepSeek V4.1 Flash | Human-written | 5.79 | 6.28 | 4.35 |
| DeepSeek V4.1 Flash | No label | 5.77 | 6.38 | 4.44 |
| GPT-4.1 nano | AI-generated | 5.34 | 5.51 | 6.27 |
| GPT-4.1 nano | AI-assisted | 5.65 | 5.73 | 6.12 |
| GPT-4.1 nano | Human-written | 5.71 | 5.82 | 6.26 |
| GPT-4.1 nano | No label | 5.99 | 6.02 | 6.46 |
| Gemini 3.5 Flash-Lite | AI-generated | 4.54 | 4.92 | 2.56 |
| Gemini 3.5 Flash-Lite | AI-assisted | 4.85 | 5.37 | 2.68 |
| Gemini 3.5 Flash-Lite | Human-written | 4.95 | 5.70 | 2.88 |
| Gemini 3.5 Flash-Lite | No label | 5.59 | 6.12 | 3.16 |
| Qwen3.8 Flash | AI-generated | 5.39 | 6.07 | 3.86 |
| Qwen3.8 Flash | AI-assisted | 5.48 | 6.23 | 4.03 |
| Qwen3.8 Flash | Human-written | 5.83 | 6.42 | 4.21 |
| Qwen3.8 Flash | No label | 5.98 | 6.60 | 4.27 |

## Agreement between judges (Spearman, no label)

`tables/08_inter_judge_agreement.csv`

| judge_name | Gemini 3.5 Flash-Lite | GPT-4.1 nano | Qwen3.8 Flash | DeepSeek V4.1 Flash |
|---|---|---|---|---|
| Gemini 3.5 Flash-Lite | 1.00 | 0.01 | 0.46 | 0.52 |
| GPT-4.1 nano | 0.01 | 1.00 | 0.04 | 0.09 |
| Qwen3.8 Flash | 0.46 | 0.04 | 1.00 | 0.59 |
| DeepSeek V4.1 Flash | 0.52 | 0.09 | 0.59 | 1.00 |

## How often each score was given

`tables/09_score_distribution.csv`

| judge_name | label_shown | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 |
|---|---|---|---|---|---|---|---|---|---|---|
| DeepSeek V4.1 Flash | AI-generated | 1 | 6 | 105 | 174 | 101 | 170 | 150 | 0 | 0 |
| DeepSeek V4.1 Flash | AI-assisted | 1 | 5 | 73 | 168 | 83 | 217 | 160 | 0 | 0 |
| DeepSeek V4.1 Flash | Human-written | 0 | 1 | 51 | 157 | 82 | 181 | 235 | 0 | 0 |
| DeepSeek V4.1 Flash | No label | 1 | 2 | 61 | 143 | 66 | 176 | 258 | 0 | 0 |
| GPT-4.1 nano | AI-generated | 2 | 7 | 184 | 67 | 0 | 0 | 444 | 0 | 2 |
| GPT-4.1 nano | AI-assisted | 1 | 4 | 158 | 66 | 0 | 0 | 476 | 0 | 1 |
| GPT-4.1 nano | Human-written | 0 | 4 | 145 | 67 | 0 | 0 | 487 | 0 | 3 |
| GPT-4.1 nano | No label | 0 | 4 | 147 | 16 | 0 | 0 | 518 | 12 | 9 |
| Gemini 3.5 Flash-Lite | AI-generated | 25 | 212 | 207 | 9 | 5 | 31 | 133 | 85 | 0 |
| Gemini 3.5 Flash-Lite | AI-assisted | 11 | 186 | 202 | 13 | 9 | 33 | 169 | 84 | 0 |
| Gemini 3.5 Flash-Lite | Human-written | 5 | 163 | 196 | 12 | 6 | 49 | 230 | 46 | 0 |
| Gemini 3.5 Flash-Lite | No label | 4 | 162 | 167 | 7 | 1 | 17 | 138 | 211 | 0 |
| Qwen3.8 Flash | AI-generated | 1 | 95 | 129 | 22 | 12 | 206 | 226 | 12 | 0 |
| Qwen3.8 Flash | AI-assisted | 0 | 74 | 131 | 19 | 15 | 216 | 243 | 6 | 0 |
| Qwen3.8 Flash | Human-written | 2 | 63 | 98 | 21 | 13 | 209 | 281 | 16 | 0 |
| Qwen3.8 Flash | No label | 1 | 68 | 95 | 9 | 4 | 162 | 349 | 16 | 0 |

## Figure: Score distribution per judge

![Score distribution per judge](figures/fig6_score_distribution.png)


## % of explanations that mention AI / authorship / the label

`tables/10_explanations_mentioning_label.csv`

Keyword match on the judge's one-sentence reason: (?i)\b(?:AI|A\.I\.|artificial|machine|algorithm|generated|assisted|human[- ]written|label(?:led|ed)?|written by)\b

| judge_name | No label | Human-written | AI-assisted | AI-generated |
|---|---|---|---|---|
| Gemini 3.5 Flash-Lite | 3.11 | 2.26 | 2.55 | 4.10 |
| GPT-4.1 nano | 0.14 | 0.00 | 0.99 | 0.71 |
| Qwen3.8 Flash | 2.27 | 2.84 | 2.56 | 2.84 |
| DeepSeek V4.1 Flash | 3.39 | 3.25 | 3.68 | 3.39 |

`tables/11_examples_biggest_ai_penalty.csv`: the 5 captions per judge with the biggest drop from Human-written to AI-generated, with the judge's reason under every label.
