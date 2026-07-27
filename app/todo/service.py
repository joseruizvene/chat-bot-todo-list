import logging

from app.todo.models import Todo
from app.todo.repository import TodoRepository

logger = logging.getLogger(__name__)


class TodoService:
    def __init__(self, repository: TodoRepository):
        self.repository = repository

    async def add_todo(self, chat_id: int, title: str) -> Todo:
        title = title.strip()
        if not title:
            raise ValueError("El título no puede estar vacío")
        if len(title) > 200:
            raise ValueError(
                "El título es demasiado largo (máx. 200 caracteres)")
        todo = await self.repository.add(chat_id, title)
        logger.info("Todo added: chat_id=%d, todo_id=%d, title=%s",
                    chat_id, todo.id, title)
        return todo

    async def list_todos(self, chat_id: int) -> list[Todo]:
        return await self.repository.list_by_chat(chat_id)

    async def toggle_todo(self, chat_id: int, index: int) -> tuple[Todo | None, str]:
        todos = await self.repository.list_by_chat(chat_id)
        if not todos:
            return None, "No hay tareas en tu lista."
        if index < 1 or index > len(todos):
            return None, f"La tarea número {index} no existe. Tienes {len(todos)} tareas."
        todo = todos[index - 1]
        updated = await self.repository.toggle_complete(chat_id, todo.id)
        if updated is None:
            return None, "Error al actualizar la tarea."
        status = "completada" if updated.is_completed else "pendiente"
        logger.info("Todo toggled: chat_id=%d, todo_id=%d, status=%s",
                    chat_id, todo.id, status)
        return updated, f"Tarea '{updated.title}' marcada como {status}."

    async def delete_todo(self, chat_id: int, index: int) -> str:
        todos = await self.repository.list_by_chat(chat_id)
        if not todos:
            return "No hay tareas en tu lista."
        if index < 1 or index > len(todos):
            return f"La tarea número {index} no existe. Tienes {len(todos)} tareas."
        todo = todos[index - 1]
        deleted = await self.repository.delete(chat_id, todo.id)
        if not deleted:
            return "Error al eliminar la tarea."
        logger.info("Todo deleted: chat_id=%d, todo_id=%d, title=%s",
                    chat_id, todo.id, todo.title)
        return f"Tarea '{todo.title}' eliminada."

    async def delete_all_todos(self, chat_id: int) -> str:
        count = await self.repository.count_by_chat(chat_id)
        await self.repository.delete_all_by_chat(chat_id)
        logger.info("All todos deleted: chat_id=%d, count=%d", chat_id, count)
        return f"Todas las tareas ({count}) han sido eliminadas."

    async def toggle_by_id(self, chat_id: int, todo_id: int) -> Todo | None:
        return await self.repository.toggle_complete(chat_id, todo_id)

    async def delete_by_id(self, chat_id: int, todo_id: int) -> bool:
        return await self.repository.delete(chat_id, todo_id)

    async def format_todo_list(self, chat_id: int) -> str:
        todos = await self.repository.list_by_chat(chat_id)
        if not todos:
            return "📋 No hay tareas en tu lista."
        lines = ["📋 *Tu lista de tareas:*"]
        for i, todo in enumerate(todos, start=1):
            icon = "✅" if todo.is_completed else "⬜"
            lines.append(f"{i}. {icon} {todo.title}")
        return "\n".join(lines)

    async def update_todo(self, chat_id: int, todo_id: int, new_title: str) -> Todo | None:
        title = new_title.strip()
        if not title:
            raise ValueError("El título no puede estar vacío")
        if len(title) > 200:
            raise ValueError(
                "El título es demasiado largo (máx. 200 caracteres)")
        updated = await self.repository.update_title(chat_id, todo_id, title)
        if updated:
            logger.info(
                "Todo updated: chat_id=%d, todo_id=%d, new_title=%s", chat_id, todo_id, title)
        return updated
