import logging
import time
from telegram import Update
from telegram.constants import ChatAction
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters, ContextTypes
from telegram.error import BadRequest

import config
import agent

logging.basicConfig(format="%(asctime)s - %(name)s - %(levelname)s - %(message)s", level=logging.INFO)
logger = logging.getLogger(__name__)


def is_user_allowed(user_id: int) -> bool:
    """Check if the user is in the whitelist."""
    return user_id in config.ALLOWED_USERS


def escape_markdown_v2(text: str) -> str:
    """
    Escape special characters for Telegram MarkdownV2.
    We escape characters that often cause BadRequest if unescaped.
    """
    # A pragmatic approach: just escape the most problematic ones that aren't usually meant for formatting
    for char in ["-", ".", "!", "=", "+", "{", "}", "(", ")"]:
        text = text.replace(char, f"\\{char}")
    return text


async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not update.effective_user or not update.message or not is_user_allowed(update.effective_user.id):
        return
    await update.message.reply_text(
        "Hello! I am your personal AI assistant. Send me a message to start chatting.\nUse /help to see available commands."
    )


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not update.effective_user or not update.message or not is_user_allowed(update.effective_user.id):
        return
    help_text = "/start - Welcome message\n/clear - Wipe conversation history\n/model - Show current model name\n/help - List available commands"
    await update.message.reply_text(help_text)


async def clear_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not update.effective_user or not update.message or not update.effective_chat or not is_user_allowed(update.effective_user.id):
        return
    agent.clear_chat_history(update.effective_chat.id)
    await update.message.reply_text("Conversation history cleared.")


async def model_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not update.effective_user or not update.message or not is_user_allowed(update.effective_user.id):
        return
    await update.message.reply_text(f"Current model: {config.OPENAI_MODEL}")


async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not update.effective_user or not update.message or not update.message.text or not update.effective_chat:
        return

    user_id = update.effective_user.id
    chat_id = update.effective_chat.id

    if not is_user_allowed(user_id):
        logger.warning(f"Unauthorized access attempt from user_id: {user_id}")
        return

    user_text = update.message.text

    try:
        await context.bot.send_chat_action(chat_id=chat_id, action=ChatAction.TYPING)
        placeholder_msg = await update.message.reply_text("⏳")

        full_response = ""
        chunk_counter = 0
        last_edit_time = time.time()

        async for chunk in agent.stream_agent_response(chat_id, user_text):
            full_response += chunk
            chunk_counter += 1

            current_time = time.time()
            if chunk_counter >= 15 or (current_time - last_edit_time) > 0.5:
                try:
                    await context.bot.edit_message_text(chat_id=chat_id, message_id=placeholder_msg.message_id, text=full_response + " ⏳")
                    chunk_counter = 0
                    last_edit_time = current_time
                except BadRequest as e:
                    if "Message is not modified" not in str(e):
                        logger.debug(f"Stream edit warning: {e}")

        # Final edit
        try:
            escaped_text = escape_markdown_v2(full_response)
            await context.bot.edit_message_text(chat_id=chat_id, message_id=placeholder_msg.message_id, text=escaped_text, parse_mode="MarkdownV2")
        except BadRequest as e:
            logger.warning(f"MarkdownV2 parsing failed, falling back to plain text: {e}")
            await context.bot.edit_message_text(chat_id=chat_id, message_id=placeholder_msg.message_id, text=full_response)

        agent.add_messages_to_history(chat_id, user_text, full_response)

    except Exception as e:
        logger.error(f"Error handling message: {e}", exc_info=True)
        await update.message.reply_text("❌ An error occurred while processing your request.")


def main() -> None:
    application = ApplicationBuilder().token(config.TELEGRAM_BOT_TOKEN).build()

    application.add_handler(CommandHandler("start", start_command))
    application.add_handler(CommandHandler("help", help_command))
    application.add_handler(CommandHandler("clear", clear_command))
    application.add_handler(CommandHandler("model", model_command))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

    logger.info("Starting bot...")
    # run_polling handles SIGINT and SIGTERM gracefully by default
    application.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == "__main__":
    main()
