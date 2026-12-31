from database.db_manager import DatabaseManager
from orchestrator import Orchestrator


def test_orchestrator_heuristic_routes():
    orchestrator = Orchestrator(DatabaseManager(":memory:"))
    assert "action" in orchestrator.route("Calculate 15 plus 25")
    assert "research" in orchestrator.route("Research renewable energy trends")
    assert "general" in orchestrator.route("Explain photosynthesis")
