"""Generate synthetic raw agent events (JSON lines flattened to CSV). All data is simulated."""
import numpy as np, pandas as pd
rng = np.random.default_rng(42)
N_TASKS, N_USERS = 6000, 400
agents = {"agent_v1": dict(acc=0.78, lat=9.0, tok=1800, csat=3.9),
          "agent_v2": dict(acc=0.83, lat=7.5, tok=1500, csat=4.1)}
start = pd.Timestamp("2026-09-01")
rows = []
for t in range(N_TASKS):
    a = rng.choice(list(agents)); p = agents[a]
    user = f"u{rng.integers(1, N_USERS+1):04d}"
    ts = start + pd.Timedelta(seconds=int(rng.integers(0, 56*86400)))
    tid = f"t{t:06d}"
    rows.append((f"e{t}a", ts, tid, user, a, "task_started", None, None, None, None))
    lat = max(1.0, rng.normal(p["lat"], 2.5))
    done = rng.random() < 0.92
    correct = int(done and rng.random() < p["acc"] / 0.92)
    tin = int(rng.normal(p["tok"] * .6, 250)); tout = int(rng.normal(p["tok"] * .4, 200))
    if done:
        rows.append((f"e{t}b", ts + pd.Timedelta(seconds=lat), tid, user, a, "task_completed",
                     correct, max(tin, 50), max(tout, 20), round(lat, 2)))
    else:
        rows.append((f"e{t}b", ts + pd.Timedelta(seconds=lat), tid, user, a, "task_failed",
                     0, max(tin, 50), 0, round(lat, 2)))
    if rng.random() < 0.35:
        s = int(np.clip(round(rng.normal(p["csat"] + (0.4 if correct else -0.9), 0.9)), 1, 5))
        rows.append((f"e{t}c", ts + pd.Timedelta(seconds=lat + 30), tid, user, a, "feedback", s, None, None, None))
df = pd.DataFrame(rows, columns=["event_id","event_ts","task_id","user_id","agent_id","event_type",
                                 "value","input_tokens","output_tokens","latency_s"])
# inject dirty rows to exercise validation
dirty = df.sample(40, random_state=1).copy(); dirty["event_id"] = dirty["event_id"] + "_dup"
df = pd.concat([df, dirty.head(20), dirty.tail(20).assign(user_id=None)], ignore_index=True)
df.to_csv("raw_events.csv", index=False)
print("raw events:", len(df))
