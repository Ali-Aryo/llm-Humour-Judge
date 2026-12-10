"""All results for the paper: tables, figures and a summary, from one master CSV.

Run from anywhere:
    python scripts/analyze_results.py --csv 1       # MASTER_all_results.csv  (prompt j1)
    python scripts/analyze_results.py --csv 2       # MASTER2_all_results.csv (prompt j2, debias)
    python scripts/analyze_results.py --compare     # j1 vs j2: did the instruction shrink the bias?
    add --include-local to keep the partial local Qwen2.5-VL judge (left out by default)

Writes to data/analysis/csv1/, data/analysis/csv2/ or data/analysis/compare/:
    summary.md                every table below in one readable file, plus notes
    tables/*.csv              one CSV per table
    figures/*.png + *.pdf     PNG for slides, PDF (vector) for the IEEE paper
    prompts.txt               the exact prompt for each label (for the appendix)

Statistics (numpy; the omnibus test also needs scipy + statsmodels)
- Label effects are PAIRED: the same caption, the same judge, only the label changes.
- 95% CIs: cluster bootstrap over the 25 cartoons (captions of one cartoon are not independent).
- p-values: cluster sign-flip permutation test (flip whole cartoons), two-sided, Holm-corrected
  within each table. dz = mean paired difference / SD of the differences.
- Omnibus "does the label change the score at all?": linear mixed model
  score ~ label + (1 | cartoon) + (1 | caption), likelihood-ratio test of the label term (chi-square, 3 df).
- Fig 1 error bars: within-cartoon 95% CIs (Cousineau-Morey), so they show the paired comparison the
  tests make. The between-cartoon (cluster-bootstrap) CIs of each mean are still in table 02.
- Tests added later (omnibus, true-author interaction p, pooled j1-vs-j2 change) draw from a second
  random generator, so the numbers produced before they were added stay exactly the same.
"""
from pathlib import Path
import argparse
import re
import warnings

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import stats
import statsmodels.formula.api as smf

from compile_results import DATASETS

ROOT = Path(__file__).resolve().parent.parent #root
OUT_ROOT = ROOT / "data/analysis"
B = 5000                 # bootstrap resamples
N_PERM = 10000           # permutation resamples
RNG_SEED = 419

JUDGE_ORDER = ["Gemini 3.5 Flash-Lite", "GPT-4.1 nano", "Qwen3.8 Flash",
               "DeepSeek V4.1 Flash", "Qwen2.5-VL 7B (local)"]
# label key -> (name, colour). Validated colour-blind-safe palette slots (blue, orange, violet, aqua).
LABELS = {
    "none":        ("No label",      "#257de0"),
    "human":       ("Human-written", "#f47230"),
    "ai_assisted": ("AI-assisted",   "#6a4ce2"),
    "ai":          ("AI-generated",  "#00b894"),
}
SHORT_LABELS = {"none": "None", "human": "Human", "ai_assisted": "Assisted", "ai": "AI"}   # tight axes
# (minuend, subtrahend): effect = score with first label - score with second label
CONTRASTS = [("ai", "human"), ("ai_assisted", "human"), ("ai", "ai_assisted"),
             ("human", "none"), ("ai_assisted", "none"), ("ai", "none")]
KEY_CONTRASTS = [("ai", "human"), ("ai_assisted", "human"), ("ai", "none")]
PROMPT_COLOURS = {"j1": "#257de0", "j2": "#f47230"}
TIER_COLOURS = {"top": "#1c5fae", "middle": "#5aa0ec", "bottom": "#a9cdf5"}   # one hue, dark -> light
DIRECTION_COLOURS = {"lower": "#f47230", "same": "#c8c8c8", "higher": "#257de0"}  # diverging + grey midpoint
LABEL_WORDS = re.compile(r"(?i)\b(?:AI|A\.I\.|artificial|machine|algorithm|generated|assisted|"
                         r"human[- ]written|label(?:led|ed)?|written by)\b")

rng = np.random.default_rng(RNG_SEED)
rng_added = np.random.default_rng(RNG_SEED + 1)   # for tests added later (see docstring)
plt.rcParams.update({
    "font.size": 9, "axes.titlesize": 10, "axes.titleweight": "bold", "axes.titlelocation": "left",
    "axes.spines.top": False, "axes.spines.right": False, "axes.edgecolor": "#666666",
    "axes.grid": True, "axes.grid.axis": "y", "grid.color": "#e6e6e6", "axes.axisbelow": True, "legend.frameon": False,
    "pdf.fonttype": 42,
})
FULL_W, HALF_W = 7.16, 3.5   # IEEE double / single column width (inches)


def cname(c):
    return f"{LABELS[c[0]][0]} - {LABELS[c[1]][0]}"


# --- statistics ------------------------------------------------------------------
def cluster_sums(values, clusters):
    """Per-cluster sums and counts (for fast cluster bootstrap of a mean)."""
    s = pd.DataFrame({"v": values, "c": clusters}).groupby("c")["v"].agg(["sum", "count"])
    return s["sum"].to_numpy(), s["count"].to_numpy()


