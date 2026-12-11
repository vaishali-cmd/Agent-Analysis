import os, sqlite3, subprocess, sys
import pandas as pd, plotly.express as px, streamlit as st

# Build the warehouse automatically if it does not exist (needed on Streamlit Cloud)
if not os.path.exists("warehouse.db"):
    if not os.path.exists("raw_events.csv"):
        subprocess.run([sys.executable, "generate_events.py"], check=True)
    subprocess.run([sys.executable, "pipeline.py"], check=True)

st.set_page_config(page_title="AI Agent Analytics", layout="wide")
st.title("AI Agent Analytics Dashboard (simulated data)")
df = pd.read_sql("SELECT * FROM fact_task", sqlite3.connect("warehouse.db"))

agents = st.sidebar.multiselect("Agent", sorted(df.agent_id.unique()), default=sorted(df.agent_id.unique()))
d = df[df.agent_id.isin(agents)]
if d.empty:
    st.warning("Select at least one agent."); st.stop()

c1, c2, c3, c4 = st.columns(4)
c1.metric("Tasks", f"{len(d):,}")
c2.metric("Accuracy", f"{d.is_correct.sum()/d.completed.sum():.1%}")
c3.metric("Avg latency (s)", f"{d.latency_s.mean():.1f}")
c4.metric("Avg CSAT", f"{d.csat.mean():.2f}")

wk = d[d.completed == 1].groupby(["week", "agent_id"]).is_correct.mean().reset_index()
st.plotly_chart(px.line(wk, x="week", y="is_correct", color="agent_id", markers=True, title="Weekly accuracy by agent"), width='stretch')

cost = d.groupby("agent_id").apply(lambda g: g.cost_usd.sum() / g.is_correct.sum()).reset_index(name="cost_per_correct_task")
st.plotly_chart(px.bar(cost, x="agent_id", y="cost_per_correct_task", title="Cost per correct task (USD)"), width='stretch')
