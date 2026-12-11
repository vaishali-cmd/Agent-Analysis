# Weekly Analytics Report (synthetic data)

## Headline
agent_v2 beats agent_v1 on accuracy, latency and satisfaction; differences are statistically significant at 5%.

| Metric | agent_v1 | agent_v2 | Test | p-value |
|---|---|---|---|---|
| Accuracy (95% CI) | 0.842 (0.828-0.855) | 0.906 (0.895-0.917) | two-proportion z | 0.0000 |
| Avg latency (s) | 9.01 | 7.58 | Welch t | 1.424e-97 |
| Avg CSAT (1-5) | 3.94 | 4.18 (diff 0.24, 95% CI 0.16 to 0.32) | Welch t | 7.118e-09 |
| Cost per correct task (USD) | 0.01701 | 0.01321 | descriptive | - |

## Recommendation
Roll out agent_v2 to all users; monitor weekly accuracy (weekly_accuracy.png) for regressions and cost per correct task for token spend.
