# E-commerce & Digital Marketing Analytics Project

I ran a Shopify store end to end, from product listings to paid acquisition, and used its data to decide where each advertising dollar should go. This repository documents what I did, analyzes my real Meta Ads campaign data, and includes a Python toolkit for judging paid social campaigns on profit rather than ROAS.

**Status:** Completed (January 2025 to October 2026) · Independent Project

## Results

| Metric | Result |
|---|---|
| Total store sales | **$4,000+** |
| Best Meta Ads campaign | **2.4x ROAS** (every $1 of ad spend returned $2.40 in sales) |
| Products tested with paid ads | **6**, narrowed to 1 winner |
| Winner's cost per purchase | **$51.50**, vs. $92 across all products |

Sales and ROAS come from Shopify and Ads Manager. The campaign export below covers spend and the funnel; most of the store's sales came from the winning campaign.

## What I did

**Store operations.** Set up and ran the Shopify store: product pages, pricing, fulfillment and customer service. I used generative AI tools to streamline store workflows. Running the store also showed me how much time customer inquiries take, which led directly to my next project: [Sorted](https://github.com/markdc21/sorted-ai-helpdesk), an AI help desk I built to answer customer inquiries for Shopify stores.

**Paid acquisition.** Built and managed Meta Ads campaigns, split between prospecting (new audiences) and retargeting (people who had already visited). I A/B tested creative assets and used the results to decide which ads to scale.

**Measurement.** Tracked conversion rate, customer acquisition cost (CAC), average order value (AOV) and ROAS in Shopify Analytics and Ads Manager, and moved budget toward the ad sets that were profitable after product costs, not just the ones with the highest ROAS.

## Campaign data: testing products to find a winner

The Ads Manager export in [`data/meta/`](data/meta/) covers 11 sales campaigns across 6 products. It is a partial export (it leaves out some campaigns and the purchase-value column), so the totals below are a floor, and ROAS comes from Ads Manager directly rather than from this file.

| | All products | Knee brace |
|---|---|---|
| Ad spend | $2,401 | $1,236 |
| Impressions | 77,981 | 52,252 |
| Link clicks (CTR) | 1,607 | 1,007 (1.93%) |
| Adds to cart | 117 | 80 |
| Checkouts started | 65 | 52 |
| Purchases tracked by the Meta pixel | 26 | 24 |
| Cost per purchase | $92 | **$51.50** |

**How I used it.** I ran small test budgets on each product, then cut the ones that did not convert and moved the budget to the winner. The red light mask, EMS toning products, saffron supplement and tea tree product took $1,165 of spend between them and produced 2 tracked purchases. The knee brace produced 24 on about half of total spend, so it got the budget.

![Product testing](output/real_product_testing.png)

![Knee brace funnel](output/real_knee_brace_funnel.png)

The funnel shows where to work next: 8% of landing page visitors added to cart, but only about half of checkouts were completed, which suggests checkout friction such as shipping cost or trust signals, although the pixel also misses some purchases.

### Bayesian check: was the winner real, or luck?

With budgets this small, a classic significance test often can't separate products in time to act. `src/bayesian_tests.py` fits a beta-binomial model to every product and answers the question a marketer actually asks: how likely is it that one product truly converts better?

- **Knee brace vs. all other products:** there is a **>99.9% probability** the knee brace has the higher click-to-purchase rate, with a median lift of about 4.5x. Even the pessimistic 5th-percentile estimate is +118%. Scaling it was the right call.
- **The red light mask had the best add-to-cart rate (19%)**, with an 84% probability of being the best product at that step, but only 2 of its 20 carts reached checkout. The product page worked; the price or checkout did not. That is a different fix from a bad ad.
- **Method detail:** I use empirical-Bayes priors centered on the pooled rate. With a flat prior, a product with 39 clicks and no sales looks almost as likely to be "best" as the proven winner, which would have led to wasted spend.

![Bayesian comparison](output/real_bayesian_knee_vs_rest.png)

Full tables with credible intervals, probability-to-be-best and expected loss: [output/bayesian_results.md](output/bayesian_results.md).

### What I would do differently

- Fix the checkout drop-off before scaling spend, by testing a free-shipping threshold and trust badges, since about half of started checkouts were abandoned.
- Save daily, ad-level exports with purchase values from the start, so the toolkit below could run on the store's real numbers instead of a sample.

## The analysis toolkit

`src/ads_analysis.py` takes a Meta Ads Manager export and a Shopify orders export and answers five questions:

1. **Is each ad actually profitable?** ROAS alone is misleading. The script computes gross margin from the orders file and the **break-even ROAS** (1 ÷ margin). At a 60% margin an ad needs 1.66x just to break even, so a 1.5x ROAS ad loses money.
2. **Where does the funnel leak?** Click-through rate, cost per click, click-to-purchase rate and cost per acquisition for every creative.
3. **Did the creative test produce a real winner?** A two-proportion z-test on conversion rate for each pair of creatives in the same ad set. Small stores rarely get enough clicks for significance, and the script says so instead of declaring a winner from noise.
4. **How should the budget move?** It shifts spend toward profit per dollar while keeping total spend fixed, capping any increase at 2x (retargeting audiences run out) and keeping at least 25% on weaker ads so testing continues.
5. **Is acquisition sustainable?** Repeat-purchase rate, gross profit per customer and LTV:CAC.

### Example output

The ad-level toolkit needs a daily, ad-level export with purchase values, which the export above does not include. Until that export is available, the repository ships with a **synthetic** sample in the same column layout as real exports, so the toolkit runs end to end. The numbers in these charts are invented and are not my store's results.

![ROAS by creative](output/roas_by_creative.png)

![Funnel](output/funnel.png)

The full example report, with the A/B tests and the reallocation table, is in [output/results.md](output/results.md).

### Run it on your own store

```bash
pip install -r requirements.txt
python src/ads_analysis.py path/to/meta_export.csv path/to/shopify_orders.csv
```

Expected columns:

- **Meta Ads export** (Ads Manager → Reports → export by day and ad): `Day`, `Campaign name`, `Ad set name`, `Ad name`, `Amount spent (USD)`, `Impressions`, `Link clicks`, `Purchases`, `Purchases conversion value`
- **Shopify orders export**: `Name`, `Created at`, `Customer`, `Subtotal`, `COGS`, `Source`

## Principles behind the toolkit

- **Judge ads on profit, not ROAS.** An ad has to clear break-even ROAS after product costs before it earns more budget.
- **Retargeting ROAS overstates what more spend would return.** The audience is small and already interested, so the toolkit caps how fast its budget can grow.
- **Don't call a test from noise.** A creative only "wins" when the conversion difference is statistically significant.

Tools: Shopify Analytics, Meta Ads Manager, Python, Bayesian A/B testing, pytest, GitHub Actions, Excel, generative AI tools.
