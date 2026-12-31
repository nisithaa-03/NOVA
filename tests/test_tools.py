import pytest

from database.db_manager import DatabaseManager
from tools.calculator import Calculator
from tools.task_manager import TaskManager


def test_calculator_operations():
    calculator = Calculator()
    assert calculator.calculate("add", 4, 6)["result"] == 10
    assert calculator.calculate("percentage", 200, 18)["result"] == 36


def test_calculator_rejects_division_by_zero():
    with pytest.raises(ZeroDivisionError):
        Calculator().calculate("divide", 10, 0)


def test_task_manager_crud(tmp_path):
    db = DatabaseManager(str(tmp_path / "test.db"))
    manager = TaskManager(db)
    task = manager.create("Review report", "Check findings", "high")
    assert task["status"] == "pending"
    completed = manager.complete(task["id"])
    assert completed["status"] == "completed"
    manager.delete(task["id"])
    assert manager.get(task["id"]) == {}