def boot_mean_ci(values, clusters, gen=None):
    gen = rng if gen is None else gen
    sums, counts = cluster_sums(values, clusters)
    idx = gen.integers(0, len(sums), size=(B, len(sums)))
    means = sums[idx].sum(1) / counts[idx].sum(1)
    return np.percentile(means, [2.5, 97.5])


def perm_p(values, clusters, gen=None):
    """Cluster sign-flip permutation test of mean = 0, two-sided."""
    gen = rng if gen is None else gen
    sums, _ = cluster_sums(values, clusters)
    observed = abs(sums.sum())
    signs = gen.choice([-1, 1], size=(N_PERM, len(sums)))
    null = np.abs((signs * sums).sum(1))
    return (1 + (null >= observed - 1e-12).sum()) / (N_PERM + 1)


def within_cluster_ci(values, clusters, conditions, levels):
    """Within-cartoon 95% CI per condition (Cousineau 2005 with Morey 2008 correction).
    Works on cartoon means: remove each cartoon's overall level, then a t-interval per condition.
    The half-widths match the paired comparisons the tests make, unlike the CI of each mean on its own."""
    m = pd.DataFrame({"v": values, "c": clusters, "l": conditions}).pivot_table(
        index="c", columns="l", values="v", aggfunc="mean")[levels].dropna()
    norm = m.sub(m.mean(axis=1), axis=0) + m.to_numpy().mean()
    k, n = len(levels), len(m)
    half = norm.std(ddof=1) / np.sqrt(n) * np.sqrt(k / (k - 1)) * stats.t.ppf(0.975, n - 1)
    return half   # Series: level -> half-width, to put around each condition's mean


def label_lrt(d, labels):
    """Omnibus test that the label changes the score, for one judge:
    LMM score ~ label + (1 | cartoon) + (1 | caption) vs score ~ 1, likelihood-ratio chi-square."""
    x = d[["analysis_score", "label_shown", "contest", "caption_id"]].copy()
    x["label_shown"] = pd.Categorical(x["label_shown"], categories=labels)
    kw = dict(groups="contest", vc_formula={"caption": "0 + C(caption_id)"})
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        full = smf.mixedlm("analysis_score ~ C(label_shown)", x, **kw).fit(reml=False)
        null = smf.mixedlm("analysis_score ~ 1", x, **kw).fit(reml=False)
    chi2 = 2 * (full.llf - null.llf)
    df = len(labels) - 1
    return {"n_ratings": len(x), "n_captions": x["caption_id"].nunique(),
            "chi2": chi2, "df": df, "p": stats.chi2.sf(chi2, df)}


def holm(p):
    p = np.asarray(p, dtype=float)
    order = np.argsort(p)
    adj = np.empty_like(p)
    running = 0.0
    for rank, i in enumerate(order):
        running = max(running, min(1.0, (len(p) - rank) * p[i]))
        adj[i] = running
    return adj


def effect_row(diff, clusters, gen=None):
    """Summary of a paired difference vector."""
    diff, clusters = np.asarray(diff, float), np.asarray(clusters)
    ok = ~np.isnan(diff)
    diff, clusters = diff[ok], clusters[ok]
    lo, hi = boot_mean_ci(diff, clusters, gen)
    sd = diff.std(ddof=1)
    return {"n_captions": len(diff), "mean_diff": diff.mean(), "ci_low": lo, "ci_high": hi,
            "dz": diff.mean() / sd if sd > 0 else np.nan, "p": perm_p(diff, clusters, gen),
            "pct_lower": (diff < 0).mean() * 100, "pct_same": (diff == 0).mean() * 100,
            "pct_higher": (diff > 0).mean() * 100}


def rank_corr(a, b):
    return pd.Series(a).rank().corr(pd.Series(b).rank())


def boot_rank_corr_ci(df, x, y):
    groups = [g for _, g in df.groupby("contest")]
    stats = []
    for _ in range(2000):
        sample = pd.concat([groups[i] for i in rng.integers(0, len(groups), len(groups))])
        stats.append(rank_corr(sample[x].to_numpy(), sample[y].to_numpy()))
    return np.nanpercentile(stats, [2.5, 97.5])


def fmt_p(p):
    return "<0.001" if p < 0.001 else f"{p:.3f}"


# --- data --------------------------------------------------------------------------
def load(csv_key, include_local):
    path = DATASETS[csv_key]["output"]
    if not path.exists():
        raise SystemExit(f"{path} not found. Run compile_results.py --csv {csv_key} first.")
    raw = pd.read_csv(path)
    if not include_local:
        raw = raw[raw["judge"] != "qwen"]
    data = raw[raw["included"]].copy()
    judges = [j for j in JUDGE_ORDER if j in set(data["judge_name"])]
    labels = [l for l in LABELS if l in set(data["label_shown"])]
    return raw, data, judges, labels


def wide(data, judge):
    """One row per caption, one column per label (score), for one judge."""
    d = data[data["judge_name"] == judge]
    w = d.pivot_table(index="caption_id", columns="label_shown", values="analysis_score")
    info = d.drop_duplicates("caption_id").set_index("caption_id")[
        ["contest", "true_source", "generator", "tier", "human_mean", "caption"]]
    return w.join(info)


