import time

from google import genai
from google.genai import types

from config import settings
from database.db_manager import DatabaseManager
from tools.calculator import Calculator
from tools.task_manager import TaskManager
from tools.weather import WeatherTool


class ActionAgent:
    name = "Action Agent"

    def __init__(self, db: DatabaseManager):
        self.db = db
        self.calculator = Calculator()
        self.weather = WeatherTool()
        self.tasks = TaskManager(db)
        self.client = (
            genai.Client(api_key=settings.gemini_api_key) if settings.gemini_api_key else None
        )

    def run(self, request: str) -> dict:
        start = time.time()
        if not self.client:
            return {
                "success": False,
                "message": "Action tools require GEMINI_API_KEY for function calling.",
                "tool": None,
                "duration_ms": int((time.time() - start) * 1000),
            }

        declarations = [
            types.FunctionDeclaration(
                name="calculator",
                description="Perform a validated arithmetic operation.",
                parameters={
                    "type": "object",
                    "properties": {
                        "operation": {
                            "type": "string",
                            "enum": ["add", "subtract", "multiply", "divide", "percentage"],
                        },
                        "a": {"type": "number"},
                        "b": {"type": "number"},
                    },
                    "required": ["operation", "a"],
                },
            ),
            types.FunctionDeclaration(
                name="get_weather",
                description="Get current weather for a city using Open-Meteo.",
                parameters={
                    "type": "object",
                    "properties": {"city": {"type": "string"}},
                    "required": ["city"],
                },
            ),
            types.FunctionDeclaration(
                name="create_task",
                description="Create a task in the SQLite task manager.",
                parameters={
                    "type": "object",
                    "properties": {
                        "title": {"type": "string"},
                        "description": {"type": "string"},
                        "priority": {"type": "string", "enum": ["low", "medium", "high"]},
                    },
                    "required": ["title"],
                },
            ),
            types.FunctionDeclaration(
                name="list_tasks",
                description="List tasks, optionally filtered by status.",
                parameters={
                    "type": "object",
                    "properties": {
                        "status": {
                            "type": "string",
                            "enum": ["pending", "in_progress", "completed"],
                        }
                    },
                },
            ),
            types.FunctionDeclaration(
                name="complete_task",
                description="Mark a task completed.",
                parameters={
                    "type": "object",
                    "properties": {"task_id": {"type": "integer"}},
                    "required": ["task_id"],
                },
            ),
            types.FunctionDeclaration(
                name="delete_task",
                description="Delete a task. Destructive operations require confirmation.",
                parameters={
                    "type": "object",
                    "properties": {"task_id": {"type": "integer"}},
                    "required": ["task_id"],
                },
            ),
        ]
        tool = types.Tool(function_declarations=declarations)
        try:
            response = self.client.models.generate_content(
                model=settings.gemini_model,
                contents=request,
                config=types.GenerateContentConfig(tools=[tool]),
            )
            calls = response.function_calls if hasattr(response, "function_calls") else None
            if not calls:
                return {
                    "success": True,
                    "message": response.text or "No action was requested.",
                    "tool": None,
                    "duration_ms": int((time.time() - start) * 1000),
                }

            outputs = []
            selected = []
            for call in calls:
                name = call.name
                args = dict(call.args)
                selected.append(name)
                try:
                    if name == "calculator":
                        output = self.calculator.calculate(
                            args["operation"], args["a"], args.get("b", 0)
                        )
                    elif name == "get_weather":
                        output = self.weather.get_current(args["city"])
                    elif name == "create_task":
                        output = self.tasks.create(
                            args["title"],
                            args.get("description", ""),
                            args.get("priority", "medium"),
                        )
                    elif name == "list_tasks":
                        output = [dict(row) for row in self.tasks.list(args.get("status"))]
                    elif name == "complete_task":
                        output = self.tasks.complete(args["task_id"])
                    elif name == "delete_task":
                        output = {"confirmation_required": True, "task_id": args["task_id"]}
                    else:
                        output = {"error": f"Unknown tool: {name}"}
                    outputs.append({"tool": name, "output": output})
                except Exception as exc:
                    outputs.append({"tool": name, "error": str(exc)})
            return {
                "success": True,
                "message": "Gemini selected and executed validated function calls.",
                "tool": ", ".join(selected),
                "outputs": outputs,
                "duration_ms": int((time.time() - start) * 1000),
            }
        except Exception as exc:
            return {
                "success": False,
                "message": f"Function calling failed: {exc}",
                "tool": None,
                "duration_ms": int((time.time() - start) * 1000),
            }
