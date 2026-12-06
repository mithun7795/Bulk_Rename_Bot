
import os
import asyncio
import re
from telethon import TelegramClient, events
from telethon.sessions import StringSession

API_ID = int(os.environ["API_ID"])
API_HASH = os.environ["API_HASH"]
SESSION = os.environ["SESSION_STRING"]

BOT_TOKEN = os.environ["BOT_TOKEN"]
CHANNELS = [-1005630042218, -1005677139563]
OLD_USERNAME = "@DVITTALKANNADAMOVIE"

client = TelegramClient(
    StringSession(SESSION), API_ID, API_HASH
)

bot = TelegramClient(
    StringSession(), API_ID, API_HASH
)

user_files = {}

@bot.on(events.NewMessage(pattern="/start"))
async def start(event):
    user_files[event.sender_id] = []
    await event.reply(
        "ಒಂದೇ ಬಾರಿ ಹಲವು ಫೈಲ್ ಕಳುಹಿಸಿ. ಮುಗಿದ ಮೇಲೆ /done ಕಳುಹಿಸಿ."
    )

@bot.on(events.NewMessage)
async def receive(event):
    if not event.file or event.raw_text.startswith("/"):
        return

    uid = event.sender_id
    user_files.setdefault(uid, []).append(event.message)
    await event.reply(
        f"ಫೈಲ್ ಸೇರಿಸಲಾಗಿದೆ: {len(user_files[uid])}. ಇನ್ನಷ್ಟು ಕಳುಹಿಸಿ ಅಥವಾ /done."
    )

@bot.on(events.NewMessage(pattern="/done"))
async def done(event):
    uid = event.sender_id
    files = user_files.pop(uid, [])

    if not files:
        await event.reply("ಫೈಲ್‌ಗಳು ಬಂದಿಲ್ಲ.")
        return

    await event.reply(f"{len(files)} ಫೈಲ್‌ಗಳ ಪ್ರಕ್ರಿಯೆ ಆರಂಭವಾಗಿದೆ.")

    for msg in files:
        try:
            old_name = msg.file.name or "file"
            new_name = re.sub(
                re.escape(OLD_USERNAME), "", old_name,
                flags=re.IGNORECASE
            ).strip()

            path = await client.download_media(msg, file="downloads/")

            if not path:
                await event.reply(f"Download ವಿಫಲ: {old_name}")
                continue

            new_path = os.path.join("downloads", new_name)
            os.replace(path, new_path)

            for channel in CHANNELS:
                await client.send_file(
                    channel, new_path,
                    caption=" "
                )

            os.remove(new_path)
            await event.reply(f"ಪೂರ್ಣಗೊಂಡಿದೆ: {new_name}")

        except Exception as e:
            await event.reply(f"Error: {str(e)[:300]}")

async def main():
    os.makedirs("downloads", exist_ok=True)
    await client.start()
    await bot.start(bot_token=BOT_TOKEN)
    print("Bulk Rename service started")
    await bot.run_until_disconnected()

asyncio.run(main())
