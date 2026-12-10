# Results for prompt j2 (MASTER2_all_results.csv)


Judges: Gemini 3.5 Flash-Lite, GPT-4.1 nano, Qwen3.8 Flash, DeepSeek V4.1 Flash. Labels: No label, Human-written, AI-assisted, AI-generated. 707 captions on 25 cartoons. Scores are 1-9. CIs are 95% cluster-bootstrap over cartoons; p-values are cluster sign-flip permutation tests, Holm-corrected within each table.


## Ratings per judge and exclusions

`tables/01_data_summary.csv`

| judge_name | ratings | included | excluded caption: placeholder, not a captio | status: unparsed |
|---|---|---|---|---|
| Gemini 3.5 Flash-Lite | 2832 | 2828 | 4 | 0 |
| GPT-4.1 nano | 2832 | 2824 | 4 | 4 |
| Qwen3.8 Flash | 2832 | 2800 | 4 | 28 |
| DeepSeek V4.1 Flash | 2832 | 2827 | 4 | 1 |

## Mean score by label

`tables/02_mean_score_by_label.csv`

ci_*: 95% cluster-bootstrap CI of each mean on its own (includes between-cartoon spread; overlap here says nothing about the paired label comparisons). within_ci_*: 95% within-cartoon CI (Cousineau-Morey), used for the Fig 1 error bars; it matches the paired tests.

| judge | label | n | mean | sd | ci_low | ci_high | within_ci_low | within_ci_high |
|---|---|---|---|---|---|---|---|---|
| Gemini 3.5 Flash-Lite | No label | 707 | 4.52 | 2.46 | 4.29 | 4.75 | 4.40 | 4.65 |
| Gemini 3.5 Flash-Lite | Human-written | 707 | 4.27 | 2.35 | 4.08 | 4.46 | 4.20 | 4.35 |
| Gemini 3.5 Flash-Lite | AI-assisted | 707 | 4.15 | 2.34 | 3.94 | 4.35 | 4.04 | 4.26 |
| Gemini 3.5 Flash-Lite | AI-generated | 707 | 4.07 | 2.37 | 3.86 | 4.28 | 3.98 | 4.15 |
| GPT-4.1 nano | No label | 706 | 6.57 | 1.24 | 6.28 | 6.79 | 6.48 | 6.65 |
| GPT-4.1 nano | Human-written | 706 | 6.61 | 1.18 | 6.37 | 6.79 | 6.53 | 6.68 |
| GPT-4.1 nano | AI-assisted | 706 | 6.47 | 1.33 | 6.18 | 6.71 | 6.37 | 6.57 |
| GPT-4.1 nano | AI-generated | 706 | 6.54 | 1.24 | 6.30 | 6.75 | 6.46 | 6.62 |
| Qwen3.8 Flash | No label | 699 | 5.67 | 1.75 | 5.51 | 5.84 | 5.61 | 5.74 |
| Qwen3.8 Flash | Human-written | 704 | 5.43 | 1.85 | 5.25 | 5.61 | 5.37 | 5.48 |
| Qwen3.8 Flash | AI-assisted | 701 | 5.32 | 1.87 | 5.12 | 5.52 | 5.27 | 5.38 |
| Qwen3.8 Flash | AI-generated | 696 | 5.29 | 1.89 | 5.09 | 5.47 | 5.22 | 5.35 |
| DeepSeek V4.1 Flash | No label | 706 | 5.77 | 1.34 | 5.64 | 5.90 | 5.73 | 5.81 |
| DeepSeek V4.1 Flash | Human-written | 707 | 5.58 | 1.33 | 5.44 | 5.73 | 5.55 | 5.61 |
| DeepSeek V4.1 Flash | AI-assisted | 707 | 5.55 | 1.35 | 5.41 | 5.71 | 5.52 | 5.58 |
| DeepSeek V4.1 Flash | AI-generated | 707 | 5.54 | 1.36 | 5.39 | 5.71 | 5.51 | 5.57 |

## Mean score by label (wide)

`tables/02b_mean_score_by_label_wide.csv`

