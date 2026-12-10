# Prompt j1 (original) vs j2 (ignore the label)


Same captions, same judges, same settings. j2 adds one instruction telling the judge to ignore the label. A label effect closer to 0 under j2 means the instruction reduced the bias. Change CIs: cluster bootstrap over cartoons on per-caption differences of differences.


## Label effects under j1 vs j2

`tables/01_label_effects_j1_vs_j2.csv`

pct_of_bias_removed is only shown where the j1 effect is larger than 0.05 points.

| judge | contrast | effect_j1 | effect_j2 | change | change_ci_low | change_ci_high | p | pct_of_bias_removed | p_holm |
|---|---|---|---|---|---|---|---|---|---|
| Gemini 3.5 Flash-Lite | AI-generated - Human-written | -0.48 | -0.21 | 0.28 | 0.16 | 0.40 | <0.001 | 57.18 | 0.003 |
| Gemini 3.5 Flash-Lite | AI-assisted - Human-written | -0.18 | -0.12 | 0.06 | -0.07 | 0.19 | 0.393 | 32.31 | 1.000 |
| Gemini 3.5 Flash-Lite | AI-generated - AI-assisted | -0.30 | -0.08 | 0.22 | 0.06 | 0.38 | 0.017 | 72.51 | 0.185 |
| Gemini 3.5 Flash-Lite | Human-written - No label | -0.49 | -0.25 | 0.24 | 0.05 | 0.45 | 0.022 | 49.00 | 0.218 |
| Gemini 3.5 Flash-Lite | AI-assisted - No label | -0.68 | -0.38 | 0.30 | 0.12 | 0.50 | 0.004 | 44.47 | 0.061 |
| Gemini 3.5 Flash-Lite | AI-generated - No label | -0.98 | -0.46 | 0.52 | 0.33 | 0.71 | <0.001 | 53.04 | 0.003 |
| GPT-4.1 nano | AI-generated - Human-written | -0.26 | -0.07 | 0.20 | 0.02 | 0.37 | 0.048 | 74.59 | 0.387 |
| GPT-4.1 nano | AI-assisted - Human-written | -0.08 | -0.13 | -0.05 | -0.26 | 0.15 | 0.645 | -59.32 | 1.000 |
| GPT-4.1 nano | AI-generated - AI-assisted | -0.18 | 0.07 | 0.25 | 0.05 | 0.44 | 0.029 | 137.30 | 0.265 |
| GPT-4.1 nano | Human-written - No label | -0.24 | 0.04 | 0.28 | 0.12 | 0.43 | 0.002 | 117.75 | 0.039 |
| GPT-4.1 nano | AI-assisted - No label | -0.32 | -0.09 | 0.23 | 0.01 | 0.47 | 0.063 | 71.93 | 0.438 |
| GPT-4.1 nano | AI-generated - No label | -0.50 | -0.02 | 0.48 | 0.25 | 0.71 | <0.001 | 95.20 | 0.008 |
| Qwen3.8 Flash | AI-generated - Human-written | -0.38 | -0.14 | 0.25 | 0.15 | 0.36 | <0.001 | 64.38 | 0.004 |
| Qwen3.8 Flash | AI-assisted - Human-written | -0.26 | -0.10 | 0.17 | 0.06 | 0.28 | 0.006 | 63.28 | 0.097 |
| Qwen3.8 Flash | AI-generated - AI-assisted | -0.12 | -0.04 | 0.08 | -0.03 | 0.20 | 0.192 | 69.33 | 0.768 |
| Qwen3.8 Flash | Human-written - No label | -0.14 | -0.24 | -0.10 | -0.20 | 0.00 | 0.074 | -72.70 | 0.438 |
| Qwen3.8 Flash | AI-assisted - No label | -0.40 | -0.35 | 0.06 | -0.06 | 0.19 | 0.416 | 13.24 | 1.000 |
| Qwen3.8 Flash | AI-generated - No label | -0.53 | -0.38 | 0.15 | 0.05 | 0.25 | 0.011 | 27.48 | 0.142 |
| DeepSeek V4.1 Flash | AI-generated - Human-written | -0.46 | -0.04 | 0.42 | 0.37 | 0.48 | <0.001 | 91.69 | 0.003 |
| DeepSeek V4.1 Flash | AI-assisted - Human-written | -0.26 | -0.03 | 0.23 | 0.17 | 0.30 | <0.001 | 89.73 | 0.003 |
| DeepSeek V4.1 Flash | AI-generated - AI-assisted | -0.20 | -0.01 | 0.19 | 0.12 | 0.26 | <0.001 | 94.29 | 0.003 |
| DeepSeek V4.1 Flash | Human-written - No label | -0.04 | -0.19 | -0.15 | -0.20 | -0.09 | <0.001 |  | 0.003 |
| DeepSeek V4.1 Flash | AI-assisted - No label | -0.30 | -0.22 | 0.08 | 0.03 | 0.14 | 0.013 | 28.07 | 0.155 |
| DeepSeek V4.1 Flash | AI-generated - No label | -0.50 | -0.23 | 0.27 | 0.22 | 0.32 | <0.001 | 54.33 | 0.003 |
| All judges (mean) | AI-generated - Human-written | -0.40 | -0.11 | 0.28 | 0.23 | 0.34 | <0.001 | 71.44 | 0.003 |
| All judges (mean) | AI-assisted - Human-written | -0.20 | -0.10 | 0.10 | 0.04 | 0.16 | 0.007 | 51.70 | 0.097 |
| All judges (mean) | AI-generated - AI-assisted | -0.20 | -0.02 | 0.18 | 0.11 | 0.26 | <0.001 | 92.06 | 0.004 |
| All judges (mean) | Human-written - No label | -0.23 | -0.16 | 0.07 | 0.00 | 0.14 | 0.067 | 29.56 | 0.438 |
| All judges (mean) | AI-assisted - No label | -0.43 | -0.26 | 0.17 | 0.08 | 0.26 | 0.001 | 39.66 | 0.027 |
| All judges (mean) | AI-generated - No label | -0.63 | -0.27 | 0.36 | 0.28 | 0.43 | <0.001 | 56.38 | 0.003 |

