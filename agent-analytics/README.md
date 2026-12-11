# AI Agent Analytics Pipeline
End-to-end analytics layer on **simulated** AI-agent event data (no real customer data).
1. `generate_events.py` - raw event log (task_started / task_completed / task_failed / feedback) with injected duplicates and nulls.
2. `pipeline.py` - ETL with Pandas: validation, dedup, sessionisation into a star schema (fact_task, dim_agent, dim_user) in SQLite.
3. `metrics.sql` - accuracy, completion, latency, cost per correct task, CSAT, week-over-week change (CTEs, window functions).
4. `analysis.py` - 95% Wilson CIs, two-proportion z-test, Welch t-tests, charts and an auto-written weekly report.
Run: `pip install pandas numpy scipy matplotlib && python generate_events.py && python pipeline.py && python analysis.py`
