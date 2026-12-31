import time

from google import genai

from config import settings
from tools.web_search import WebSearchTool


class ResearchAgent:
    name = "Research Agent"

    def __init__(self):
        self.search = WebSearchTool()
        self.client = (
            genai.Client(api_key=settings.gemini_api_key) if settings.gemini_api_key else None
        )

    def run(self, request: str) -> dict:
        start = time.time()
        try:
            search = self.search.search(request)
            results = search.get("results", [])
            if not results:
                return {
                    "success": False,
                    "message": search.get("warning") or "No search results were returned.",
                    "sources": [],
                    "duration_ms": int((time.time() - start) * 1000),
                }
            if not self.client:
                return {
                    "success": True,
                    "message": "Search completed, but Gemini summarization is unavailable.",
                    "sources": results,
                    "warning": "GEMINI_API_KEY is not configured.",
                    "duration_ms": int((time.time() - start) * 1000),
                }
            source_text = "\n\n".join(
                f"Title: {r['title']}\nURL: {r['url']}\nSummary: {r['summary']}" for r in results
            )
            prompt = (
                "Synthesize the following real search results for the user's request. "
                "Separate verified findings from uncertainty, and cite sources by title and URL. "
                "Do not invent sources or facts.\n\n"
                f"User request: {request}\n\nSearch results:\n{source_text}"
            )
            response = self.client.models.generate_content(
                model=settings.gemini_model, contents=prompt
            )
            return {
                "success": True,
                "message": response.text or "No summary was generated.",
                "sources": results,
                "provider": search.get("provider"),
                "duration_ms": int((time.time() - start) * 1000),
            }
        except Exception as exc:
            return {
                "success": False,
                "message": f"Research failed: {exc}",
                "sources": [],
                "duration_ms": int((time.time() - start) * 1000),
            }