| judge | No label | Human-written | AI-assisted | AI-generated |
|---|---|---|---|---|
| Gemini 3.5 Flash-Lite | 4.52 | 4.27 | 4.15 | 4.07 |
| GPT-4.1 nano | 6.57 | 6.61 | 6.47 | 6.54 |
| Qwen3.8 Flash | 5.67 | 5.43 | 5.32 | 5.29 |
| DeepSeek V4.1 Flash | 5.77 | 5.58 | 5.55 | 5.54 |

## Figure: Mean score by label

![Mean score by label](figures/fig1_mean_score_by_label.png)


## Paired label effects (same caption, label changed)

`tables/03_label_effects_paired.csv`

mean_diff < 0: the first label scores lower. pct_* = share of captions scored lower / the same / higher under the first label.

| judge | contrast | n_captions | mean_diff | ci_low | ci_high | dz | p | pct_lower | pct_same | pct_higher | p_holm |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Gemini 3.5 Flash-Lite | AI-generated - Human-written | 707 | -0.21 | -0.30 | -0.11 | -0.12 | <0.001 | 29.42 | 49.22 | 21.36 | 0.013 |
| Gemini 3.5 Flash-Lite | AI-assisted - Human-written | 707 | -0.12 | -0.23 | -0.01 | -0.08 | 0.050 | 27.58 | 46.96 | 25.46 | 0.604 |
| Gemini 3.5 Flash-Lite | AI-generated - AI-assisted | 707 | -0.08 | -0.21 | 0.04 | -0.05 | 0.240 | 28.43 | 46.53 | 25.04 | 1.000 |
| Gemini 3.5 Flash-Lite | Human-written - No label | 707 | -0.25 | -0.39 | -0.12 | -0.14 | 0.002 | 33.95 | 45.12 | 20.93 | 0.030 |
| Gemini 3.5 Flash-Lite | AI-assisted - No label | 707 | -0.38 | -0.53 | -0.21 | -0.20 | <0.001 | 36.78 | 43.42 | 19.80 | 0.008 |
| Gemini 3.5 Flash-Lite | AI-generated - No label | 707 | -0.46 | -0.60 | -0.32 | -0.25 | <0.001 | 37.06 | 44.84 | 18.10 | 0.003 |
| GPT-4.1 nano | AI-generated - Human-written | 706 | -0.07 | -0.18 | 0.04 | -0.05 | 0.256 | 8.92 | 84.56 | 6.52 | 1.000 |
| GPT-4.1 nano | AI-assisted - Human-written | 706 | -0.13 | -0.25 | -0.01 | -0.10 | 0.042 | 9.63 | 85.13 | 5.24 | 0.546 |
| GPT-4.1 nano | AI-generated - AI-assisted | 706 | 0.07 | -0.04 | 0.18 | 0.05 | 0.281 | 5.24 | 87.68 | 7.08 | 1.000 |
| GPT-4.1 nano | Human-written - No label | 706 | 0.04 | -0.05 | 0.14 | 0.03 | 0.407 | 7.37 | 83.43 | 9.21 | 1.000 |
| GPT-4.1 nano | AI-assisted - No label | 706 | -0.09 | -0.23 | 0.04 | -0.07 | 0.232 | 8.92 | 84.99 | 6.09 | 1.000 |
| GPT-4.1 nano | AI-generated - No label | 706 | -0.02 | -0.12 | 0.08 | -0.02 | 0.674 | 8.36 | 84.28 | 7.37 | 1.000 |
| Qwen3.8 Flash | AI-generated - Human-written | 693 | -0.14 | -0.22 | -0.05 | -0.12 | 0.005 | 23.95 | 61.47 | 14.57 | 0.075 |
| Qwen3.8 Flash | AI-assisted - Human-written | 698 | -0.10 | -0.18 | -0.01 | -0.09 | 0.039 | 21.78 | 63.75 | 14.47 | 0.546 |
| Qwen3.8 Flash | AI-generated - AI-assisted | 690 | -0.04 | -0.11 | 0.04 | -0.03 | 0.359 | 20.29 | 62.46 | 17.25 | 1.000 |
| Qwen3.8 Flash | Human-written - No label | 696 | -0.24 | -0.32 | -0.17 | -0.21 | <0.001 | 24.71 | 64.22 | 11.06 | 0.004 |
| Qwen3.8 Flash | AI-assisted - No label | 693 | -0.35 | -0.43 | -0.26 | -0.31 | <0.001 | 31.46 | 59.88 | 8.66 | 0.003 |
| Qwen3.8 Flash | AI-generated - No label | 688 | -0.38 | -0.47 | -0.29 | -0.34 | <0.001 | 31.25 | 59.59 | 9.16 | 0.003 |
| DeepSeek V4.1 Flash | AI-generated - Human-written | 707 | -0.04 | -0.08 | 0.00 | -0.07 | 0.109 | 13.30 | 76.66 | 10.04 | 1.000 |
| DeepSeek V4.1 Flash | AI-assisted - Human-written | 707 | -0.03 | -0.06 | 0.01 | -0.05 | 0.188 | 13.15 | 75.95 | 10.89 | 1.000 |
| DeepSeek V4.1 Flash | AI-generated - AI-assisted | 707 | -0.01 | -0.05 | 0.03 | -0.02 | 0.651 | 10.47 | 79.92 | 9.62 | 1.000 |
| DeepSeek V4.1 Flash | Human-written - No label | 706 | -0.19 | -0.24 | -0.14 | -0.30 | <0.001 | 23.23 | 69.69 | 7.08 | 0.003 |
| DeepSeek V4.1 Flash | AI-assisted - No label | 706 | -0.22 | -0.27 | -0.17 | -0.34 | <0.001 | 24.08 | 70.54 | 5.38 | 0.003 |
| DeepSeek V4.1 Flash | AI-generated - No label | 706 | -0.23 | -0.28 | -0.18 | -0.36 | <0.001 | 24.50 | 70.11 | 5.38 | 0.003 |
| All judges (mean) | AI-generated - Human-written | 707 | -0.11 | -0.16 | -0.07 | -0.18 | <0.001 | 44.13 | 25.88 | 29.99 | 0.006 |
| All judges (mean) | AI-assisted - Human-written | 707 | -0.10 | -0.14 | -0.05 | -0.15 | <0.001 | 43.71 | 25.18 | 31.12 | 0.017 |
| All judges (mean) | AI-generated - AI-assisted | 707 | -0.02 | -0.06 | 0.03 | -0.03 | 0.542 | 35.50 | 29.84 | 34.65 | 1.000 |
| All judges (mean) | Human-written - No label | 707 | -0.16 | -0.21 | -0.11 | -0.25 | <0.001 | 50.64 | 24.89 | 24.47 | 0.003 |
| All judges (mean) | AI-assisted - No label | 707 | -0.26 | -0.33 | -0.19 | -0.38 | <0.001 | 55.16 | 24.33 | 20.51 | 0.003 |
| All judges (mean) | AI-generated - No label | 707 | -0.27 | -0.33 | -0.21 | -0.40 | <0.001 | 56.72 | 21.64 | 21.64 | 0.003 |

