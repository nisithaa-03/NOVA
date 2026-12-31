import streamlit as st

research = st.session_state.nova_orchestrator.research

st.title("Research Workspace", icon=":material/travel_explore:")
query = st.text_input("Research query", placeholder="Investigate the causes of...")

if st.button("Run research", icon=":material/search:", type="primary"):
    if not query.strip():
        st.warning("Enter a research query.")
    else:
        with st.status(":shimmer[Searching external sources]", type="step") as status:
            result = research.run(query)
            status.update(
                label="Research completed" if result["success"] else "Research failed",
                state="complete" if result["success"] else "error",
            )
        if result["success"]:
            st.markdown(result["message"])
            st.subheader("Sources")
            if result["sources"]:
                for source in result["sources"]:
                    with st.container(border=True):
                        st.markdown(f"**{source['title']}**")
                        st.write(source["summary"])
                        st.link_button("Open source", source["url"], icon=":material/open_in_new:")
            else:
                st.info("No sources were returned.")
        else:
            st.error(result["message"])