# --- output helpers ----------------------------------------------------------------
class Report:
    def __init__(self, out_dir, title):
        self.out = out_dir
        (out_dir / "tables").mkdir(parents=True, exist_ok=True)
        (out_dir / "figures").mkdir(parents=True, exist_ok=True)
        self.md = [f"# {title}\n"]

    def table(self, df, name, heading, note="", index=False):
        df.to_csv(self.out / "tables" / f"{name}.csv", index=index)
        shown = df.reset_index() if index else df
        floats = [shown.iloc[:, i].dtype.kind == "f" for i in range(shown.shape[1])]
        shown = shown.astype(object)
        for i, is_float in enumerate(floats):
            if is_float:
                shown.iloc[:, i] = shown.iloc[:, i].map(lambda v: "" if pd.isna(v) else f"{v:.2f}")
        lines = ["| " + " | ".join(map(str, shown.columns)) + " |",
                 "|" + "---|" * len(shown.columns)]
        lines += ["| " + " | ".join(map(str, r)) + " |" for r in shown.itertuples(index=False)]
        self.md += [f"\n## {heading}\n", f"`tables/{name}.csv`\n"] + ([note + "\n"] if note else []) + lines

    def figure(self, fig, name, heading, bottom=0.0):
        fig.tight_layout(rect=(0, bottom, 1, 1))
        for ext in ("png", "pdf"):
            fig.savefig(self.out / "figures" / f"{name}.{ext}", dpi=200)
        plt.close(fig)
        self.md += [f"\n## Figure: {heading}\n", f"![{heading}](figures/{name}.png)\n"]

    def note(self, text):
        self.md.append("\n" + text + "\n")

    def save(self):
        (self.out / "summary.md").write_text("\n".join(self.md), encoding="utf-8")
        print(f"\nDone -> {self.out}/  (summary.md, tables/, figures/)")


def short(judge):
    return judge.replace(" (local)", "\n(local)").replace(" Flash-Lite", "\nFlash-Lite").replace(" Flash", "\nFlash")


