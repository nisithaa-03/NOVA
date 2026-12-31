import pandas as pd
import streamlit as st

data_agent = st.session_state.nova_orchestrator.data

st.title("Data Intelligence", icon=":material/analytics:")
uploaded = st.file_uploader("Upload CSV or Excel", type=["csv", "xlsx", "xls"])

if uploaded:
    try:
        if uploaded.name.lower().endswith(".csv"):
            df = pd.read_csv(uploaded)
        else:
            df = pd.read_excel(uploaded)
        st.session_state.uploaded_dataframe = df
        st.session_state.uploaded_dataset_name = uploaded.name
        st.success(f"Loaded {uploaded.name}")
    except Exception as exc:
        st.error(f"Could not load the dataset: {exc}")

df = st.session_state.uploaded_dataframe
if df is not None:
    st.subheader("Dataset preview")
    st.dataframe(
        df.head(50), hide_index=True, alt=f"Preview of {st.session_state.uploaded_dataset_name}"
    )

    inspection = data_agent.inspect(df)
    c1, c2, c3 = st.columns(3)
    c1.metric("Rows", inspection["shape"]["rows"], border=True)
    c2.metric("Missing values", inspection["missing"], border=True)
    c3.metric("Duplicate rows", inspection["duplicates"], border=True)

    st.subheader("Column profile")
    st.dataframe(
        inspection["columns"], hide_index=True, alt="Column names, types, and missing values"
    )

    question = st.text_input(
        "Ask a data question", placeholder="Show the top 5 products by revenue"
    )
    if st.button("Analyze", icon=":material/analytics:", type="primary"):
        if not question.strip():
            st.warning("Enter a data question.")
        else:
            result = data_agent.answer(df, question)
            if result["success"]:
                st.write(result["message"])
                st.json(result["result"])
                chart = result["chart"]
                if chart:
                    st.echarts_chart(
                        {
                            "tooltip": {"trigger": "axis"},
                            "dataset": {"source": chart["data"]},
                            "xAxis": {"type": "category"},
                            "yAxis": {},
                            "series": [{"type": "bar"}],
                        },
                        alt=result["chart_alt"],
                    )
            else:
                st.error(result["message"])
else:
    st.info("Upload a CSV or Excel file to begin.")
