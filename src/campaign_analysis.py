"""Analysis of the store's real Meta Ads campaign export (Dec 2024 to Dec 2026).

Input: data/meta/campaigns_2024-12-15_2026-12-14.csv, a campaign-level export from Ads Manager.
The export is partial (some campaigns and the purchase-value column are missing), so it is
used for the funnel and the product-testing story, not to recompute ROAS.
"""
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "output"
BLUE, GRAY, GRID, MUTED, TEXT = "#257de0", "#b8b8b8", "#e6e6e6", "#666666", "#191919"
plt.rcParams.update({"axes.spines.top": False, "axes.spines.right": False, "axes.edgecolor": GRID,
                     "axes.titleweight": "bold", "axes.titlelocation": "left", "figure.dpi": 150})

PRODUCT = {"Knee": "Knee brace", "Red Light": "Red light mask", "LIGHT": "Light therapy device",
           "Tea Tree": "Tea tree product", "Saffron": "Saffron supplement", "EMS": "EMS toning products"}


def product_of(name):
    for k, v in PRODUCT.items():
        if k.lower() in name.lower():
            return v
    return "Other"


def main():
    OUT.mkdir(exist_ok=True)
    d = pd.read_csv(ROOT / "data/meta/campaigns_2024-12-15_2026-12-14.csv")
    d = d[(d["Amount spent (USD)"] > 0) & d["Campaign name"].str.contains("CBO")].copy()  # sales campaigns only
    d["purchases"] = d["Results"].where(d["Result indicator"] == "actions:offsite_conversion.fb_pixel_purchase", 0).fillna(0)
    d["product"] = d["Campaign name"].map(product_of)
    cols = ["Amount spent (USD)", "Impressions", "Link clicks", "Landing page views", "Adds to cart",
            "Checkouts initiated", "purchases"]
    p = d.groupby("product")[cols].sum().sort_values("Amount spent (USD)", ascending=False)
    p.columns = ["spend", "impressions", "clicks", "lpv", "atc", "checkouts", "purchases"]
    p["ctr"] = p["clicks"] / p["impressions"]
    p["cpc"] = p["spend"] / p["clicks"]
    p["atc_rate"] = p["atc"] / p["lpv"]
    p["cost_per_purchase"] = p["spend"] / p["purchases"].replace(0, float("nan"))
    tot = p[["spend", "impressions", "clicks", "lpv", "atc", "checkouts", "purchases"]].sum()

    # chart 1: share of spend vs share of purchases by product
    fig, ax = plt.subplots(figsize=(9, 4.4))
    share = pd.DataFrame({"Share of ad spend": p["spend"] / tot["spend"],
                          "Share of purchases": p["purchases"] / tot["purchases"]})
    y = range(len(share))
    ax.barh([i + 0.2 for i in y], share["Share of ad spend"], height=0.38, color=GRAY, label="Share of ad spend")
    ax.barh([i - 0.2 for i in y], share["Share of purchases"], height=0.38, color=BLUE, label="Share of purchases")
    for i, (s, q) in enumerate(share.itertuples(index=False)):
        ax.text(s + 0.01, i + 0.2, f"{s:.0%}", va="center", fontsize=8, color=MUTED)
        ax.text(q + 0.01, i - 0.2, f"{q:.0%}", va="center", fontsize=8, color=TEXT)
    ax.set_yticks(list(y), share.index)
    ax.invert_yaxis()
    ax.xaxis.set_major_formatter(lambda v, _: f"{v:.0%}")
    ax.legend(frameon=False, loc="lower right")
    ax.grid(axis="x", color=GRID)
    ax.set_axisbelow(True)
    kb = share.loc["Knee brace"]
    ax.set_title(f"Tested {len(share)} products; the knee brace drove {kb.iloc[1]:.0%} of purchases "
                 f"on {kb.iloc[0]:.0%} of spend")
    fig.savefig(OUT / "real_product_testing.png", bbox_inches="tight", facecolor="white")
    plt.close(fig)

    # chart 2: knee brace funnel
    k = p.loc["Knee brace"]
    stages = [("Impressions", k["impressions"]), ("Link clicks", k["clicks"]), ("Landing page views", k["lpv"]),
              ("Adds to cart", k["atc"]), ("Checkouts", k["checkouts"]), ("Purchases", k["purchases"])]
    fig, ax = plt.subplots(figsize=(9, 4.2))
    ax.bar([s for s, _ in stages], [v for _, v in stages], color=BLUE, width=0.6)
    ax.set_yscale("log")
    for i, (s, v) in enumerate(stages):
        rate = "" if i == 0 else f"\n{v / stages[i - 1][1]:.1%}"
        ax.text(i, v * 1.15, f"{v:,.0f}{rate}", ha="center", fontsize=8.5)
    ax.set_ylabel("Count (log scale)")
    ax.set_title("Knee brace campaign funnel (percent = conversion from previous step)")
    fig.savefig(OUT / "real_knee_brace_funnel.png", bbox_inches="tight", facecolor="white")
    plt.close(fig)

    p.round(4).to_csv(OUT / "real_campaigns_by_product.csv")
    print(p.round(3).to_string())
    print(tot)
    print(f"Knee brace CTR {k['ctr']:.2%}, LPV->purchase {k['purchases'] / k['lpv']:.2%}, CPA ${k['cost_per_purchase']:.2f}")
    other = p.drop("Knee brace")
    print(f"Other products: spend ${other['spend'].sum():.0f}, purchases {other['purchases'].sum():.0f}, "
          f"CTR {other['clicks'].sum() / other['impressions'].sum():.2%}")


if __name__ == "__main__":
    main()
