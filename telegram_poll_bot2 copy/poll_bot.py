import os
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, ContextTypes

# ------------------- CONFIG -------------------
BOT_TOKEN = os.getenv("BOT_TOKEN")  # Set this in Railway environment variables
ADMIN_IDS = [123456789]  # Replace with YOUR Telegram user ID
# ---------------------------------------------

# ---------- Store per chat/topic ----------
group_other_options = {}
group_other_questions = {}

# Default poll options & question
DEFAULT_OTHER_OPTIONS = [
    "(descript1)",
    "(descript2)",
    "(descript3)"
]

DEFAULT_OTHER_QUESTION = "Other Events"

# ---------- Helpers ----------
def get_options(chat_id):
    return group_other_options.get(chat_id, DEFAULT_OTHER_OPTIONS)

def get_question(chat_id):
    return group_other_questions.get(chat_id, DEFAULT_OTHER_QUESTION)

def is_admin(user_id):
    return user_id in ADMIN_IDS

# ---------- Poll Command ----------
async def poll_other(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    thread_id = getattr(update.message, "message_thread_id", None)
    question = get_question(chat_id)
    options = get_options(chat_id)

    await context.bot.send_poll(
        chat_id=chat_id,
        message_thread_id=thread_id,
        question=question,
        options=options,
        is_anonymous=False,
        allows_multiple_answers=True
    )

# ---------- Set Poll Options (Admin Only) ----------
async def set_other(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_admin(update.effective_user.id):
        await update.message.reply_text("❌ You are not allowed to update poll options!")
        return
    chat_id = update.effective_chat.id
    text = " ".join(context.args)
    if not text:
        await update.message.reply_text("Usage: /set_other option1|option2|option3")
        return
    group_other_options[chat_id] = [opt.strip() for opt in text.split("|") if opt.strip()]
    await update.message.reply_text(f"✅ Other poll options updated for this chat/topic:\n{group_other_options[chat_id]}")

# ---------- Set Poll Question (Admin Only) ----------
async def set_question_other(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_admin(update.effective_user.id):
        await update.message.reply_text("❌ You are not allowed to update poll question!")
        return
    chat_id = update.effective_chat.id
    text = " ".join(context.args)
    if not text:
        await update.message.reply_text("Usage: /set_question_other Your new poll question")
        return
    group_other_questions[chat_id] = text
    await update.message.reply_text(f"✅ Other Events poll question updated for this chat/topic:\n{text}")

# ---------- Build Bot ----------
app = ApplicationBuilder().token(BOT_TOKEN).build()

# Handlers
app.add_handler(CommandHandler("poll_other", poll_other))
app.add_handler(CommandHandler("set_other", set_other))
app.add_handler(CommandHandler("set_question_other", set_question_other))

print("Bot is running...")
app.run_polling()
