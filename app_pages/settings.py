import streamlit as st

from config import settings

st.title("Settings", icon=":material/settings:")

with st.card("Gemini configuration", icon=":material/key:"):
    st.text_input(
        "Model",
        value=settings.gemini_model,
        disabled=True,
        help="Set GEMINI_MODEL in .env.",
    )
    st.text_input(
        "Embedding model",
        value=settings.embedding_model,
        disabled=True,
        help="Set GEMINI_EMBEDDING_MODEL in .env.",
    )
    if settings.gemini_api_key:
        st.success("Gemini API key is configured.")
    else:
        st.warning("GEMINI_API_KEY is missing. Copy .env.example to .env and add your key.")

with st.card("System limits", icon=":material/tune:"):
    st.write(f"Maximum upload size: {settings.max_upload_mb} MB")
    st.write(f"RAG chunk size: {settings.rag_chunk_size}")
    st.write(f"RAG overlap: {settings.rag_chunk_overlap}")
    st.write(f"RAG top-K: {settings.rag_top_k}")
    st.write(f"Short-term history limit: {settings.short_term_limit}")