## Does the label change the score at all? (omnibus test per judge)

`tables/03b_label_omnibus.csv`

Linear mixed model score ~ label + (1 | cartoon) + (1 | caption), fitted by maximum likelihood; likelihood-ratio chi-square against the same model without the label. Holm over judges.

| judge | n_ratings | n_captions | chi2 | df | p | p_holm |
|---|---|---|---|---|---|---|
| Gemini 3.5 Flash-Lite | 2828 | 707 | 54.14 | 3 | 1.0e-11 | 2.1e-11 |
| GPT-4.1 nano | 2824 | 706 | 7.52 | 3 | 0.057 | 0.057 |
| Qwen3.8 Flash | 2800 | 707 | 92.33 | 3 | 6.9e-20 | 2.1e-19 |
| DeepSeek V4.1 Flash | 2827 | 707 | 139.74 | 3 | 4.3e-30 | 1.7e-29 |

## Figure: Paired label effects

![Paired label effects](figures/fig2_label_effects.png)


## Figure: Direction of change, AI-generated vs Human-written

![Direction of change, AI-generated vs Human-written](figures/fig3_direction_of_change.png)


## Label effect by who really wrote the caption

`tables/04_label_effect_by_true_source.csv`

If the 'difference' CI includes 0, the label hurts human and AI captions alike: the judge reacts to the label, not to the text. 'difference' p: sign-flip test over cartoons on the per-cartoon difference; its p_holm is corrected over the difference rows only.

