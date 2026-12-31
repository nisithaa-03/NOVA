import streamlit as st

db = st.session_state.nova_db

st.title("Dashboard", icon=":material/dashboard:")
st.caption("Real-time workspace overview")

conversations = db.query("SELECT COUNT(*) AS count FROM conversations")[0]["count"]
documents = db.query("SELECT COUNT(*) AS count FROM documents")[0]["count"]
researches = db.query(
    "SELECT COUNT(*) AS count FROM agent_execution_logs WHERE agent_name LIKE '%Research%'"
)[0]["count"]
executions = db.query("SELECT COUNT(*) AS count FROM agent_execution_logs")[0]["count"]
pending = db.query("SELECT COUNT(*) AS count FROM tasks WHERE status != 'completed'")[0]["count"]

with st.container(horizontal=True):
    st.metric("Conversations", conversations, border=True)
    st.metric("Documents", documents, border=True)
    st.metric("Research runs", researches, border=True)
    st.metric("Agent executions", executions, border=True)
    st.metric("Pending tasks", pending, border=True)

col1, col2 = st.columns(2)
with col1:
    with st.card("Recent activity", icon=":material/history:"):
        rows = db.query("SELECT * FROM agent_execution_logs ORDER BY created_at DESC LIMIT 8")
        if rows:
            st.dataframe(
                [dict(row) for row in rows],
                hide_index=True,
                alt="Recent NOVA agent execution activity",
            )
        else:
            st.info("No agent activity yet.")
with col2:
    with st.card("Active tasks", icon=":material/task_alt:"):
        rows = db.query(
            """
            SELECT id, title, priority, status
            FROM tasks
            WHERE status != 'completed'
            ORDER BY created_at DESC
            LIMIT 8
            """
        )
        if rows:
            st.dataframe([dict(row) for row in rows], hide_index=True, alt="Active NOVA tasks")
        else:
            st.success("No pending tasks.")