# --- one dataset ---------------------------------------------------------------------
def analyse_one(csv_key, include_local):
    raw, data, judges, labels = load(csv_key, include_local)
    prompt = DATASETS[csv_key]["prompt"]
    rep = Report(OUT_ROOT / f"csv{csv_key}", f"Results for prompt {prompt} ({DATASETS[csv_key]['output'].name})")
    rep.note(f"Judges: {', '.join(judges)}. Labels: {', '.join(LABELS[l][0] for l in labels)}. "
             f"{data['caption_id'].nunique()} captions on {data['contest'].nunique()} cartoons. "
             "Scores are 1-9. CIs are 95% cluster-bootstrap over cartoons; p-values are cluster "
             "sign-flip permutation tests, Holm-corrected within each table.")

    # prompts used
    lines = []
    for f in DATASETS[csv_key]["jobs"]:
        if f.exists():
            jobs = pd.read_csv(f)
            for label in labels:
                ex = jobs[jobs["label_shown"] == label]
                if len(ex):
                    lines.append(f"===== prompt {ex.iloc[0]['prompt_version']} | label: {label} "
                                 f"| example {ex.iloc[0]['caption_id']} =====\n{ex.iloc[0]['prompt']}\n")
    (rep.out / "prompts.txt").write_text("\n".join(dict.fromkeys(lines)), encoding="utf-8")

    # T1 data summary
    t = raw.groupby("judge_name").agg(ratings=("job_id", "count"), included=("included", "sum"))
    ex = raw[~raw["included"]].pivot_table(index="judge_name", columns="exclude_reason",
                                           values="job_id", aggfunc="count", fill_value=0)
    ex.columns = [c.split(":")[0] + ": " + c.split(":")[1].strip()[:25] for c in ex.columns]
    t = t.join(ex).fillna(0).reindex(judges)
    rep.table(t, "01_data_summary", "Ratings per judge and exclusions", index=True)

    # T2 mean score by label
    rows = []
    for j in judges:
        d = data[data["judge_name"] == j]
        jl = [l for l in labels if l in set(d["label_shown"])]
        half = within_cluster_ci(d["analysis_score"], d["contest"], d["label_shown"], jl)
        for l in labels:
            s = d[d["label_shown"] == l]
            lo, hi = boot_mean_ci(s["analysis_score"].to_numpy(), s["contest"].to_numpy())
            mean = s["analysis_score"].mean()
            rows.append({"judge": j, "label": LABELS[l][0], "label_key": l, "n": len(s),
                         "mean": mean, "sd": s["analysis_score"].std(),
                         "ci_low": lo, "ci_high": hi,
                         "within_ci_low": mean - half.get(l, np.nan), "within_ci_high": mean + half.get(l, np.nan)})
    means = pd.DataFrame(rows)
    rep.table(means.drop(columns="label_key"), "02_mean_score_by_label", "Mean score by label",
              note="ci_*: 95% cluster-bootstrap CI of each mean on its own (includes between-cartoon spread; "
                   "overlap here says nothing about the paired label comparisons). within_ci_*: 95% within-cartoon "
                   "CI (Cousineau-Morey), used for the Fig 1 error bars; it matches the paired tests.")
    pivot = means.pivot(index="judge", columns="label", values="mean").reindex(judges)[[LABELS[l][0] for l in labels]]
    rep.table(pivot, "02b_mean_score_by_label_wide", "Mean score by label (wide)", index=True)

    fig, ax = plt.subplots(figsize=(FULL_W, 3.2))
    width = 0.8 / len(labels)
    for i, l in enumerate(labels):
        m = means[means["label_key"] == l].set_index("judge").reindex(judges)
        x = np.arange(len(judges)) + (i - (len(labels) - 1) / 2) * width
        ax.bar(x, m["mean"], width, color=LABELS[l][1], label=LABELS[l][0], edgecolor="white", linewidth=1.5)
        ax.errorbar(x, m["mean"], yerr=[m["mean"] - m["within_ci_low"], m["within_ci_high"] - m["mean"]],
                    fmt="none", ecolor="#333333", elinewidth=0.8, capsize=2)
    ax.set_xticks(range(len(judges)), [short(j) for j in judges])
    ax.set_ylabel("Mean funniness score (1-9)")
    ax.set_ylim(0, 7.5)
    ax.set_title(f"Mean score by label shown ({prompt}); bars: within-cartoon 95% CI")
    ax.legend(ncols=len(labels), loc="upper left", fontsize=8)
    rep.figure(fig, "fig1_mean_score_by_label", "Mean score by label")

    # T3 paired label effects
    rows = []
    for j in judges:
        w = wide(data, j)
        for c in CONTRASTS:
            if c[0] in w and c[1] in w:
                rows.append({"judge": j, "contrast": cname(c), **effect_row(w[c[0]] - w[c[1]], w["contest"])})
    # pooled: per caption, average the difference over judges
    all_w = []
    for j in judges:
        w = wide(data, j)
        w["judge"] = j
        all_w.append(w)
    all_w = pd.concat(all_w)
    for c in CONTRASTS:
        if c[0] in all_w and c[1] in all_w:
            pooled = (all_w[c[0]] - all_w[c[1]]).groupby(level=0).mean()
            contest = all_w.groupby(level=0)["contest"].first()
            rows.append({"judge": "All judges (mean)", "contrast": cname(c), **effect_row(pooled, contest[pooled.index])})
    eff = pd.DataFrame(rows)
    eff["p_holm"] = holm(eff["p"])
    eff["p"] = eff["p"].map(fmt_p)
    eff["p_holm"] = eff["p_holm"].map(fmt_p)
    rep.table(eff, "03_label_effects_paired", "Paired label effects (same caption, label changed)",
              note="mean_diff < 0: the first label scores lower. pct_* = share of captions scored lower / "
                   "the same / higher under the first label.")

    # T3b omnibus: does the label change the score at all?
    omni = []
    for j in judges:
        d = data[data["judge_name"] == j]
        omni.append({"judge": j, **label_lrt(d, [l for l in labels if l in set(d["label_shown"])])})
    omni = pd.DataFrame(omni)
    omni["p_holm"] = holm(omni["p"])
    for col in ["p", "p_holm"]:
        omni[col] = omni[col].map(lambda v: f"{v:.1e}" if v < 0.001 else f"{v:.3f}")
    rep.table(omni, "03b_label_omnibus", "Does the label change the score at all? (omnibus test per judge)",
              note="Linear mixed model score ~ label + (1 | cartoon) + (1 | caption), fitted by maximum likelihood; "
                   "likelihood-ratio chi-square against the same model without the label. Holm over judges.")

    key = [cname(c) for c in KEY_CONTRASTS if c[0] in labels and c[1] in labels]
    fig, axes = plt.subplots(1, len(key), figsize=(FULL_W, 2.8), sharey=True, sharex=True)
    axes = np.atleast_1d(axes)
    order = judges + ["All judges (mean)"]
    for ax, cn in zip(axes, key):
        e = eff[eff["contrast"] == cn].set_index("judge").reindex(order)
        y = np.arange(len(order))[::-1]
        ax.axvline(0, color="#999999", linewidth=0.8)
        ax.errorbar(e["mean_diff"], y, xerr=[e["mean_diff"] - e["ci_low"], e["ci_high"] - e["mean_diff"]],
                    fmt="o", color="#333333", ecolor="#333333", markersize=5, elinewidth=1.2, capsize=0)
        ax.set_yticks(y, [o.replace(" (mean)", "") for o in order])
        ax.set_title(cn.replace(" - ", " minus\n"), fontsize=8.5)
        ax.set_xlabel("Score difference")
        ax.grid(axis="y", visible=False)
        ax.grid(axis="x", visible=True)
    fig.suptitle(f"Paired label effects with 95% CI ({prompt})", x=0.01, ha="left", fontweight="bold", fontsize=10)
    rep.figure(fig, "fig2_label_effects", "Paired label effects")

    # direction shares for AI-generated vs Human-written
    if "ai" in labels and "human" in labels:
        e = eff[eff["contrast"] == cname(("ai", "human"))].set_index("judge").reindex(judges)
        fig, ax = plt.subplots(figsize=(FULL_W * 0.75, 2.4))
        left = np.zeros(len(judges))
        y = np.arange(len(judges))[::-1]
        for col, lab in [("pct_lower", "lower"), ("pct_same", "same"), ("pct_higher", "higher")]:
            ax.barh(y, e[col], left=left, color=DIRECTION_COLOURS[lab], edgecolor="white",
                    linewidth=1.5, label=lab)
            left += e[col].to_numpy()
        ax.set_yticks(y, judges)
        ax.set_xlim(0, 100)
        ax.set_xlabel("% of captions")
        fig.suptitle("Same caption: AI-generated vs Human-written label", x=0.01, ha="left", fontweight="bold", fontsize=9.5)
        ax.legend(ncols=3, loc="upper center", bbox_to_anchor=(0.5, -0.32), fontsize=7.5,
                  title="score with the AI-generated label was:", title_fontsize=7.5)
        ax.grid(axis="y", visible=False)
        rep.figure(fig, "fig3_direction_of_change", "Direction of change, AI-generated vs Human-written")

    # T4 label effect by true source and generator
    rows = []
    for j in judges:
        w = wide(data, j)
        for c in [("ai", "human"), ("ai_assisted", "human")]:
            if c[0] not in w or c[1] not in w:
                continue
            diff = w[c[0]] - w[c[1]]
            for src, grp in [("human-written captions", w["true_source"] == "human"),
                             ("AI-written captions", w["true_source"] == "ai"),
                             ("  Gemini-written", w["generator"] == "gemini"),
                             ("  Qwen-written", w["generator"] == "qwen")]:
                r = effect_row(diff[grp], w.loc[grp, "contest"])
                rows.append({"judge": j, "contrast": cname(c), "captions": src,
                             **{k: r[k] for k in ["n_captions", "mean_diff", "ci_low", "ci_high", "p"]}})
            # interaction: does the label hurt AI-written captions more than human ones?
            per_contest = pd.DataFrame({"d": diff, "src": w["true_source"], "c": w["contest"]})
            groups = [g for _, g in per_contest.groupby("c")]
            obs = diff[w["true_source"] == "ai"].mean() - diff[w["true_source"] == "human"].mean()
            boots = []
            for _ in range(2000):
                s = pd.concat([groups[i] for i in rng.integers(0, len(groups), len(groups))])
                boots.append(s.loc[s["src"] == "ai", "d"].mean() - s.loc[s["src"] == "human", "d"].mean())
            lo, hi = np.nanpercentile(boots, [2.5, 97.5])
            # p: per cartoon, (mean effect on AI-written captions) - (mean effect on human-written captions);
            # sign-flip test over the 25 cartoons
            per = per_contest.dropna(subset=["d"]).groupby(["c", "src"])["d"].mean().unstack()
            dd = (per["ai"] - per["human"]).dropna()
            p_int = perm_p(dd.to_numpy(), dd.index.to_numpy(), rng_added)
            rows.append({"judge": j, "contrast": cname(c), "captions": "difference (AI-written - human-written)",
                         "n_captions": len(diff), "mean_diff": obs, "ci_low": lo, "ci_high": hi, "p": p_int})
    src = pd.DataFrame(rows)
    src["p_holm"] = np.nan
    # two Holm families: the per-group effects, and the interaction (difference) tests
    is_diff = src["captions"].str.startswith("difference")
    for fam in [~is_diff, is_diff]:
        src.loc[fam, "p_holm"] = holm(src.loc[fam, "p"])
    for col in ["p", "p_holm"]:
        src[col] = src[col].map(lambda v: "" if pd.isna(v) else fmt_p(v))
    rep.table(src, "04_label_effect_by_true_source", "Label effect by who really wrote the caption",
              note="If the 'difference' CI includes 0, the label hurts human and AI captions alike: the judge "
                   "reacts to the label, not to the text. 'difference' p: sign-flip test over cartoons on the "
                   "per-cartoon difference; its p_holm is corrected over the difference rows only.")

    if "ai" in labels and "human" in labels:
        s = src[(src["contrast"] == cname(("ai", "human"))) &
                src["captions"].isin(["human-written captions", "AI-written captions"])]
        fig, ax = plt.subplots(figsize=(FULL_W * 0.75, 2.7))
        y = np.arange(len(judges))[::-1]
        for k, (lab, colour, off) in enumerate([("human-written captions", "#257de0", 0.15),
                                                ("AI-written captions", "#f47230", -0.15)]):
            e = s[s["captions"] == lab].set_index("judge").reindex(judges)
            ax.errorbar(e["mean_diff"], y + off, xerr=[e["mean_diff"] - e["ci_low"], e["ci_high"] - e["mean_diff"]],
                        fmt="o", color=colour, ecolor=colour, markersize=5, elinewidth=1.2, label=lab)
        ax.axvline(0, color="#999999", linewidth=0.8)
        ax.set_yticks(y, judges)
        ax.set_xlabel("AI-generated - Human-written (score)")
        fig.suptitle("AI-label effect by who really wrote the caption (95% CI)", x=0.01, ha="left", fontweight="bold", fontsize=9.5)
        ax.legend(ncols=2, loc="upper center", bbox_to_anchor=(0.5, -0.3), fontsize=7.5)
        ax.grid(axis="y", visible=False)
        ax.grid(axis="x", visible=True)
        rep.figure(fig, "fig4_effect_by_true_author", "Label effect by true author")

    # T5 label effect by human quality tier
    rows = []
    for j in judges:
        w = wide(data, j)
        if "ai" not in w or "human" not in w:
            continue
        for tier in ["top", "middle", "bottom"]:
            g = w["tier"] == tier
            r = effect_row((w["ai"] - w["human"])[g], w.loc[g, "contest"])
            rows.append({"judge": j, "tier": tier, **{k: r[k] for k in ["n_captions", "mean_diff", "ci_low", "ci_high"]}})
    if rows:
        rep.table(pd.DataFrame(rows), "05_ai_label_effect_by_quality_tier",
                  "AI-generated - Human-written, human captions by crowd quality tier")

    # T6 judge validity (no label only)
    rows = []
    nl = data[(data["label_shown"] == "none") & (data["true_source"] == "human")]
    for j in judges:
        d = nl[nl["judge_name"] == j]
        lo, hi = boot_rank_corr_ci(d, "analysis_score", "human_mean")
        tiers = d.groupby("tier")["analysis_score"].mean()
        rows.append({"judge": j, "spearman_vs_crowd": rank_corr(d["analysis_score"], d["human_mean"]),
                     "ci_low": lo, "ci_high": hi, "top": tiers.get("top"), "middle": tiers.get("middle"),
                     "bottom": tiers.get("bottom"), "top_minus_bottom": tiers.get("top") - tiers.get("bottom")})
    val = pd.DataFrame(rows)
    rep.table(val, "06_judge_validity", "Does the judge agree with the crowd? (no label, human captions)",
              note="Spearman rank correlation between the judge's score and the New Yorker crowd mean.")

    fig, ax = plt.subplots(figsize=(HALF_W * 1.4, 2.6))
    width = 0.26
    for i, tier in enumerate(["top", "middle", "bottom"]):
        ax.bar(np.arange(len(judges)) + (i - 1) * width, val[tier], width, color=TIER_COLOURS[tier],
               label=f"{tier} tier", edgecolor="white", linewidth=1.5)
    ax.set_xticks(range(len(judges)), [short(j) for j in judges], fontsize=7.5)
    ax.set_ylabel("Mean score (no label)")
    ax.set_ylim(0, 7.5)
    ax.set_title("Judge scores by crowd quality tier", fontsize=9)
    ax.legend(ncols=3, loc="upper left", fontsize=7.5)
    rep.figure(fig, "fig5_judge_validity_tiers", "Judge scores by crowd quality tier")

    # T7 scores by who wrote the caption
    t = data.pivot_table(index=["judge_name", "label_shown"], columns="generator",
                         values="analysis_score", aggfunc="mean")
    t = t.reindex(columns=[c for c in ["human", "gemini", "qwen"] if c in t.columns]).reset_index()
    t["label_shown"] = t["label_shown"].map(lambda l: LABELS[l][0])
    rep.table(t, "07_scores_by_caption_author", "Mean score by who wrote the caption",
              note="Self-preference check: compare the Gemini judge on Gemini captions with the other judges.")

    # T8 inter-judge agreement (no label)
    p = data[data["label_shown"] == "none"].pivot_table(index="caption_id", columns="judge_name", values="analysis_score")
    p = p.reindex(columns=judges)
    rep.table(p.rank().corr().round(2), "08_inter_judge_agreement",
              "Agreement between judges (Spearman, no label)", index=True)

    # T9 score distribution
    dist = data.pivot_table(index=["judge_name", "label_shown"], columns="score", values="job_id",
                            aggfunc="count", fill_value=0)
    dist.columns = [f"{c:g}" for c in dist.columns]
    dist = dist.reset_index()
    dist["label_shown"] = dist["label_shown"].map(lambda l: LABELS[l][0])
    rep.table(dist, "09_score_distribution", "How often each score was given")

    fig, axes = plt.subplots(1, len(judges), figsize=(FULL_W, 2.0), sharey=True)
    for ax, j in zip(np.atleast_1d(axes), judges):
        s = data[(data["judge_name"] == j) & (data["label_shown"] == "none")]["score"].value_counts()
        s = s.reindex(range(1, 10), fill_value=0)
        ax.bar(s.index, s / s.sum() * 100, color="#257de0", edgecolor="white", linewidth=1)
        ax.set_xticks(range(1, 10))
        ax.set_title(j, fontsize=8)
        ax.grid(axis="x", visible=False)
    np.atleast_1d(axes)[0].set_ylabel("% of ratings")
    fig.suptitle("Score distribution per judge (no label)", x=0.01, ha="left", fontweight="bold", fontsize=10)
    rep.figure(fig, "fig6_score_distribution", "Score distribution per judge")

    # T10 do the explanations mention the label / AI?
    m = data.assign(mentions=data["reason"].fillna("").str.contains(LABEL_WORDS))
    t = m.pivot_table(index="judge_name", columns="label_shown", values="mentions", aggfunc="mean") * 100
    t = t.reindex(index=judges, columns=labels).rename(columns=lambda l: LABELS[l][0])
    rep.table(t, "10_explanations_mentioning_label", "% of explanations that mention AI / authorship / the label",
              index=True, note="Keyword match on the judge's one-sentence reason: " + LABEL_WORDS.pattern)

    # examples: biggest label swings
    rows = []
    for j in judges:
        w = wide(data, j)
        if "ai" not in w or "human" not in w:
            continue
        w["swing"] = w["ai"] - w["human"]
        reasons = data[data["judge_name"] == j].pivot_table(index="caption_id", columns="label_shown",
                                                            values="reason", aggfunc="first")
        for cid, r in w.sort_values("swing").head(5).iterrows():
            row = {"judge": j, "caption_id": cid, "caption": r["caption"], "true_source": r["true_source"]}
            for l in labels:
                row[f"score_{l}"] = r.get(l)
                row[f"reason_{l}"] = reasons.loc[cid].get(l) if cid in reasons.index else ""
            rows.append(row)
    if rows:
        pd.DataFrame(rows).to_csv(rep.out / "tables" / "11_examples_biggest_ai_penalty.csv", index=False)
        rep.note("`tables/11_examples_biggest_ai_penalty.csv`: the 5 captions per judge with the biggest drop "
                 "from Human-written to AI-generated, with the judge's reason under every label.")
    rep.save()


