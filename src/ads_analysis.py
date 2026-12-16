"""Paid social + store performance analysis.

Reads a Meta Ads Manager export and a Shopify orders export and produces:
  * Funnel KPIs per ad (CTR, CPC, CVR, CPA, ROAS)
  * Break-even ROAS from product margins, and which ads clear it
  * A/B test of creative pairs (two-proportion z-test on click-to-purchase rate)
  * A budget reallocation recommendation weighted by profit per dollar
  * Store-level AOV, repeat-purchase rate and a simple LTV:CAC

Usage:  python src/ads_analysis.py [ads_csv] [orders_csv]
Defaults to the synthetic files in data/sample/.
"""
import sys
from math import erf, sqrt
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "output"
BLUE, ORANGE, GRAY, GRID, MUTED = "#257de0", "#f47230", "#b8b8b8", "#e6e6e6", "#666666"
plt.rcParams.update({"axes.spines.top": False, "axes.spines.right": False, "axes.edgecolor": GRID,
                     "axes.titleweight": "bold", "axes.titlelocation": "left", "figure.dpi": 150})


def z_test(conv_a, n_a, conv_b, n_b):
    p_a, p_b = conv_a / n_a, conv_b / n_b
    p = (conv_a + conv_b) / (n_a + n_b)
    se = sqrt(p * (1 - p) * (1 / n_a + 1 / n_b))
    z = (p_a - p_b) / se if se else 0
    p_value = 2 * (1 - 0.5 * (1 + erf(abs(z) / sqrt(2))))
    return p_a, p_b, z, p_value


