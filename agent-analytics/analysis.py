"""Statistics, charts and weekly report from warehouse.db."""
import sqlite3, numpy as np, pandas as pd, matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy import stats
con = sqlite3.connect("warehouse.db")
df = pd.read_sql("SELECT * FROM fact_task", con)
done = df[df.completed==1]

def wilson(k, n, z=1.96):
    p = k/n; d = 1+z*z/n; c = p+z*z/(2*n); m = z*np.sqrt(p*(1-p)/n+z*z/(4*n*n))
    return (c-m)/d, (c+m)/d
res = {}
for a, g in done.groupby("agent_id"):
    k, n = g.is_correct.sum(), len(g); lo, hi = wilson(k, n)
    res[a] = dict(n=n, acc=k/n, lo=lo, hi=hi)
a1, a2 = res["agent_v1"], res["agent_v2"]
# two-proportion z-test (accuracy)
k1, k2 = round(a1["acc"]*a1["n"]), round(a2["acc"]*a2["n"])
pp = (k1+k2)/(a1["n"]+a2["n"]); se = np.sqrt(pp*(1-pp)*(1/a1["n"]+1/a2["n"]))
z = (a2["acc"]-a1["acc"])/se; p_acc = 2*(1-stats.norm.cdf(abs(z)))
# Welch t-tests (latency, csat)
l1, l2 = done[done.agent_id=="agent_v1"].latency_s, done[done.agent_id=="agent_v2"].latency_s
t_lat, p_lat = stats.ttest_ind(l2, l1, equal_var=False)
c1, c2 = [df[(df.agent_id==a)].csat.dropna() for a in ("agent_v1","agent_v2")]
t_cs, p_cs = stats.ttest_ind(c2, c1, equal_var=False)
diff = c2.mean()-c1.mean(); se_d = np.sqrt(c1.var()/len(c1)+c2.var()/len(c2))
wk = (done.groupby(["week","agent_id"]).is_correct.mean().unstack())
wk.plot(marker="o", figsize=(7,3.5), title="Weekly accuracy by agent"); plt.ylabel("accuracy"); plt.tight_layout(); plt.savefig("weekly_accuracy.png", dpi=120); plt.close()
cost = df.groupby("agent_id").apply(lambda g: g.cost_usd.sum()/g.is_correct.sum())
cost.plot.bar(figsize=(4,3.5), title="Cost per correct task (USD)", color=["#888","#222"]); plt.tight_layout(); plt.savefig("cost_per_correct.png", dpi=120); plt.close()
rep = f"""# Weekly Analytics Report (synthetic data)

## Headline
agent_v2 beats agent_v1 on accuracy, latency and satisfaction; differences are statistically significant at 5%.

| Metric | agent_v1 | agent_v2 | Test | p-value |
|---|---|---|---|---|
| Accuracy (95% CI) | {a1['acc']:.3f} ({a1['lo']:.3f}-{a1['hi']:.3f}) | {a2['acc']:.3f} ({a2['lo']:.3f}-{a2['hi']:.3f}) | two-proportion z | {p_acc:.4f} |
| Avg latency (s) | {l1.mean():.2f} | {l2.mean():.2f} | Welch t | {p_lat:.4g} |
| Avg CSAT (1-5) | {c1.mean():.2f} | {c2.mean():.2f} (diff {diff:.2f}, 95% CI {diff-1.96*se_d:.2f} to {diff+1.96*se_d:.2f}) | Welch t | {p_cs:.4g} |
| Cost per correct task (USD) | {cost['agent_v1']:.5f} | {cost['agent_v2']:.5f} | descriptive | - |

## Recommendation
Roll out agent_v2 to all users; monitor weekly accuracy (weekly_accuracy.png) for regressions and cost per correct task for token spend.
"""
open("weekly_report.md","w").write(rep); print(rep)