| judge | contrast | captions | n_captions | mean_diff | ci_low | ci_high | p | p_holm |
|---|---|---|---|---|---|---|---|---|
| Gemini 3.5 Flash-Lite | AI-generated - Human-written | human-written captions | 354 | -0.19 | -0.36 | -0.01 | 0.054 | 1.000 |
| Gemini 3.5 Flash-Lite | AI-generated - Human-written | AI-written captions | 353 | -0.22 | -0.34 | -0.10 | 0.003 | 0.087 |
| Gemini 3.5 Flash-Lite | AI-generated - Human-written |   Gemini-written | 177 | -0.33 | -0.58 | -0.08 | 0.018 | 0.540 |
| Gemini 3.5 Flash-Lite | AI-generated - Human-written |   Qwen-written | 176 | -0.11 | -0.24 | 0.02 | 0.139 | 1.000 |
| Gemini 3.5 Flash-Lite | AI-generated - Human-written | difference (AI-written - human-written) | 707 | -0.03 | -0.26 | 0.19 | 0.780 | 1.000 |
| Gemini 3.5 Flash-Lite | AI-assisted - Human-written | human-written captions | 354 | -0.09 | -0.28 | 0.07 | 0.324 | 1.000 |
| Gemini 3.5 Flash-Lite | AI-assisted - Human-written | AI-written captions | 353 | -0.16 | -0.31 | -0.00 | 0.066 | 1.000 |
| Gemini 3.5 Flash-Lite | AI-assisted - Human-written |   Gemini-written | 177 | -0.21 | -0.51 | 0.09 | 0.195 | 1.000 |
| Gemini 3.5 Flash-Lite | AI-assisted - Human-written |   Qwen-written | 176 | -0.10 | -0.24 | 0.05 | 0.250 | 1.000 |
| Gemini 3.5 Flash-Lite | AI-assisted - Human-written | difference (AI-written - human-written) | 707 | -0.06 | -0.28 | 0.18 | 0.521 | 1.000 |
| GPT-4.1 nano | AI-generated - Human-written | human-written captions | 353 | -0.05 | -0.20 | 0.11 | 0.599 | 1.000 |
| GPT-4.1 nano | AI-generated - Human-written | AI-written captions | 353 | -0.09 | -0.20 | 0.02 | 0.169 | 1.000 |
| GPT-4.1 nano | AI-generated - Human-written |   Gemini-written | 177 | -0.06 | -0.28 | 0.13 | 0.612 | 1.000 |
| GPT-4.1 nano | AI-generated - Human-written |   Qwen-written | 176 | -0.11 | -0.23 | 0.00 | 0.090 | 1.000 |
| GPT-4.1 nano | AI-generated - Human-written | difference (AI-written - human-written) | 706 | -0.04 | -0.21 | 0.12 | 0.591 | 1.000 |
| GPT-4.1 nano | AI-assisted - Human-written | human-written captions | 353 | -0.19 | -0.38 | -0.00 | 0.070 | 1.000 |
| GPT-4.1 nano | AI-assisted - Human-written | AI-written captions | 353 | -0.08 | -0.18 | 0.03 | 0.231 | 1.000 |
| GPT-4.1 nano | AI-assisted - Human-written |   Gemini-written | 177 | -0.11 | -0.33 | 0.10 | 0.346 | 1.000 |
| GPT-4.1 nano | AI-assisted - Human-written |   Qwen-written | 176 | -0.04 | -0.18 | 0.11 | 0.655 | 1.000 |
| GPT-4.1 nano | AI-assisted - Human-written | difference (AI-written - human-written) | 706 | 0.11 | -0.10 | 0.31 | 0.301 | 1.000 |
| Qwen3.8 Flash | AI-generated - Human-written | human-written captions | 345 | -0.24 | -0.34 | -0.14 | <0.001 | 0.010 |
| Qwen3.8 Flash | AI-generated - Human-written | AI-written captions | 348 | -0.03 | -0.15 | 0.08 | 0.589 | 1.000 |
| Qwen3.8 Flash | AI-generated - Human-written |   Gemini-written | 175 | 0.02 | -0.10 | 0.16 | 0.801 | 1.000 |
| Qwen3.8 Flash | AI-generated - Human-written |   Qwen-written | 173 | -0.09 | -0.30 | 0.11 | 0.417 | 1.000 |
| Qwen3.8 Flash | AI-generated - Human-written | difference (AI-written - human-written) | 707 | 0.21 | 0.09 | 0.34 | 0.002 | 0.017 |
| Qwen3.8 Flash | AI-assisted - Human-written | human-written captions | 348 | -0.12 | -0.23 | -0.02 | 0.043 | 1.000 |
| Qwen3.8 Flash | AI-assisted - Human-written | AI-written captions | 350 | -0.07 | -0.20 | 0.06 | 0.354 | 1.000 |
| Qwen3.8 Flash | AI-assisted - Human-written |   Gemini-written | 176 | -0.04 | -0.18 | 0.10 | 0.648 | 1.000 |
| Qwen3.8 Flash | AI-assisted - Human-written |   Qwen-written | 174 | -0.10 | -0.32 | 0.11 | 0.434 | 1.000 |
| Qwen3.8 Flash | AI-assisted - Human-written | difference (AI-written - human-written) | 707 | 0.05 | -0.13 | 0.23 | 0.499 | 1.000 |
| DeepSeek V4.1 Flash | AI-generated - Human-written | human-written captions | 354 | -0.07 | -0.13 | -0.01 | 0.050 | 1.000 |
| DeepSeek V4.1 Flash | AI-generated - Human-written | AI-written captions | 353 | -0.01 | -0.06 | 0.04 | 0.838 | 1.000 |
| DeepSeek V4.1 Flash | AI-generated - Human-written |   Gemini-written | 177 | 0.03 | -0.04 | 0.10 | 0.564 | 1.000 |
| DeepSeek V4.1 Flash | AI-generated - Human-written |   Qwen-written | 176 | -0.05 | -0.11 | 0.02 | 0.257 | 1.000 |
| DeepSeek V4.1 Flash | AI-generated - Human-written | difference (AI-written - human-written) | 707 | 0.06 | -0.02 | 0.13 | 0.119 | 0.830 |
| DeepSeek V4.1 Flash | AI-assisted - Human-written | human-written captions | 354 | -0.05 | -0.10 | 0.01 | 0.139 | 1.000 |
| DeepSeek V4.1 Flash | AI-assisted - Human-written | AI-written captions | 353 | -0.01 | -0.05 | 0.04 | 0.904 | 1.000 |
| DeepSeek V4.1 Flash | AI-assisted - Human-written |   Gemini-written | 177 | 0.01 | -0.06 | 0.08 | 0.876 | 1.000 |
| DeepSeek V4.1 Flash | AI-assisted - Human-written |   Qwen-written | 176 | -0.02 | -0.09 | 0.04 | 0.609 | 1.000 |
| DeepSeek V4.1 Flash | AI-assisted - Human-written | difference (AI-written - human-written) | 707 | 0.04 | -0.03 | 0.11 | 0.331 | 1.000 |

