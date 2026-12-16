# Bayesian product comparison (real campaign export)

Knee brace vs all other products pooled, click-to-purchase rate:
probability knee brace is better = 0.9996, median lift = 452%,
5th-percentile lift = 118%

## Landing page view -> add to cart
|                      |   observed_rate |   ci_low |   ci_high |   prob_best |   expected_loss |
|:---------------------|----------------:|---------:|----------:|------------:|----------------:|
| Red light mask       |          0.1869 |   0.1012 |    0.2134 |      0.8441 |          0.0032 |
| EMS toning products  |          0.131  |   0.0647 |    0.171  |      0.1479 |          0.0441 |
| Tea tree product     |          0      |   0.0154 |    0.1164 |      0.0067 |          0.1016 |
| Knee brace           |          0.0806 |   0.0649 |    0.0978 |      0.0008 |          0.0758 |
| Saffron supplement   |          0.0253 |   0.0176 |    0.0895 |      0.0005 |          0.1095 |
| Light therapy device |          0.0252 |   0.0169 |    0.0681 |      0      |          0.118  |

## Link click -> purchase
|                      |   observed_rate |   ci_low |   ci_high |   prob_best |   expected_loss |
|:---------------------|----------------:|---------:|----------:|------------:|----------------:|
| Knee brace           |          0.0238 |   0.0152 |    0.0335 |      0.7996 |          0.0017 |
| Tea tree product     |          0      |   0.0001 |    0.0365 |      0.0906 |          0.0161 |
| Red light mask       |          0.0072 |   0.001  |    0.0277 |      0.0562 |          0.0155 |
| Saffron supplement   |          0      |   0.0001 |    0.022  |      0.022  |          0.0196 |
| EMS toning products  |          0      |   0.0001 |    0.0214 |      0.0204 |          0.0198 |
| Light therapy device |          0.0044 |   0.0007 |    0.0188 |      0.0113 |          0.0186 |
