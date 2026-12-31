import time

from google import genai

from agents.action_agent import ActionAgent
from agents.data_agent import DataAgent
from agents.knowledge_agent import KnowledgeAgent
from agents.research_agent import ResearchAgent
from config import settings
from database.db_manager import DatabaseManager


class Orchestrator:
    def __init__(self, db: DatabaseManager):
        self.db = db
        self.research = ResearchAgent()
        self.knowledge = KnowledgeAgent(db)
        self.data = DataAgent()
        self.action = ActionAgent(db)
        self.client = (
            genai.Client(api_key=settings.gemini_api_key) if settings.gemini_api_key else None
        )

    def route(self, request: str) -> list[str]:
        lower = request.lower()
        agents = []
        if any(
            word in lower
            for word in ("research", "search", "latest", "investigate", "find out", "cause")
        ):
            agents.append("research")
        if any(word in lower for word in ("pdf", "document", "uploaded", "paper", "report")):
            agents.append("knowledge")
        if any(
            word in lower
            for word in (
                "csv",
                "excel",
                "dataset",
                "sales",
                "revenue",
                "trend",
                "average",
                "top ",
                "missing",
                "duplicate",
                "total",
                "sum",
            )
        ):
            agents.append("data")
        if any(
            word in lower
            for word in (
                "calculate",
                "weather",
                "temperature",
                "task",
                "create task",
                "complete task",
                "delete task",
                "list task",
            )
        ):
            agents.append("action")
        if not agents:
            agents.append("general")
        return agents

    def execute(self, request: str, dataframe=None) -> dict:
        selected = self.route(request)
        operations = []
        results = []
        started = time.time()
        for agent_name in selected:
            agent_start = time.time()
            if agent_name == "research":
                result = self.research.run(request)
                agent = self.research.name
                tool = "Web Search"
            elif agent_name == "knowledge":
                result = self.knowledge.answer(request)
                agent = self.knowledge.name
                tool = "Gemini Embeddings + Vector Retrieval"
            elif agent_name == "data":
                if dataframe is None:
                    result = {
                        "success": False,
                        "message": "A CSV or Excel dataset must be uploaded first.",
                        "duration_ms": 0,
                    }
                else:
                    result = self.data.answer(dataframe, request)
                agent = self.data.name
                tool = "Validated Pandas Analysis"
            elif agent_name == "action":
                result = self.action.run(request)
                agent = self.action.name
                tool = result.get("tool") or "Gemini Function Calling"
            else:
                result = self._general(request)
                agent = "General Intelligence"
                tool = "Gemini Generation"
            duration_ms = int((time.time() - agent_start) * 1000)
            operations.append(
                {
                    "agent": agent,
                    "tool": tool,
                    "status": "succeeded" if result.get("success") else "failed",
                    "duration_ms": duration_ms,
                }
            )
            results.append({"agent": agent, "result": result})
            self.db.execute(
                """
                INSERT INTO agent_execution_logs
                (agent_name, request, selected_tool, status, duration_ms, result_summary)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (
                    agent,
                    request,
                    tool,
                    "succeeded" if result.get("success") else "failed",
                    duration_ms,
                    str(result.get("message", ""))[:500],
                ),
            )

        if len(results) == 1:
            combined = results[0]["result"].get("message", "")
        else:
            sections = [
                f"## {item['agent']}\n{item['result'].get('message', '')}" for item in results
            ]
            combined = "\n\n".join(sections)
        return {
            "agents": selected,
            "operations": operations,
            "results": results,
            "combined": combined,
            "duration_ms": int((time.time() - started) * 1000),
        }

    def _general(self, request: str) -> dict:
        if not self.client:
            return {
                "success": False,
                "message": "Gemini is not configured. Set GEMINI_API_KEY in the environment.",
                "duration_ms": 0,
            }
        try:
            response = self.client.models.generate_content(
                model=settings.gemini_model,
                contents=request,
            )
            return {
                "success": True,
                "message": response.text or "No response was generated.",
                "duration_ms": 0,
            }
        except Exception as exc:
            return {"success": False, "message": f"Gemini request failed: {exc}", "duration_ms": 0}