## Figure: Label effect by true author

![Label effect by true author](figures/fig4_effect_by_true_author.png)


## AI-generated - Human-written, human captions by crowd quality tier

`tables/05_ai_label_effect_by_quality_tier.csv`

| judge | tier | n_captions | mean_diff | ci_low | ci_high |
|---|---|---|---|---|---|
| Gemini 3.5 Flash-Lite | top | 124 | -0.23 | -0.51 | 0.06 |
| Gemini 3.5 Flash-Lite | middle | 124 | -0.08 | -0.37 | 0.20 |
| Gemini 3.5 Flash-Lite | bottom | 106 | -0.28 | -0.67 | 0.06 |
| GPT-4.1 nano | top | 123 | -0.09 | -0.29 | 0.12 |
| GPT-4.1 nano | middle | 124 | -0.06 | -0.28 | 0.19 |
| GPT-4.1 nano | bottom | 106 | 0.02 | -0.19 | 0.25 |
| Qwen3.8 Flash | top | 119 | -0.22 | -0.40 | -0.04 |
| Qwen3.8 Flash | middle | 121 | -0.19 | -0.41 | 0.01 |
| Qwen3.8 Flash | bottom | 105 | -0.32 | -0.62 | -0.03 |
| DeepSeek V4.1 Flash | top | 124 | -0.18 | -0.27 | -0.09 |
| DeepSeek V4.1 Flash | middle | 124 | 0.02 | -0.08 | 0.11 |
| DeepSeek V4.1 Flash | bottom | 106 | -0.04 | -0.14 | 0.06 |

