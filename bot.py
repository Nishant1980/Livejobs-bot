# --- Standard library imports ---
import logging
from datetime import time

# --- Third-party imports ---
from telegram import Update
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    ContextTypes,
    ChatMemberHandler,
)

# --- Project-specific imports ---
from config import BOT_TOKEN, LIVE_JOBS_CHAT_ID
from db_utils import Database  # ✅ Database utility

# --- Initialize logging ---
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# --- Initialize database (singleton) ---
db = Database()

# --- Constants ---
WELCOME_TEXT_TEMPLATE = """Hi I am Jessica and Hello {name}! 👋 Welcome to LiveJobsBot.

To proceed, kindly fill this mandatory form: https://forms.gle/HdB3h323zioZRXXNA

Also, invite at least 3 job-seeking friends to the group to stay eligible.

For queries, email: livejobstechnologies@gmail.com
"""

# --- Handlers ---
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    db.add_user(user.id, user.first_name)
    await update.message.reply_text(WELCOME_TEXT_TEMPLATE.format(name=user.first_name))

async def welcome_new_member(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.chat_member.chat.id
    if chat_id != LIVE_JOBS_CHAT_ID:
        return

    old_status = update.chat_member.old_chat_member.status
    new_status = update.chat_member.new_chat_member.status

    if old_status in ("left", "kicked") and new_status == "member":
        user = update.chat_member.from_user
        db.add_user(user.id, user.first_name)
        await context.bot.send_message(
            chat_id=chat_id,
            text=WELCOME_TEXT_TEMPLATE.format(name=user.first_name),
        )

async def send_report(context: ContextTypes.DEFAULT_TYPE):
    report_text = "📊 Here is your daily report:\n\n[Add your report content here]"
    await context.bot.send_message(chat_id=LIVE_JOBS_CHAT_ID, text=report_text)

# --- Main function ---
def main():
    app = ApplicationBuilder().token(BOT_TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(ChatMemberHandler(welcome_new_member, ChatMemberHandler.CHAT_MEMBER))

    app.job_queue.run_daily(send_report, time(hour=9, minute=0))

    logger.info("Bot started and polling for updates.")
    app.run_polling()

if __name__ == "__main__":
    main()
