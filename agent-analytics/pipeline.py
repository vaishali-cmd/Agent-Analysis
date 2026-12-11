"""ETL: raw_events.csv -> validated star schema in SQLite (warehouse.db)."""
import sqlite3, pandas as pd
COST_IN, COST_OUT = 3.0/1e6, 15.0/1e6   # assumed USD per token
raw = pd.read_csv("raw_events.csv", parse_dates=["event_ts"])
n0 = len(raw)
# --- validation / cleaning ---
raw = raw.drop_duplicates(subset=["task_id", "event_type"])
raw = raw.dropna(subset=["user_id", "task_id", "agent_id", "event_ts"])
raw = raw[raw["event_type"].isin(["task_started","task_completed","task_failed","feedback"])]
print(f"validation: {n0} -> {len(raw)} rows ({n0-len(raw)} rejected)")
start = raw[raw.event_type=="task_started"].set_index("task_id")["event_ts"].rename("start_ts")
end = raw[raw.event_type.isin(["task_completed","task_failed"])].set_index("task_id")
fb = raw[raw.event_type=="feedback"].set_index("task_id")["value"].rename("csat")
fact = end[["user_id","agent_id","event_ts","event_type","value","input_tokens","output_tokens","latency_s"]].copy()
fact = fact.join(start, how="inner").join(fb)
fact = fact.rename(columns={"event_ts":"end_ts","value":"is_correct"}).reset_index()
fact["completed"] = (fact.event_type=="task_completed").astype(int)
fact["cost_usd"] = fact.input_tokens*COST_IN + fact.output_tokens*COST_OUT
fact["week"] = fact.start_ts.dt.to_period("W-SUN").dt.start_time.dt.strftime("%Y-%m-%d")
fact = fact.drop(columns="event_type")
fact["is_correct"] = fact["is_correct"].astype(int)
con = sqlite3.connect("warehouse.db")
con.executescript("""DROP TABLE IF EXISTS fact_task; DROP TABLE IF EXISTS dim_agent; DROP TABLE IF EXISTS dim_user;""")
pd.DataFrame({"agent_id": sorted(fact.agent_id.unique())}).to_sql("dim_agent", con, index=False)
pd.DataFrame({"user_id": sorted(fact.user_id.unique())}).to_sql("dim_user", con, index=False)
fact.to_sql("fact_task", con, index=False)
con.execute("CREATE INDEX ix_fact_agent_week ON fact_task(agent_id, week)")
con.commit(); print("fact_task rows:", len(fact))