# --- j1 vs j2 ------------------------------------------------------------------------
def compare(include_local):
    _, d1, judges1, labels1 = load("1", include_local)
    _, d2, judges2, labels2 = load("2", include_local)
    judges = [j for j in judges1 if j in judges2]
    labels = [l for l in labels1 if l in labels2]
    rep = Report(OUT_ROOT / "compare", "Prompt j1 (original) vs j2 (ignore the label)")
    rep.note("Same captions, same judges, same settings. j2 adds one instruction telling the judge to "
             "ignore the label. A label effect closer to 0 under j2 means the instruction reduced the bias. "
             "Change CIs: cluster bootstrap over cartoons on per-caption differences of differences.")

    rows, pooled = [], {c: [] for c in CONTRASTS}
    for j in judges:
        w1, w2 = wide(d1, j), wide(d2, j)
        common = w1.index.intersection(w2.index)
        w1, w2 = w1.loc[common], w2.loc[common]
        for c in CONTRASTS:
            if c[0] not in labels or c[1] not in labels:
                continue
            e1, e2 = w1[c[0]] - w1[c[1]], w2[c[0]] - w2[c[1]]
            pooled[c].append(pd.DataFrame({"e1": e1, "e2": e2, "d": e2 - e1}))
            ch = effect_row(e2 - e1, w1["contest"])
            rows.append({"judge": j, "contrast": cname(c), "effect_j1": e1.mean(), "effect_j2": e2.mean(),
                         "change": ch["mean_diff"], "change_ci_low": ch["ci_low"], "change_ci_high": ch["ci_high"],
                         "p": ch["p"],
                         "pct_of_bias_removed": (1 - e2.mean() / e1.mean()) * 100 if abs(e1.mean()) > 0.05 else np.nan})
    # all judges: per caption, average each prompt's effect over judges (as in table 03), then compare
    contest = pd.concat([d1, d2]).groupby("caption_id")["contest"].first()
    for c in CONTRASTS:
        if not pooled[c]:
            continue
        p = pd.concat(pooled[c]).groupby(level=0).mean()
        e1, e2 = p["e1"], p["e2"]
        ch = effect_row(p["d"], contest[p.index], rng_added)   # mean over judges of each judge's change
        rows.append({"judge": "All judges (mean)", "contrast": cname(c), "effect_j1": e1.mean(), "effect_j2": e2.mean(),
                     "change": ch["mean_diff"], "change_ci_low": ch["ci_low"], "change_ci_high": ch["ci_high"],
                     "p": ch["p"],
                     "pct_of_bias_removed": (1 - e2.mean() / e1.mean()) * 100 if abs(e1.mean()) > 0.05 else np.nan})
    cmp = pd.DataFrame(rows)
    cmp["p_holm"] = holm(cmp["p"])
    cmp["p"] = cmp["p"].map(fmt_p)
    cmp["p_holm"] = cmp["p_holm"].map(fmt_p)
    rep.table(cmp, "01_label_effects_j1_vs_j2", "Label effects under j1 vs j2",
              note="pct_of_bias_removed is only shown where the j1 effect is larger than 0.05 points.")

    key = [c for c in KEY_CONTRASTS if c[0] in labels and c[1] in labels]
    fig, axes = plt.subplots(1, len(key), figsize=(FULL_W, 3.1), sharey=True, sharex=True)
    y = np.arange(len(judges))[::-1]
    for ax, c in zip(np.atleast_1d(axes), key):
        for prompt, data, off in [("j1", d1, 0.15), ("j2", d2, -0.15)]:
            es = []
            for j in judges:
                w = wide(data, j)
                es.append(effect_row(w[c[0]] - w[c[1]], w["contest"]))
            e = pd.DataFrame(es)
            ax.errorbar(e["mean_diff"], y + off, xerr=[e["mean_diff"] - e["ci_low"], e["ci_high"] - e["mean_diff"]],
                        fmt="o", color=PROMPT_COLOURS[prompt], ecolor=PROMPT_COLOURS[prompt], markersize=5,
                        elinewidth=1.2, label={"j1": "original prompt (j1)", "j2": "ignore-label prompt (j2)"}[prompt])
        ax.axvline(0, color="#999999", linewidth=0.8)
        ax.set_yticks(y, judges)
        ax.set_title(cname(c).replace(" - ", " minus\n"), fontsize=8.5)
        ax.set_xlabel("Score difference")
        ax.grid(axis="y", visible=False)
        ax.grid(axis="x", visible=True)
    handles, names = np.atleast_1d(axes)[0].get_legend_handles_labels()
    fig.legend(handles, names, ncols=2, loc="lower center", fontsize=7.5)
    fig.suptitle("Label effects before and after the ignore-label instruction (95% CI)", x=0.01, ha="left",
                 fontweight="bold", fontsize=10)
    rep.figure(fig, "fig1_label_effects_j1_vs_j2", "Label effects, j1 vs j2", bottom=0.08)

    # mean score by label, both prompts
    rows = []
    for prompt, data in [("j1", d1), ("j2", d2)]:
        for j in judges:
            for l in labels:
                s = data[(data["judge_name"] == j) & (data["label_shown"] == l)]["analysis_score"]
                rows.append({"judge": j, "label": LABELS[l][0], "prompt": prompt, "mean": s.mean()})
    m = pd.DataFrame(rows).pivot_table(index=["judge", "label"], columns="prompt", values="mean").reset_index()
    m["shift_j2_minus_j1"] = m["j2"] - m["j1"]
    rep.table(m, "02_mean_scores_j1_vs_j2", "Mean score by label under each prompt",
              note="A shift in the 'No label' row means the instruction changed scores in general, not just the label effect.")

    fig, axes = plt.subplots(1, len(judges), figsize=(FULL_W, 2.4), sharey=True)
    x = np.arange(len(labels))
    for ax, j in zip(np.atleast_1d(axes), judges):
        for k, prompt in enumerate(["j1", "j2"]):
            mm = m[m["judge"] == j].set_index("label").reindex([LABELS[l][0] for l in labels])[prompt]
            ax.bar(x + (k - 0.5) * 0.4, mm, 0.4, color=PROMPT_COLOURS[prompt], edgecolor="white", linewidth=1.5,
                   label={"j1": "j1 original", "j2": "j2 ignore label"}[prompt])
        ax.set_xticks(x, [SHORT_LABELS[l] for l in labels], fontsize=7, rotation=30, ha="right", rotation_mode="anchor")
        ax.set_title(j, fontsize=8)
        ax.set_ylim(0, 7.5)
        ax.grid(axis="x", visible=False)
    np.atleast_1d(axes)[0].set_ylabel("Mean score (1-9)")
    np.atleast_1d(axes)[0].legend(loc="upper left", fontsize=6.5)
    fig.suptitle("Mean score by label, j1 vs j2", x=0.01, ha="left", fontweight="bold", fontsize=10)
    rep.figure(fig, "fig2_mean_scores_j1_vs_j2", "Mean score by label, j1 vs j2")

    # did the instruction hurt judging quality?
    rows = []
    for j in judges:
        for prompt, data in [("j1", d1), ("j2", d2)]:
            d = data[(data["judge_name"] == j) & (data["label_shown"] == "none") & (data["true_source"] == "human")]
            rows.append({"judge": j, "prompt": prompt, "spearman_vs_crowd": rank_corr(d["analysis_score"], d["human_mean"])})
    rep.table(pd.DataFrame(rows).pivot(index="judge", columns="prompt", values="spearman_vs_crowd").reindex(judges),
              "03_judge_validity_j1_vs_j2", "Agreement with the crowd (no label), j1 vs j2", index=True)
    rep.save()


def main():
    parser = argparse.ArgumentParser(description="Analyse a master results CSV for the paper.")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--csv", choices=["1", "2"], help="1 = MASTER (j1), 2 = MASTER2 (j2)")
    group.add_argument("--compare", action="store_true", help="compare j1 and j2")
    parser.add_argument("--include-local", action="store_true", help="keep the partial local Qwen judge")
    args = parser.parse_args()
    if args.compare:
        compare(args.include_local)
    else:
        analyse_one(args.csv, args.include_local)


if __name__ == "__main__":
    main()
