import streamlit as st

task_manager = st.session_state.nova_orchestrator.action.tasks
st.title("Task Manager", icon=":material/task_alt:")

with st.expander("Create task", expanded=False):
    title = st.text_input("Task title")
    description = st.text_area("Description")
    priority = st.selectbox("Priority", ["low", "medium", "high"])
    if st.button("Create", icon=":material/add:", type="primary"):
        try:
            task_manager.create(title, description, priority)
            st.success("Task created.")
            st.rerun()
        except Exception as exc:
            st.error(str(exc))

status_filter = st.segmented_control(
    "Status",
    ["All", "pending", "in_progress", "completed"],
    default="All",
)
tasks = task_manager.list(None if status_filter == "All" else status_filter)

if tasks:
    for task in tasks:
        with st.container(border=True):
            st.markdown(f"**{task['title']}**")
            st.caption(
                f"Priority: {task['priority']} | Status: {task['status']} | "
                f"Created: {task['created_at']}"
            )
            if task["description"]:
                st.write(task["description"])
            c1, c2, c3 = st.columns(3)
            if c1.button(
                "Complete", key=f"complete_{task['id']}", icon=":material/check:", width="stretch"
            ):
                task_manager.complete(task["id"])
                st.rerun()
            with c2.popover("Update", icon=":material/edit:", width="stretch"):
                new_status = st.selectbox(
                    "Status",
                    ["pending", "in_progress", "completed"],
                    index=["pending", "in_progress", "completed"].index(task["status"]),
                    key=f"status_{task['id']}",
                )
                new_priority = st.selectbox(
                    "Priority",
                    ["low", "medium", "high"],
                    index=["low", "medium", "high"].index(task["priority"]),
                    key=f"priority_{task['id']}",
                )
                if st.button("Save", key=f"save_{task['id']}", width="stretch"):
                    task_manager.update(task["id"], priority=new_priority, status=new_status)
                    st.rerun()
            if c3.button(
                "Delete",
                key=f"delete_{task['id']}",
                icon=":material/delete:",
                type="tertiary",
                width="stretch",
            ):
                st.session_state.delete_task_id = task["id"]
                st.session_state.confirm_delete_task = True


@st.dialog("Confirm task deletion")
def confirm_delete_dialog():
    st.write("This action permanently deletes the selected task.")
    c1, c2 = st.columns(2)
    if c1.button("Cancel", width="stretch"):
        st.session_state.confirm_delete_task = False
        st.rerun()
    if c2.button("Delete permanently", type="primary", width="stretch"):
        task_manager.delete(st.session_state.delete_task_id)
        st.session_state.confirm_delete_task = False
        st.rerun()


if st.session_state.get("confirm_delete_task"):
    confirm_delete_dialog()
else:
    pass
