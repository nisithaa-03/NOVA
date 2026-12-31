from database.db_manager import DatabaseManager


class TaskManager:
    VALID_PRIORITIES = {"low", "medium", "high"}
    VALID_STATUSES = {"pending", "in_progress", "completed"}

    def __init__(self, db: DatabaseManager):
        self.db = db

    def create(self, title: str, description: str = "", priority: str = "medium") -> dict:
        title = title.strip()
        if not title:
            raise ValueError("Task title is required.")
        priority = priority.lower()
        if priority not in self.VALID_PRIORITIES:
            raise ValueError("Priority must be low, medium, or high.")
        task_id = self.db.execute(
            "INSERT INTO tasks (title, description, priority, status) VALUES (?, ?, ?, 'pending')",
            (title, description.strip(), priority),
        )
        return self.get(task_id)

    def list(self, status: str | None = None) -> list:
        if status:
            if status not in self.VALID_STATUSES:
                raise ValueError("Invalid task status.")
            return self.db.query(
                "SELECT * FROM tasks WHERE status = ? ORDER BY created_at DESC", (status,)
            )
        return self.db.query("SELECT * FROM tasks ORDER BY created_at DESC")

    def get(self, task_id: int) -> dict:
        rows = self.db.query("SELECT * FROM tasks WHERE id = ?", (task_id,))
        return dict(rows[0]) if rows else {}

    def update(
        self,
        task_id: int,
        title: str | None = None,
        description: str | None = None,
        priority: str | None = None,
        status: str | None = None,
    ) -> dict:
        existing = self.get(task_id)
        if not existing:
            raise LookupError("Task not found.")
        title = title if title is not None else existing["title"]
        description = description if description is not None else existing["description"]
        priority = priority if priority is not None else existing["priority"]
        status = status if status is not None else existing["status"]
        if priority not in self.VALID_PRIORITIES:
            raise ValueError("Priority must be low, medium, or high.")
        if status not in self.VALID_STATUSES:
            raise ValueError("Invalid task status.")
        self.db.execute(
            "UPDATE tasks SET title=?, description=?, priority=?, status=? WHERE id=?",
            (title, description, priority, status, task_id),
        )
        return self.get(task_id)

    def complete(self, task_id: int) -> dict:
        return self.update(task_id, status="completed")

    def delete(self, task_id: int) -> None:
        self.db.execute("DELETE FROM tasks WHERE id=?", (task_id,))
