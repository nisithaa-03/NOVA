import uuid

import streamlit as st

from config import settings

orchestrator = st.session_state.nova_orchestrator

st.title("AI Assistant", icon=":material/robot_2:")
st.caption("Orchestrated intelligence across research, knowledge, data, and actions")

prompt = st.chat_input(
    "Ask NOVA to research, analyze, calculate, check weather, or manage tasks",
    accept_file="multiple",
    submit_mode="disable",
)

if not st.session_state.chat_messages:
    st.caption("Try an example")
    selected = st.pills(
        "Examples",
        [
            "Research AI trends",
            "Calculate 18% of 450",
            "Check weather in Mumbai",
            "Create a high priority task to review report",
        ],
        label_visibility="collapsed",
    )
    if selected:
        prompt = selected

for message in st.session_state.chat_messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])
        if message.get("operations"):
            with st.status("Agent execution", type="compact", state="complete"):
                for operation in message["operations"]:
                    with st.status(
                        f"{operation['agent']} - {operation['status']}",
                        type="step",
                        state="complete",
                    ):
                        st.write(f"Tool: {operation['tool']}")
                        st.write(f"Duration: {operation['duration_ms']} ms")

if prompt:
    files = getattr(prompt, "files", []) if hasattr(prompt, "files") else []
    text = prompt.text if hasattr(prompt, "text") else prompt
    st.session_state.chat_messages.append(
        {
            "id": uuid.uuid4().hex,
            "role": "user",
            "content": text or "Please process the attached files.",
        }
    )
    st.session_state.nova_db.execute(
        "INSERT INTO messages (conversation_id, role, content) VALUES (?, ?, ?)",
        (st.session_state.conversation_id, "user", text or "Please process the attached files."),
    )
    st.session_state.short_memory.append(
        {
            "role": "user",
            "content": text or "Please process the attached files.",
        }
    )
    with st.chat_message("user"):
        if text:
            st.write(text)
        for uploaded in files:
            st.caption(uploaded.name)

    with st.chat_message("assistant"):
        with st.status(":shimmer[Orchestrating agents]", type="compact") as status:
            result = orchestrator.execute(
                text or "Process the attached files.",
                st.session_state.uploaded_dataframe,
            )
            status.update(
                label=f"Completed {len(result['operations'])} agent operation(s)",
                state="complete",
            )
            for operation in result["operations"]:
                with st.status(
                    f"{operation['agent']} - {operation['status']}",
                    type="step",
                    state="complete",
                ):
                    st.write(f"Tool: {operation['tool']}")
                    st.write(f"Duration: {operation['duration_ms']} ms")
        st.markdown(result["combined"])

    st.session_state.chat_messages.append(
        {
            "id": uuid.uuid4().hex,
            "role": "assistant",
            "content": result["combined"],
            "operations": result["operations"],
        }
    )
    st.session_state.nova_db.execute(
        "INSERT INTO messages (conversation_id, role, content) VALUES (?, ?, ?)",
        (st.session_state.conversation_id, "assistant", result["combined"]),
    )
    st.session_state.short_memory.append({"role": "assistant", "content": result["combined"]})
    st.session_state.short_memory = st.session_state.short_memory[-settings.short_term_limit :]
