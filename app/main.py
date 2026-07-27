import logging

from telegram import Update
from telegram.ext import (
    Application,
    CallbackQueryHandler,
    CommandHandler,
    ContextTypes,
    ConversationHandler,
    MessageHandler,
    filters,
)

from app.bot.handlers import echo, search, start
from app.todo.controller import ADDING, RENAMING, TodoController
from app.todo.repository import TodoRepository
from app.todo.service import TodoService
from app.utils.logger import setup_logging
from config import settings

logger = logging.getLogger(__name__)


async def error_handler(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    logger.error("Exception while handling update: %s", context.error, exc_info=context.error)


async def post_init(application: Application) -> None:
    repo = application.bot_data["todo_repository"]
    await repo.create_table()
    logger.info("Database tables created successfully")


def build_application() -> Application:
    setup_logging()

    repository = TodoRepository(settings.DATABASE_PATH)
    service = TodoService(repository)
    controller = TodoController(service)

    application = Application.builder().token(settings.TOKEN_BOT).post_init(post_init).build()

    application.bot_data["todo_repository"] = repository

    conv_handler = ConversationHandler(
        entry_points=[
            CallbackQueryHandler(controller.add_start, pattern="^menu_add$"),
            CallbackQueryHandler(controller.rename_callback, pattern="^rename_"),
        ],
        states={
            ADDING: [MessageHandler(filters.TEXT & ~filters.COMMAND, controller.add_title_received)],
            RENAMING: [MessageHandler(filters.TEXT & ~filters.COMMAND, controller.rename_title_received)],
        },
        fallbacks=[CommandHandler("cancel", controller.cancel)],
    )

    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("echo", echo))
    application.add_handler(CommandHandler("search", search))
    application.add_handler(CommandHandler("add", controller.add))
    application.add_handler(CommandHandler("list", controller.list))
    application.add_handler(CommandHandler("toggle", controller.toggle))
    application.add_handler(CommandHandler("delete", controller.delete))
    application.add_handler(CommandHandler("delete_all", controller.delete_all))

    application.add_handler(CallbackQueryHandler(controller.menu_callback, pattern="^menu_(list|toggle|delete|delete_all|rename)$"))
    application.add_handler(CallbackQueryHandler(controller.toggle_callback, pattern="^toggle_"))
    application.add_handler(CallbackQueryHandler(controller.delete_callback, pattern="^delete_"))
    application.add_handler(CallbackQueryHandler(controller.back_to_menu, pattern="^back_to_menu$"))
    application.add_handler(conv_handler)

    application.add_error_handler(error_handler)

    return application