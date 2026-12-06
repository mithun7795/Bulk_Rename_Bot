
import os
import re
import telebot
from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton

BOT_TOKEN = os.getenv("BOT_TOKEN")
OLD_USERNAME = "@DVITTALKANNADAMOVIE"

if not BOT_TOKEN:
    raise ValueError("BOT_TOKEN is missing")

bot = telebot.TeleBot(BOT_TOKEN)

user_files = {}

@bot.message_handler(commands=["start"])
def start(message):
    bot.reply_to(
        message,
        "Send multiple files together.\n"
        "I will remove the old username from filenames.\n"
        "Then send /done."
    )

@bot.message_handler(content_types=["document"])
def receive_file(message):
    uid = message.from_user.id
    user_files.setdefault(uid, [])

    user_files[uid].append(message.document)

    bot.reply_to(
        message,
        f"File added: {len(user_files[uid])}\n"
        "Send more files or type /done."
    )

@bot.message_handler(commands=["done"])
def process_files(message):
    uid = message.from_user.id
    files = user_files.get(uid, [])

    if not files:
        bot.reply_to(message, "No files received.")
        return

    bot.reply_to(
        message,
        f"{len(files)} files received.\n"
        "Telegram file renaming needs re-upload. "
        "This bot template does not yet process files."
    )

    user_files[uid] = []

@bot.message_handler(commands=["cancel"])
def cancel(message):
    user_files.pop(message.from_user.id, None)
    bot.reply_to(message, "Cancelled.")

bot.infinity_polling(skip_pending=True)

