from pathlib import Path

from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer


class ReportGenerator:
    def generate_pdf(self, title: str, sections: dict, output_path: str) -> str:
        path = Path(output_path)
        path.parent.mkdir(parents=True, exist_ok=True)
        doc = SimpleDocTemplate(str(path), pagesize=A4)
        styles = getSampleStyleSheet()
        story = [Paragraph(title, styles["Title"]), Spacer(1, 12)]
        order = [
            "Executive Summary",
            "User Request",
            "Research Findings",
            "Document Insights",
            "Data Analysis",
            "Key Observations",
            "Recommendations",
            "Action Items",
            "References",
        ]
        for heading in order:
            content = sections.get(heading)
            if content is None or str(content).strip() == "":
                continue
            story.append(Paragraph(heading, styles["Heading2"]))
            for paragraph in str(content).split("\n"):
                if paragraph.strip():
                    story.append(
                        Paragraph(paragraph.strip().replace("&", "&amp;"), styles["BodyText"])
                    )
                    story.append(Spacer(1, 6))
        doc.build(story)
        return str(path)
