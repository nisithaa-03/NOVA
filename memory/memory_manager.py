from database.db_manager import DatabaseManager


class MemoryManager:
    def __init__(self, db: DatabaseManager):
        self.db = db

    def save(self, key: str, value: str) -> int:
        if not key.strip() or not value.strip():
            raise ValueError("Memory key and value are required.")
        return self.db.execute(
            "INSERT INTO memories (key, value) VALUES (?, ?)",
            (key.strip(), value.strip()),
        )

    def list(self) -> list:
        return self.db.query("SELECT * FROM memories ORDER BY created_at DESC")

    def delete(self, memory_id: int) -> None:
        self.db.execute("DELETE FROM memories WHERE id = ?", (memory_id,))