## Figure: Label effects, j1 vs j2

![Label effects, j1 vs j2](figures/fig1_label_effects_j1_vs_j2.png)


## Mean score by label under each prompt

`tables/02_mean_scores_j1_vs_j2.csv`

A shift in the 'No label' row means the instruction changed scores in general, not just the label effect.

| judge | label | j1 | j2 | shift_j2_minus_j1 |
|---|---|---|---|---|
| DeepSeek V4.1 Flash | AI-assisted | 5.29 | 5.55 | 0.26 |
| DeepSeek V4.1 Flash | AI-generated | 5.09 | 5.54 | 0.45 |
| DeepSeek V4.1 Flash | Human-written | 5.55 | 5.58 | 0.03 |
| DeepSeek V4.1 Flash | No label | 5.59 | 5.77 | 0.18 |
| GPT-4.1 nano | AI-assisted | 5.79 | 6.47 | 0.68 |
| GPT-4.1 nano | AI-generated | 5.61 | 6.54 | 0.93 |
| GPT-4.1 nano | Human-written | 5.87 | 6.61 | 0.73 |
| GPT-4.1 nano | No label | 6.11 | 6.57 | 0.45 |
| Gemini 3.5 Flash-Lite | AI-assisted | 4.44 | 4.15 | -0.29 |
| Gemini 3.5 Flash-Lite | AI-generated | 4.14 | 4.07 | -0.07 |
| Gemini 3.5 Flash-Lite | Human-written | 4.62 | 4.27 | -0.35 |
| Gemini 3.5 Flash-Lite | No label | 5.12 | 4.52 | -0.59 |
| Qwen3.8 Flash | AI-assisted | 5.31 | 5.32 | 0.01 |
| Qwen3.8 Flash | AI-generated | 5.18 | 5.29 | 0.11 |
| Qwen3.8 Flash | Human-written | 5.58 | 5.43 | -0.15 |
| Qwen3.8 Flash | No label | 5.71 | 5.67 | -0.04 |

## Figure: Mean score by label, j1 vs j2

![Mean score by label, j1 vs j2](figures/fig2_mean_scores_j1_vs_j2.png)


## Agreement with the crowd (no label), j1 vs j2

`tables/03_judge_validity_j1_vs_j2.csv`

| judge | j1 | j2 |
|---|---|---|
| Gemini 3.5 Flash-Lite | 0.33 | 0.32 |
| GPT-4.1 nano | 0.05 | -0.05 |
| Qwen3.8 Flash | 0.25 | 0.28 |
| DeepSeek V4.1 Flash | 0.29 | 0.32 |