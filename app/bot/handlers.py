import logging

from telegram import InlineKeyboardButton, InlineKeyboardMarkup, ReplyKeyboardMarkup, ReplyKeyboardRemove, Update
from telegram.ext import ContextTypes

logger = logging.getLogger(__name__)

MENU_KEYBOARD = InlineKeyboardMarkup([
    [InlineKeyboardButton("➕ Agregar", callback_data="menu_add")],
    [InlineKeyboardButton("📋 Listar", callback_data="menu_list")],
    [InlineKeyboardButton("✅ Actualizar", callback_data="menu_toggle")],
    [InlineKeyboardButton("❌ Eliminar", callback_data="menu_delete")],
    [InlineKeyboardButton("🗑️ Eliminar todo",
                          callback_data="menu_delete_all")],
    [InlineKeyboardButton("🔍 Cambiar nombre de tarea",
                          callback_data="menu_rename")],
])

CANCEL_KEYBOARD = ReplyKeyboardMarkup(
    [["Cancelar"]], resize_keyboard=True, one_time_keyboard=True)


async def send_menu(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    text = "🏠 *Menú principal*\n\nElige una opción:"
    if update.callback_query:
        await update.callback_query.edit_message_text(text, reply_markup=MENU_KEYBOARD, parse_mode="Markdown")
    elif update.message:
        await update.message.reply_text(text, reply_markup=MENU_KEYBOARD, parse_mode="Markdown")


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    user = update.effective_user
    logger.info("User started bot: user_id=%d, username=%s",
                user.id, user.username)
    await update.message.reply_text(
        f"¡Hola, {user.first_name}! 👋\n\n"
        "Usa el menú de abajo para gestionar tus tareas:"
    )
    await send_menu(update, context)


async def echo(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.message.reply_text(update.message.text)


async def search(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not context.args:
        await update.message.reply_text("❌ Uso: /search <término>")
        return
    await update.message.reply_text(f"Buscaste: {' '.join(context.args)}")
