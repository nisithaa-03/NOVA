import streamlit as st

from reports.report_generator import ReportGenerator

st.title("Reports", icon=":material/summarize:")
request = st.text_area("User request")

if st.button("Generate report", icon=":material/description:", type="primary"):
    if not request.strip():
        st.warning("Enter the report request.")
    else:
        result = st.session_state.nova_orchestrator.execute(
            request,
            st.session_state.uploaded_dataframe,
        )
        sections = {
            "Executive Summary": result["combined"][:1200],
            "User Request": request,
            "Research Findings": "\n".join(
                str(item["result"].get("message", ""))
                for item in result["results"]
                if item["agent"] == "Research Agent"
            ),
            "Document Insights": "\n".join(
                str(item["result"].get("message", ""))
                for item in result["results"]
                if item["agent"] == "Knowledge Agent"
            ),
            "Data Analysis": "\n".join(
                str(item["result"].get("result", item["result"].get("message", "")))
                for item in result["results"]
                if item["agent"] == "Data Intelligence Agent"
            ),
            "Key Observations": "Generated from the completed NOVA agent operations.",
            "Action Items": "\n".join(
                str(item["result"].get("outputs", item["result"].get("message", "")))
                for item in result["results"]
                if item["agent"] == "Action Agent"
            ),
            "References": "\n".join(
                f"{source.get('title', '')}: {source.get('url', '')}"
                for item in result["results"]
                for source in item["result"].get("sources", [])
                if isinstance(source, dict)
            ),
        }
        output = "uploads/nova_report.pdf"
        generator = ReportGenerator()
        generator.generate_pdf("NOVA Intelligence Report", sections, output)
        with open(output, "rb") as report_file:
            st.download_button(
                "Download PDF",
                report_file,
                file_name="NOVA_Report.pdf",
                mime="application/pdf",
                icon=":material/download:",
                width="stretch",
            )
