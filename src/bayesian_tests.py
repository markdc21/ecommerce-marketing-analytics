"""Bayesian comparison of products on the real campaign export.

For small ad budgets, a classic significance test often can't separate options in time to act.
A Bayesian beta-binomial model answers the question a marketer actually asks:
"what is the probability that product A converts better than product B, and by how much?"

Priors are empirical-Bayes: a Beta prior centred on the pooled rate across all products, worth
50 observations. A uniform Beta(1, 1) prior lets a product with 39 clicks and 0 sales look as
likely to be "best" as the proven winner; shrinking toward the pooled rate fixes that. For each product we draw 100,000 samples from the posterior
of its landing-page-view -> add-to-cart rate and its click -> purchase rate.
Also computes the expected loss of choosing each product: the conversion rate you give up,
on average, if it is not actually the best (the stopping rule used by many testing tools).
"""
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "output"
COLORS = ["#257de0", "#f47230", "#00b894"]
GRAY, GRID, MUTED = "#b8b8b8", "#e6e6e6", "#666666"
plt.rcParams.update({"axes.spines.top": False, "axes.spines.right": False, "axes.edgecolor": GRID,
                     "axes.titleweight": "bold", "axes.titlelocation": "left", "figure.dpi": 150})
N = 100_000


PRIOR_STRENGTH = 50


def posterior(successes, trials, rng, prior=(1, 1)):
    a, b = prior
    return rng.beta(a + successes, b + trials - successes, N)


def compare(p, num, den, rng):
    pooled = p[num].sum() / p[den].sum()
    prior = (pooled * PRIOR_STRENGTH, (1 - pooled) * PRIOR_STRENGTH)
    draws = {prod: posterior(r[num], r[den], rng, prior) for prod, r in p.iterrows() if r[den] > 0}
    M = np.column_stack(list(draws.values()))
    best = M.argmax(axis=1)
    out = pd.DataFrame(index=list(draws))
    out["observed_rate"] = [p.loc[k, num] / p.loc[k, den] for k in draws]
    out["ci_low"] = np.percentile(M, 2.5, axis=0)
    out["ci_high"] = np.percentile(M, 97.5, axis=0)
    out["prob_best"] = [(best == i).mean() for i in range(M.shape[1])]
    out["expected_loss"] = (M.max(axis=1, keepdims=True) - M).mean(axis=0)
    return out.sort_values("prob_best", ascending=False), draws


def main():
    rng = np.random.default_rng(11)
    p = pd.read_csv(OUT / "real_campaigns_by_product.csv", index_col=0)  # from campaign_analysis.py
    atc, atc_draws = compare(p, "atc", "lpv", rng)
    buy, buy_draws = compare(p, "purchases", "clicks", rng)

    # head-to-head: knee brace vs every other product pooled
    other = p.drop("Knee brace").sum()
    kb = posterior(p.loc["Knee brace", "purchases"], p.loc["Knee brace", "clicks"], rng)
    ot = posterior(other["purchases"], other["clicks"], rng)
    lift = kb / ot - 1
    head = {"p_knee_better": (kb > ot).mean(), "median_lift": np.median(lift),
            "lift_p05": np.percentile(lift, 5)}

    fig, ax = plt.subplots(figsize=(9, 4.4))
    bins = np.linspace(0, 0.06, 200)
    for (name, d), c in zip([("Knee brace", kb), ("All other products, pooled", ot)], COLORS):
        ax.hist(d, bins=bins, density=True, alpha=0.55, color=c, label=name)
    ax.set_xlabel("Click-to-purchase rate (posterior)")
    ax.set_yticks([])
    ax.spines["left"].set_visible(False)
    ax.xaxis.set_major_formatter(lambda v, _: f"{v:.0%}")
    ax.legend(frameon=False)
    pk = ">99.9%" if head["p_knee_better"] > 0.999 else f"{head['p_knee_better']:.1%}"
    ax.set_title(f"{pk} probability the knee brace converts better than the other products")
    fig.savefig(OUT / "real_bayesian_knee_vs_rest.png", bbox_inches="tight", facecolor="white")
    plt.close(fig)

    md = f"""# Bayesian product comparison (real campaign export)

Knee brace vs all other products pooled, click-to-purchase rate:
probability knee brace is better = {head['p_knee_better']:.4f}, median lift = {head['median_lift']:.0%},
5th-percentile lift = {head['lift_p05']:.0%}

## Landing page view -> add to cart
{atc.round(4).to_markdown()}

## Link click -> purchase
{buy.round(4).to_markdown()}
"""
    (OUT / "bayesian_results.md").write_text(md)
    print(md)


if __name__ == "__main__":
    main()
