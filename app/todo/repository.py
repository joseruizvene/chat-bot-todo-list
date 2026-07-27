import aiosqlite
import os
from datetime import datetime

from app.todo.models import Todo


class TodoRepository:
    def __init__(self, db_path: str):
        self.db_path = db_path
        os.makedirs(os.path.dirname(db_path), exist_ok=True)

    async def _get_connection(self) -> aiosqlite.Connection:
        conn = await aiosqlite.connect(self.db_path)
        conn.row_factory = aiosqlite.Row
        await conn.execute("PRAGMA journal_mode=WAL")
        await conn.execute("PRAGMA foreign_keys=ON")
        return conn

    async def create_table(self) -> None:
        conn = await self._get_connection()
        try:
            await conn.execute("""
                CREATE TABLE IF NOT EXISTS todos (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    chat_id INTEGER NOT NULL,
                    title TEXT NOT NULL,
                    is_completed INTEGER NOT NULL DEFAULT 0,
                    created_at TEXT NOT NULL
                )
            """)
            await conn.commit()
        finally:
            await conn.close()

    async def add(self, chat_id: int, title: str) -> Todo:
        conn = await self._get_connection()
        try:
            cursor = await conn.execute(
                "INSERT INTO todos (chat_id, title, is_completed, created_at) VALUES (?, ?, 0, datetime('now'))",
                (chat_id, title),
            )
            await conn.commit()
            todo_id = cursor.lastrowid
            return Todo(id=todo_id, chat_id=chat_id, title=title, is_completed=False)
        finally:
            await conn.close()

    async def list_by_chat(self, chat_id: int) -> list[Todo]:
        conn = await self._get_connection()
        try:
            cursor = await conn.execute(
                "SELECT id, chat_id, title, is_completed, created_at FROM todos WHERE chat_id = ? ORDER BY id",
                (chat_id,),
            )
            rows = await cursor.fetchall()
            return [
                Todo(
                    id=row["id"],
                    chat_id=row["chat_id"],
                    title=row["title"],
                    is_completed=bool(row["is_completed"]),
                    created_at=row["created_at"],
                )
                for row in rows
            ]
        finally:
            await conn.close()

    async def get_by_id(self, chat_id: int, todo_id: int) -> Todo | None:
        conn = await self._get_connection()
        try:
            cursor = await conn.execute(
                "SELECT id, chat_id, title, is_completed, created_at FROM todos WHERE id = ? AND chat_id = ?",
                (todo_id, chat_id),
            )
            row = await cursor.fetchone()
            if row is None:
                return None
            return Todo(
                id=row["id"],
                chat_id=row["chat_id"],
                title=row["title"],
                is_completed=bool(row["is_completed"]),
                created_at=row["created_at"],
            )
        finally:
            await conn.close()

    async def toggle_complete(self, chat_id: int, todo_id: int) -> Todo | None:
        conn = await self._get_connection()
        try:
            await conn.execute(
                "UPDATE todos SET is_completed = CASE WHEN is_completed = 0 THEN 1 ELSE 0 END WHERE id = ? AND chat_id = ?",
                (todo_id, chat_id),
            )
            await conn.commit()
            return await self.get_by_id(chat_id, todo_id)
        finally:
            await conn.close()

    async def delete(self, chat_id: int, todo_id: int) -> bool:
        conn = await self._get_connection()
        try:
            cursor = await conn.execute(
                "DELETE FROM todos WHERE id = ? AND chat_id = ?",
                (todo_id, chat_id),
            )
            await conn.commit()
            return cursor.rowcount > 0
        finally:
            await conn.close()

    async def delete_all_by_chat(self, chat_id: int) -> None:
        conn = await self._get_connection()
        try:
            await conn.execute(
                "DELETE FROM todos WHERE chat_id = ?",
                (chat_id,),
            )
            await conn.commit()
        finally:
            await conn.close()

    async def count_by_chat(self, chat_id: int) -> int:
        conn = await self._get_connection()
        try:
            cursor = await conn.execute(
                "SELECT COUNT(*) AS count FROM todos WHERE chat_id = ?",
                (chat_id,),
            )
            row = await cursor.fetchone()
            return row["count"]
        finally:
            await conn.close()

    async def update_title(self, chat_id: int, todo_id: int, new_title: str) -> Todo | None:
        conn = await self._get_connection()
        try:
            await conn.execute(
                "UPDATE todos SET title = ? WHERE id = ? AND chat_id = ?",
                (new_title, todo_id, chat_id),
            )
            await conn.commit()
            return await self.get_by_id(chat_id, todo_id)
        finally:
            await conn.close()
