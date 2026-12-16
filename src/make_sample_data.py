"""Generate a SYNTHETIC sample in the same column layout as a Meta Ads Manager export
and a Shopify orders export, so the toolkit can be run end to end without real data.

The numbers here are invented. Replace data/sample/ with your own exports to analyse a
real store (column names are listed in README.md).
"""
from pathlib import Path

import numpy as np
import pandas as pd

rng = np.random.default_rng(42)
OUT = Path(__file__).resolve().parents[1] / "data/sample"
OUT.mkdir(parents=True, exist_ok=True)

ads = [("Prospecting - Broad", "UGC video A"), ("Prospecting - Broad", "UGC video B"),
       ("Prospecting - Interests", "Static carousel"), ("Prospecting - Interests", "Lifestyle image"),
       ("Retargeting - 7 day", "Discount offer"), ("Retargeting - 7 day", "Social proof")]
ctr = {"UGC video A": .021, "UGC video B": .015, "Static carousel": .011, "Lifestyle image": .009,
       "Discount offer": .028, "Social proof": .024}
cvr = {"UGC video A": .034, "UGC video B": .027, "Static carousel": .022, "Lifestyle image": .018,
       "Discount offer": .055, "Social proof": .047}
rows = []
for day in pd.date_range("2025-03-01", "2025-04-30"):
    for adset, ad in ads:
        spend = rng.uniform(4, 9) if adset.startswith("Pros") else rng.uniform(2, 4)
        cpm = rng.normal(14, 2)
        imps = int(spend / cpm * 1000)
        clicks = rng.binomial(imps, ctr[ad])
        purchases = rng.binomial(clicks, cvr[ad])
        value = float(np.sum(rng.normal(38, 9, purchases).clip(18)))
        rows.append([day.date(), "Spring launch", adset, ad, round(spend, 2), imps, clicks, purchases, round(value, 2)])
pd.DataFrame(rows, columns=["Day", "Campaign name", "Ad set name", "Ad name", "Amount spent (USD)", "Impressions",
                            "Link clicks", "Purchases", "Purchases conversion value"]).to_csv(OUT / "meta_ads_export.csv", index=False)

orders, n = [], 0
for day in pd.date_range("2025-01-15", "2025-05-31"):
    for _ in range(rng.poisson(1.6)):
        n += 1
        cust = f"C{rng.integers(1, 260):04d}"
        sub = round(float(rng.normal(38, 9)), 2)
        orders.append([f"#{1000+n}", day.date(), cust, max(sub, 18), round(rng.uniform(0.35, 0.45) * max(sub, 18), 2),
                       rng.choice(["Paid social", "Organic", "Direct", "Email"], p=[.6, .15, .15, .1])])
pd.DataFrame(orders, columns=["Name", "Created at", "Customer", "Subtotal", "COGS", "Source"]).to_csv(
    OUT / "shopify_orders_export.csv", index=False)
print("Synthetic sample written to", OUT)
