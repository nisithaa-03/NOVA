import streamlit as st

knowledge = st.session_state.nova_orchestrator.knowledge
db = st.session_state.nova_db

st.title("Knowledge Hub", icon=":material/library_books:")

uploaded = st.file_uploader(
    "Upload PDF documents",
    type=["pdf"],
    accept_multiple_files=True,
)
if uploaded:
    for file in uploaded:
        if st.button(f"Process {file.name}", key=f"process_{file.name}", width="stretch"):
            try:
                with st.spinner("Extracting text, chunking, and embedding"):
                    info = knowledge.upload(file)
                st.success(
                    f"Indexed {info['name']}: {info['page_count']} pages, "
                    f"{info['chunk_count']} chunks."
                )
            except Exception as exc:
                st.error(str(exc))

st.subheader("Uploaded documents")
documents = knowledge.list_documents()
if documents:
    for document in documents:
        with st.container(border=True):
            st.markdown(f"**{document['name']}**")
            st.caption(f"Status: {document['status']} | Pages: {document['page_count']}")
            if st.button(
                "Remove",
                key=f"remove_doc_{document['id']}",
                icon=":material/delete:",
                type="tertiary",
            ):
                knowledge.remove(document["id"])
                st.rerun()
else:
    st.info("No documents uploaded.")

st.subheader("Ask the documents")
question = st.text_input("Question", placeholder="What does the document say about...")
if st.button("Search documents", icon=":material/search:", type="primary"):
    if not question.strip():
        st.warning("Enter a question.")
    else:
        with st.spinner("Retrieving relevant passages"):
            answer = knowledge.answer(question)
        if answer["success"]:
            st.markdown(answer["message"])
            if answer["sources"]:
                st.subheader("References")
                for source in answer["sources"]:
                    st.caption(
                        f"{source['document_name']} - Page {source['page_number']} "
                        f"(similarity {source['score']:.3f})"
                    )
                    st.write(source["content"][:500])
        else:
            st.error(answer["message"])
