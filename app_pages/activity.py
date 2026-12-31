import streamlit as st

db = st.session_state.nova_db
st.title("Agent Activity", icon=":material/monitoring:")

rows = db.query("SELECT * FROM agent_execution_logs ORDER BY created_at DESC LIMIT 100")
if rows:
    st.dataframe(
        [dict(row) for row in rows],
        hide_index=True,
        alt="NOVA agent execution logs",
    )
else:
    st.info("No agent executions have been recorded.")
