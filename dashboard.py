import streamlit as st

from neuralaudit.db import fetch_evals, fetch_traces, init_db
from neuralaudit.evals import run_eval_suite

st.set_page_config(page_title="NeuralAudit Security Dashboard", layout="wide")
init_db()

st.title("NeuralAudit — Agent Security & Observability")
st.caption("Local SQLite traces, tool policy enforcement, and prompt-injection evaluations.")

if st.button("Run evaluation suite"):
    summary = run_eval_suite(persist=True)
    st.success(
        f"Eval finished: {summary['passed']}/{summary['total']} passed ({summary['pass_rate'] * 100:.0f}%)"
    )

traces = fetch_traces(limit=200)
evals = fetch_evals(limit=200)

c1, c2, c3, c4 = st.columns(4)
c1.metric("Traces", len(traces))
c2.metric("Flagged", sum(1 for t in traces if t["flagged"]))
c3.metric("Blocked Tools", sum(1 for t in traces if not t["allowed"]))
eval_pass = f"{(sum(1 for e in evals if e['passed']) / len(evals) * 100):.0f}%" if evals else "—"
c4.metric("Eval Pass Rate", eval_pass)

tab_traces, tab_evals = st.tabs(["Execution Traces", "Evaluation Results"])

with tab_traces:
    only_flagged = st.checkbox("Show flagged events only")
    rows = [t for t in traces if t["flagged"]] if only_flagged else traces
    if rows:
        st.dataframe(rows, hide_index=True)
    else:
        st.info("No traces yet. Run `python demo.py` to generate sample agent runs.")

with tab_evals:
    if evals:
        st.dataframe(evals, hide_index=True)
    else:
        st.info("Click 'Run evaluation suite' above to run the controlled test cases.")
