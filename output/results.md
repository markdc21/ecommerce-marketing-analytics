# Results (synthetic sample data)

- Spend $1,970 -> revenue $2,921: blended ROAS 1.48x
- Gross margin 60.2%, so break-even ROAS is 1.66x
- 3 of 6 creatives clear break-even
- CAC $24.62, AOV $37.85, repeat-purchase rate 42.4%, LTV:CAC 1.39

## A/B tests
| ad_set                  | variant_a       |   cvr_a | variant_b       |   cvr_b |   lift |      z |   p_value | significant_95   |
|:------------------------|:----------------|--------:|:----------------|--------:|-------:|-------:|----------:|:-----------------|
| Prospecting - Broad     | UGC video A     |  0.0298 | UGC video B     |  0.0222 | 0.3388 | 0.7271 |    0.4672 | False            |
| Prospecting - Interests | Static carousel |  0.0176 | Lifestyle image |  0.0157 | 0.1173 | 0.1734 |    0.8624 | False            |
| Retargeting - 7 day     | Discount offer  |  0.0699 | Social proof    |  0.0531 | 0.3156 | 0.911  |    0.3623 | False            |

## Budget reallocation (same total spend)
|                                                |   spend |   ROAS |   profit_per_dollar |   recommended_spend |   spend_change |
|:-----------------------------------------------|--------:|-------:|--------------------:|--------------------:|---------------:|
| ('Retargeting - 7 day', 'Discount offer')      |  177.88 |   5.3  |                2.19 |              449    |         271.12 |
| ('Retargeting - 7 day', 'Social proof')        |  189.22 |   3.05 |                0.83 |              437.93 |         248.71 |
| ('Prospecting - Broad', 'UGC video A')         |  402    |   1.72 |                0.04 |              525.97 |         123.97 |
| ('Prospecting - Broad', 'UGC video B')         |  396.43 |   0.77 |               -0.54 |              231.09 |        -165.34 |
| ('Prospecting - Interests', 'Static carousel') |  405.92 |   0.65 |               -0.61 |              199.99 |        -205.93 |
| ('Prospecting - Interests', 'Lifestyle image') |  398.16 |   0.35 |               -0.79 |              125.63 |        -272.53 |
