import logging

from telegram import InlineKeyboardButton, InlineKeyboardMarkup, ReplyKeyboardRemove, Update
from telegram.ext import ContextTypes, ConversationHandler

from app.bot.handlers import CANCEL_KEYBOARD, MENU_KEYBOARD, send_menu
from app.todo.service import TodoService

logger = logging.getLogger(__name__)

MENU, ADDING, RENAMING = range(3)


class TodoController:
    def __init__(self, service: TodoService):
        self.service = service

    async def add(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        if not context.args:
            await update.message.reply_text("❌ Uso: /add <título de la tarea>")
            return
        title = " ".join(context.args)
        try:
            todo = await self.service.add_todo(update.effective_chat.id, title)
            await update.message.reply_text(f"✅ Tarea agregada: '{todo.title}'")
        except ValueError as e:
            await update.message.reply_text(f"❌ {e}")

    async def list(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        text = await self.service.format_todo_list(update.effective_chat.id)
        await update.message.reply_text(text, parse_mode="Markdown")

    async def toggle(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        if not context.args:
            await update.message.reply_text("❌ Uso: /toggle <número de tarea>")
            return
        try:
            index = int(context.args[0])
        except ValueError:
            await update.message.reply_text("❌ El número debe ser un valor válido.")
            return
        _, msg = await self.service.toggle_todo(update.effective_chat.id, index)
        await update.message.reply_text(msg)

    async def delete(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        if not context.args:
            await update.message.reply_text("❌ Uso: /delete <número de tarea>")
            return
        try:
            index = int(context.args[0])
        except ValueError:
            await update.message.reply_text("❌ El número debe ser un valor válido.")
            return
        msg = await self.service.delete_todo(update.effective_chat.id, index)
        await update.message.reply_text(msg)

    async def delete_all(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        msg = await self.service.delete_all_todos(update.effective_chat.id)
        await update.message.reply_text(msg)

    async def menu_callback(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        query = update.callback_query
        await query.answer()
        data = query.data

        if data == "menu_list":
            text = await self.service.format_todo_list(update.effective_chat.id)
            await query.edit_message_text(text, parse_mode="Markdown", reply_markup=MENU_KEYBOARD)

        elif data == "menu_toggle":
            await self._send_list_with_buttons(update, "toggle")

        elif data == "menu_delete":
            await self._send_list_with_buttons(update, "delete")

        elif data == "menu_delete_all":
            msg = await self.service.delete_all_todos(update.effective_chat.id)
            await query.edit_message_text(msg, reply_markup=MENU_KEYBOARD)

        elif data == "menu_rename":
            await self._send_list_with_buttons(update, "rename")

    async def _send_list_with_buttons(self, update: Update, action: str) -> None:
        chat_id = update.effective_chat.id
        todos = await self.service.list_todos(chat_id)
        if not todos:
            await update.callback_query.edit_message_text(
                "📋 No hay tareas en tu lista.", reply_markup=MENU_KEYBOARD
            )
            return
        lines = ["📋 *Tu lista de tareas:*"]
        keyboard = []
        for todo in todos:
            icon = "✅" if todo.is_completed else "⬜"
            lines.append(f"{todo.id}. {icon} {todo.title}")
            if action == "toggle":
                btn_label = "⬜ Deshacer" if todo.is_completed else "✅ Completar"
                keyboard.append([InlineKeyboardButton(f"{btn_label} #{todo.id}", callback_data=f"toggle_{todo.id}")])
            elif action == "delete":
                keyboard.append([InlineKeyboardButton(f"❌ Eliminar #{todo.id}", callback_data=f"delete_{todo.id}")])
            elif action == "rename":
                keyboard.append([InlineKeyboardButton(f"✏️ Renombrar #{todo.id}", callback_data=f"rename_{todo.id}")])
        keyboard.append([InlineKeyboardButton("🔙 Menú", callback_data="back_to_menu")])
        reply_markup = InlineKeyboardMarkup(keyboard)
        text = "\n".join(lines)
        await update.callback_query.edit_message_text(text, parse_mode="Markdown", reply_markup=reply_markup)

    async def toggle_callback(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        query = update.callback_query
        await query.answer()
        todo_id = int(query.data.split("_")[1])
        updated = await self.service.toggle_by_id(update.effective_chat.id, todo_id)
        if updated:
            status = "✅ Completada" if updated.is_completed else "⬜ Pendiente"
            await query.edit_message_text(
                f"Tarea '{updated.title}' marcada como {status}.",
                reply_markup=MENU_KEYBOARD,
            )
        else:
            await query.edit_message_text("❌ Error al actualizar la tarea.", reply_markup=MENU_KEYBOARD)

    async def delete_callback(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        query = update.callback_query
        await query.answer()
        todo_id = int(query.data.split("_")[1])
        todos = await self.service.list_todos(update.effective_chat.id)
        todo = next((t for t in todos if t.id == todo_id), None)
        title = todo.title if todo else "desconocida"
        deleted = await self.service.delete_by_id(update.effective_chat.id, todo_id)
        if deleted:
            await query.edit_message_text(f"❌ Tarea '{title}' eliminada.", reply_markup=MENU_KEYBOARD)
        else:
            await query.edit_message_text("❌ Error al eliminar la tarea.", reply_markup=MENU_KEYBOARD)

    async def rename_callback(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
        query = update.callback_query
        await query.answer()
        todo_id = int(query.data.split("_")[1])
        context.user_data["rename_todo_id"] = todo_id
        await query.edit_message_text("✏️ *Escribe el nuevo nombre para la tarea:*", parse_mode="Markdown")
        await query.message.reply_text(
            "Presiona *Cancelar* para volver al menú.", reply_markup=CANCEL_KEYBOARD, parse_mode="Markdown"
        )
        return RENAMING

    async def rename_title_received(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
        new_title = update.message.text.strip()
        if new_title.lower() == "cancelar":
            await update.message.reply_text("❌ Cancelado.", reply_markup=ReplyKeyboardRemove())
            await send_menu(update, context)
            return ConversationHandler.END
        todo_id = context.user_data.get("rename_todo_id")
        if not todo_id:
            await update.message.reply_text("❌ Error: no se encontró la tarea.", reply_markup=ReplyKeyboardRemove())
            await send_menu(update, context)
            return ConversationHandler.END
        try:
            updated = await self.service.update_todo(update.effective_chat.id, todo_id, new_title)
            if updated:
                await update.message.reply_text(
                    f"✏️ Nombre cambiado a: '{updated.title}'", reply_markup=ReplyKeyboardRemove()
                )
            else:
                await update.message.reply_text("❌ Error al cambiar el nombre.", reply_markup=ReplyKeyboardRemove())
        except ValueError as e:
            await update.message.reply_text(f"❌ {e}", reply_markup=ReplyKeyboardRemove())
        await send_menu(update, context)
        return ConversationHandler.END

    async def back_to_menu(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        query = update.callback_query
        await query.answer()
        await send_menu(update, context)

    async def add_start(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
        query = update.callback_query
        await query.answer()
        await query.edit_message_text("✏️ *Escribe el título de la tarea:*", parse_mode="Markdown")
        await query.message.reply_text(
            "Presiona *Cancelar* para volver al menú.", reply_markup=CANCEL_KEYBOARD, parse_mode="Markdown"
        )
        return ADDING

    async def add_title_received(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
        title = update.message.text.strip()
        if title.lower() == "cancelar":
            await update.message.reply_text("❌ Cancelado.", reply_markup=ReplyKeyboardRemove())
            await send_menu(update, context)
            return ConversationHandler.END
        try:
            todo = await self.service.add_todo(update.effective_chat.id, title)
            await update.message.reply_text(
                f"✅ Tarea agregada: '{todo.title}'", reply_markup=ReplyKeyboardRemove()
            )
        except ValueError as e:
            await update.message.reply_text(f"❌ {e}", reply_markup=ReplyKeyboardRemove())
        await send_menu(update, context)
        return ConversationHandler.END

    async def cancel(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
        await update.message.reply_text("❌ Cancelado.", reply_markup=ReplyKeyboardRemove())
        await send_menu(update, context)
        return ConversationHandler.END