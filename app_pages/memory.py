import streamlit as st

memory = st.session_state.nova_memory
st.title("Memory Centre", icon=":material/swap_horiz:")

with st.expander("Save a memory", expanded=False):
    key = st.text_input("Memory name")
    value = st.text_area("Information")
    if st.button("Save memory", icon=":material/save:", type="primary"):
        try:
            memory.save(key, value)
            st.success("Memory saved.")
            st.rerun()
        except Exception as exc:
            st.error(str(exc))

st.subheader("Saved memories")
memories = memory.list()
if memories:
    for item in memories:
        with st.container(border=True):
            st.markdown(f"**{item['key']}**")
            st.write(item["value"])
            st.caption(f"Saved: {item['created_at']}")
            if st.button(
                "Delete",
                key=f"delete_memory_{item['id']}",
                icon=":material/delete:",
                type="tertiary",
            ):
                memory.delete(item["id"])
                st.rerun()
else:
    st.info("No saved memories.")