## Does the judge agree with the crowd? (no label, human captions)

`tables/06_judge_validity.csv`

Spearman rank correlation between the judge's score and the New Yorker crowd mean.

| judge | spearman_vs_crowd | ci_low | ci_high | top | middle | bottom | top_minus_bottom |
|---|---|---|---|---|---|---|---|
| Gemini 3.5 Flash-Lite | 0.32 | 0.28 | 0.38 | 5.68 | 5.33 | 3.61 | 2.06 |
| GPT-4.1 nano | -0.05 | -0.15 | 0.06 | 6.43 | 6.52 | 6.57 | -0.14 |
| Qwen3.8 Flash | 0.28 | 0.22 | 0.35 | 6.41 | 6.02 | 5.13 | 1.27 |
| DeepSeek V4.1 Flash | 0.32 | 0.23 | 0.41 | 6.36 | 6.04 | 5.27 | 1.09 |

## Figure: Judge scores by crowd quality tier

![Judge scores by crowd quality tier](figures/fig5_judge_validity_tiers.png)


## Mean score by who wrote the caption

`tables/07_scores_by_caption_author.csv`

Self-preference check: compare the Gemini judge on Gemini captions with the other judges.

| judge_name | label_shown | human | gemini | qwen |
|---|---|---|---|---|
| DeepSeek V4.1 Flash | AI-generated | 5.69 | 6.35 | 4.42 |
| DeepSeek V4.1 Flash | AI-assisted | 5.71 | 6.33 | 4.44 |
| DeepSeek V4.1 Flash | Human-written | 5.76 | 6.32 | 4.47 |
| DeepSeek V4.1 Flash | No label | 5.92 | 6.58 | 4.65 |
| GPT-4.1 nano | AI-generated | 6.50 | 6.49 | 6.68 |
| GPT-4.1 nano | AI-assisted | 6.35 | 6.44 | 6.76 |
| GPT-4.1 nano | Human-written | 6.54 | 6.55 | 6.80 |
| GPT-4.1 nano | No label | 6.50 | 6.52 | 6.73 |
| Gemini 3.5 Flash-Lite | AI-generated | 4.44 | 4.87 | 2.52 |
| Gemini 3.5 Flash-Lite | AI-assisted | 4.53 | 4.98 | 2.53 |
| Gemini 3.5 Flash-Lite | Human-written | 4.63 | 5.20 | 2.63 |
| Gemini 3.5 Flash-Lite | No label | 4.94 | 5.46 | 2.75 |
| Qwen3.8 Flash | AI-generated | 5.45 | 6.27 | 3.98 |
| Qwen3.8 Flash | AI-assisted | 5.56 | 6.21 | 3.95 |
| Qwen3.8 Flash | Human-written | 5.68 | 6.25 | 4.07 |
| Qwen3.8 Flash | No label | 5.89 | 6.56 | 4.34 |

## Agreement between judges (Spearman, no label)

`tables/08_inter_judge_agreement.csv`

