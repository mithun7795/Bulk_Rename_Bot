
import os
import re
import telebot
import threading

BOT_TOKEN = os.getenv("BOT_TOKEN")
OLD_USERNAME = "@DVITTALKANNADAMOVIE"

if not BOT_TOKEN:
    raise RuntimeError("BOT_TOKEN missing")

bot = telebot.TeleBot(BOT_TOKEN)
user_files = {}

@bot.message_handler(commands=["start"])
def start(message):
    user_files[message.from_user.id] = []
    bot.reply_to(message, "ಒಂದೇ ಬಾರಿ ಹಲವು ಫೈಲ್ ಕಳುಹಿಸಿ. ಮುಗಿದ ಮೇಲೆ /done ಕಳುಹಿಸಿ.")

@bot.message_handler(content_types=["document"])
def receive(message):
    uid = message.from_user.id
    user_files.setdefault(uid, []).append(message.document)
    bot.reply_to(message, f"ಫೈಲ್ ಸೇರಿಸಲಾಗಿದೆ: {len(user_files[uid])}. ಇನ್ನಷ್ಟು ಕಳುಹಿಸಿ ಅಥವಾ /done.")

@bot.message_handler(commands=["done"])
def done(message):
    uid = message.from_user.id
    files = user_files.get(uid, [])
    if not files:
        bot.reply_to(message, "ಫೈಲ್‌ಗಳು ಬಂದಿಲ್ಲ.")
        return

    bot.reply_to(message, f"{len(files)} ಫೈಲ್‌ಗಳು ಸ್ವೀಕರಿಸಲಾಗಿದೆ. ಪ್ರಕ್ರಿಯೆ ಆರಂಭಿಸಲು ಸಿದ್ಧ.")
    user_files[uid] = []

bot.infinity_polling(skip_pending=True)
