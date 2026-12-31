from database.db_manager import DatabaseManager
from memory.memory_manager import MemoryManager


def test_save_list_and_delete_memory(tmp_path):
    db = DatabaseManager(str(tmp_path / "test.db"))
    memory = MemoryManager(db)
    memory_id = memory.save("timezone", "Asia/Kolkata")
    assert len(memory.list()) == 1
    memory.delete(memory_id)
    assert memory.list() == []
