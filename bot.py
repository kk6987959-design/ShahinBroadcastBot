
import os
import json
import logging

from telegram import Update
from telegram.ext import (
    Application,
    CommandHandler,
    ContextTypes
)

TOKEN = os.getenv("BOT_TOKEN")
ADMIN_ID = int(os.getenv("ADMIN_ID", "0"))

DATA_FILE = "subscribers.json"

logging.basicConfig(level=logging.INFO)


def load_users():
    try:
        with open(DATA_FILE, "r") as file:
            return set(json.load(file))
    except (FileNotFoundError, json.JSONDecodeError):
        return set()


def save_users(users):
    with open(DATA_FILE, "w") as file:
        json.dump(list(users), file)


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    users = load_users()
    users.add(update.effective_user.id)
    save_users(users)

    await update.message.reply_text(
        "স্বাগতম! Shahin Broadcast Bot চালু হয়েছে।"
    )


async def stop(update: Update, context: ContextTypes.DEFAULT_TYPE):
    users = load_users()
    users.discard(update.effective_user.id)
    save_users(users)

    await update.message.reply_text(
        "আপনাকে ব্রডকাস্ট তালিকা থেকে সরানো হয়েছে।"
    )


async def stats(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != ADMIN_ID:
        return

    users = load_users()
    await update.message.reply_text(
        f"মোট সদস্য: {len(users)} জন"
    )


async def broadcast(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != ADMIN_ID:
        return

    message = update.message.text.partition(" ")[2].strip()

    if not message:
        await update.message.reply_text(
            "ব্যবহার করুন: /broadcast আপনার বার্তা"
        )
        return

    users = load_users()
    sent = 0
    failed = 0

    for user_id in users.copy():
        try:
            await context.bot.send_message(
                chat_id=user_id,
                text=message
            )
            sent += 1

        except Exception:
            failed += 1
            users.discard(user_id)

    save_users(users)

    await update.message.reply_text(
        f"ব্রডকাস্ট সম্পন্ন!\n"
        f"পাঠানো হয়েছে: {sent}\n"
        f"ব্যর্থ: {failed}"
    )


def main():
    if not TOKEN or not ADMIN_ID:
        raise ValueError("BOT_TOKEN এবং ADMIN_ID সেট করুন।")

    app = Application.builder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("stop", stop))
    app.add_handler(CommandHandler("stats", stats))
    app.add_handler(CommandHandler("broadcast", broadcast))

    print("ShahinBroadcastBot is running...")
    app.run_polling()


if __name__ == "__main__":
    main()
  