def main(ads_path, orders_path, label):
    OUT.mkdir(exist_ok=True)
    ads = pd.read_csv(ads_path)
    orders = pd.read_csv(orders_path, parse_dates=["Created at"])
    ads = ads.rename(columns={"Amount spent (USD)": "spend", "Link clicks": "clicks", "Purchases": "purchases",
                              "Purchases conversion value": "revenue", "Impressions": "impressions"})

    # ---- margins -> break-even ROAS ----
    margin = 1 - orders["COGS"].sum() / orders["Subtotal"].sum()
    breakeven_roas = 1 / margin

    # ---- funnel KPIs per ad ----
    k = ads.groupby(["Ad set name", "Ad name"])[["spend", "impressions", "clicks", "purchases", "revenue"]].sum()
    k["CTR"] = k["clicks"] / k["impressions"]
    k["CPC"] = k["spend"] / k["clicks"]
    k["CVR"] = k["purchases"] / k["clicks"]
    k["CPA"] = k["spend"] / k["purchases"]
    k["ROAS"] = k["revenue"] / k["spend"]
    k["profit"] = k["revenue"] * margin - k["spend"]
    k["clears_breakeven"] = k["ROAS"] >= breakeven_roas
    k = k.sort_values("ROAS", ascending=False)
    total = k[["spend", "revenue", "purchases"]].sum()
    blended_roas = total["revenue"] / total["spend"]

    # ---- A/B tests within each ad set ----
    tests = []
    for adset, g in k.groupby(level=0):
        if len(g) == 2:
            (a, ra), (b, rb) = list(g.droplevel(0).iterrows())
            pa, pb, z, pv = z_test(ra["purchases"], ra["clicks"], rb["purchases"], rb["clicks"])
            tests.append({"ad_set": adset, "variant_a": a, "cvr_a": pa, "variant_b": b, "cvr_b": pb,
                          "lift": pa / pb - 1 if pb else float("nan"), "z": z, "p_value": pv,
                          "significant_95": pv < 0.05})
    tests = pd.DataFrame(tests)

    # ---- budget reallocation: shift spend toward profit per dollar, keep total fixed ----
    # Each ad's budget moves by its profit per dollar, capped at 2x (retargeting audiences
    # saturate) and floored at 25% (keep enough spend on weak ads to keep learning).
    k["profit_per_dollar"] = k["profit"] / k["spend"]
    raw = k["spend"] * (1 + k["profit_per_dollar"]).clip(0.25, 2.0)
    k["recommended_spend"] = raw * total["spend"] / raw.sum()
    k["spend_change"] = k["recommended_spend"] - k["spend"]

    # ---- store-level ----
    aov = orders["Subtotal"].mean()
    per_cust = orders.groupby("Customer").size()
    repeat_rate = (per_cust > 1).mean()
    gross_profit_per_customer = (orders["Subtotal"] - orders["COGS"]).sum() / per_cust.size
    cac = total["spend"] / total["purchases"]
    ltv_cac = gross_profit_per_customer / cac

    # ---- charts ----
    fig, ax = plt.subplots(figsize=(9, 4.6))
    names = [f"{b}\n({a.split(' - ')[0]})" for a, b in k.index]
    cols = [BLUE if c else ORANGE for c in k["clears_breakeven"]]
    ax.barh(names[::-1], k["ROAS"][::-1], color=cols[::-1], height=0.6, edgecolor="white")
    ax.axvline(breakeven_roas, color="#191919", lw=1, ls="--")
    ax.text(breakeven_roas, len(k) - 0.4, f" break-even ROAS {breakeven_roas:.2f}x", fontsize=8)
    for i, v in enumerate(k["ROAS"][::-1]):
        ax.text(v + 0.03, i, f"{v:.2f}x", va="center", fontsize=8)
    ax.set_xlabel("Return on ad spend")
    ax.set_title(f"ROAS by creative vs break-even ({label})")
    ax.grid(axis="x", color=GRID)
    fig.savefig(OUT / "roas_by_creative.png", bbox_inches="tight", facecolor="white")
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(9, 4.2))
    stages = ["Impressions", "Link clicks", "Purchases"]
    vals = [total_imp := ads["impressions"].sum(), ads["clicks"].sum(), ads["purchases"].sum()]
    ax.bar(stages, vals, color=BLUE, width=0.55)
    ax.set_yscale("log")
    for i, v in enumerate(vals):
        rate = "" if i == 0 else f"\n{v / vals[i - 1]:.2%} of previous"
        ax.text(i, v * 1.15, f"{v:,.0f}{rate}", ha="center", fontsize=8.5)
    ax.set_title(f"Paid social funnel ({label})")
    ax.set_ylabel("Count (log scale)")
    fig.savefig(OUT / "funnel.png", bbox_inches="tight", facecolor="white")
    plt.close(fig)

    k.round(4).to_csv(OUT / "creative_kpis.csv")
    tests.round(4).to_csv(OUT / "ab_tests.csv", index=False)
    summary = f"""# Results ({label})

- Spend ${total['spend']:,.0f} -> revenue ${total['revenue']:,.0f}: blended ROAS {blended_roas:.2f}x
- Gross margin {margin:.1%}, so break-even ROAS is {breakeven_roas:.2f}x
- {int(k['clears_breakeven'].sum())} of {len(k)} creatives clear break-even
- CAC ${cac:.2f}, AOV ${aov:.2f}, repeat-purchase rate {repeat_rate:.1%}, LTV:CAC {ltv_cac:.2f}

## A/B tests
{tests.round(4).to_markdown(index=False)}

## Budget reallocation (same total spend)
{k[['spend', 'ROAS', 'profit_per_dollar', 'recommended_spend', 'spend_change']].round(2).to_markdown()}
"""
    (OUT / "results.md").write_text(summary)
    print(summary)


if __name__ == "__main__":
    a = sys.argv[1] if len(sys.argv) > 1 else ROOT / "data/sample/meta_ads_export.csv"
    o = sys.argv[2] if len(sys.argv) > 2 else ROOT / "data/sample/shopify_orders_export.csv"
    main(a, o, "synthetic sample data" if len(sys.argv) < 2 else "store data")