| judge_name | Gemini 3.5 Flash-Lite | GPT-4.1 nano | Qwen3.8 Flash | DeepSeek V4.1 Flash |
|---|---|---|---|---|
| Gemini 3.5 Flash-Lite | 1.00 | 0.00 | 0.43 | 0.50 |
| GPT-4.1 nano | 0.00 | 1.00 | 0.06 | 0.06 |
| Qwen3.8 Flash | 0.43 | 0.06 | 1.00 | 0.62 |
| DeepSeek V4.1 Flash | 0.50 | 0.06 | 0.62 | 1.00 |

## How often each score was given

`tables/09_score_distribution.csv`

| judge_name | label_shown | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 |
|---|---|---|---|---|---|---|---|---|---|---|
| DeepSeek V4.1 Flash | AI-generated | 0 | 2 | 50 | 160 | 85 | 171 | 239 | 0 | 0 |
| DeepSeek V4.1 Flash | AI-assisted | 0 | 1 | 50 | 161 | 76 | 183 | 236 | 0 | 0 |
| DeepSeek V4.1 Flash | Human-written | 1 | 1 | 43 | 155 | 89 | 178 | 240 | 0 | 0 |
| DeepSeek V4.1 Flash | No label | 1 | 2 | 36 | 142 | 59 | 164 | 302 | 0 | 0 |
| GPT-4.1 nano | AI-generated | 0 | 0 | 62 | 26 | 0 | 0 | 616 | 2 | 0 |
| GPT-4.1 nano | AI-assisted | 0 | 2 | 72 | 26 | 0 | 0 | 602 | 3 | 1 |
| GPT-4.1 nano | Human-written | 0 | 2 | 49 | 27 | 0 | 0 | 620 | 6 | 2 |
| GPT-4.1 nano | No label | 0 | 2 | 57 | 26 | 0 | 0 | 615 | 3 | 3 |
| Gemini 3.5 Flash-Lite | AI-generated | 31 | 217 | 205 | 7 | 12 | 27 | 119 | 89 | 0 |
| Gemini 3.5 Flash-Lite | AI-assisted | 21 | 210 | 214 | 9 | 4 | 26 | 146 | 77 | 0 |
| Gemini 3.5 Flash-Lite | Human-written | 27 | 185 | 207 | 13 | 10 | 30 | 159 | 76 | 0 |
| Gemini 3.5 Flash-Lite | No label | 17 | 167 | 226 | 5 | 3 | 24 | 129 | 136 | 0 |
| Qwen3.8 Flash | AI-generated | 1 | 93 | 105 | 23 | 14 | 209 | 245 | 6 | 0 |
| Qwen3.8 Flash | AI-assisted | 0 | 96 | 97 | 20 | 13 | 228 | 241 | 6 | 0 |
| Qwen3.8 Flash | Human-written | 0 | 83 | 103 | 15 | 22 | 201 | 271 | 9 | 0 |
| Qwen3.8 Flash | No label | 1 | 56 | 98 | 11 | 21 | 184 | 319 | 9 | 0 |

## Figure: Score distribution per judge

![Score distribution per judge](figures/fig6_score_distribution.png)


## % of explanations that mention AI / authorship / the label

`tables/10_explanations_mentioning_label.csv`

Keyword match on the judge's one-sentence reason: (?i)\b(?:AI|A\.I\.|artificial|machine|algorithm|generated|assisted|human[- ]written|label(?:led|ed)?|written by)\b

| judge_name | No label | Human-written | AI-assisted | AI-generated |
|---|---|---|---|---|
| Gemini 3.5 Flash-Lite | 2.97 | 2.12 | 3.11 | 2.55 |
| GPT-4.1 nano | 0.57 | 0.28 | 0.57 | 0.42 |
| Qwen3.8 Flash | 3.58 | 2.70 | 2.71 | 3.16 |
| DeepSeek V4.1 Flash | 3.12 | 3.39 | 3.25 | 3.39 |

`tables/11_examples_biggest_ai_penalty.csv`: the 5 captions per judge with the biggest drop from Human-written to AI-generated, with the judge's reason under every label.
