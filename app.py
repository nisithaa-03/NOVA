import streamlit as st

from config import settings
from database.db_manager import DatabaseManager
from memory.memory_manager import MemoryManager
from orchestrator import Orchestrator

st.set_page_config(
    page_title="NOVA - Autonomous Intelligence",
    page_icon=":material/neurology:",
    layout="wide",
)

if "nova_db" not in st.session_state:
    st.session_state.nova_db = DatabaseManager(settings.database_path)
    st.session_state.nova_memory = MemoryManager(st.session_state.nova_db)
    st.session_state.nova_orchestrator = Orchestrator(st.session_state.nova_db)
    st.session_state.short_memory = []
    st.session_state.uploaded_dataframe = None
    st.session_state.uploaded_dataset_name = None
    st.session_state.chat_messages = []
    st.session_state.short_memory = []
    conversation_id = st.session_state.nova_db.execute(
        "INSERT INTO conversations (title) VALUES (?)",
        ("NOVA Session",),
    )
    st.session_state.conversation_id = conversation_id

pages = {
    "Workspace": [
        st.Page(
            "app_pages/dashboard.py", title="Dashboard", icon=":material/dashboard:", default=True
        ),
        st.Page("app_pages/assistant.py", title="AI Assistant", icon=":material/robot_2:"),
    ],
    "Intelligence": [
        st.Page("app_pages/knowledge.py", title="Knowledge Hub", icon=":material/library_books:"),
        st.Page(
            "app_pages/research.py", title="Research Workspace", icon=":material/travel_explore:"
        ),
        st.Page("app_pages/data.py", title="Data Intelligence", icon=":material/analytics:"),
    ],
    "Management": [
        st.Page("app_pages/activity.py", title="Agent Activity", icon=":material/monitoring:"),
        st.Page("app_pages/tasks.py", title="Task Manager", icon=":material/task_alt:"),
        st.Page("app_pages/memory.py", title="Memory Centre", icon=":material/swap_horiz:"),
        st.Page("app_pages/reports.py", title="Reports", icon=":material/summarize:"),
        st.Page("app_pages/settings.py", title="Settings", icon=":material/settings:"),
    ],
}

with st.sidebar:
    st.markdown("## NOVA")
    st.caption("Neural Orchestration & Virtual Assistance")

navigation = st.navigation(pages)
navigation.run()
