import os
import re
import asyncio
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

files = {}

@bot.on(events.NewMessage(pattern="/start"))
async def start(event):
    files[event.sender_id] = []
    await event.reply("ಫೈಲ್‌ಗಳನ್ನು ಒಂದೊಂದಾಗಿ ಅಥವಾ ಹಲವು ಕಳುಹಿಸಿ. ಮುಗಿದ ಮೇಲೆ /done.")

@bot.on(events.NewMessage)
async def receive(event):
    if event.file and not event.raw_text.startswith("/"):
        files.setdefault(event.sender_id, []).append(event.message)
        await event.reply(f"ಫೈಲ್ ಸೇರಿಸಲಾಗಿದೆ: {len(files[event.sender_id])}")

@bot.on(events.NewMessage(pattern="/done"))
async def done(event):
    uid = event.sender_id
    batch = files.pop(uid, [])

    if not batch:
        await event.reply("ಫೈಲ್‌ಗಳು ಬಂದಿಲ್ಲ.")
        return

    await event.reply(f"{len(batch)} ಫೈಲ್‌ಗಳ ಕೆಲಸ ಆರಂಭವಾಗಿದೆ.")

    for msg in batch:
        path = None
        new_path = None
        try:
            old_name = msg.file.name or "file"
            new_name = re.sub(
                re.escape(OLD_USERNAME), "", old_name,
                flags=re.IGNORECASE
            ).strip() or "file"

            path = await client.download_media(
                msg, file="downloads/"
            )

            if not path:
                raise Exception("Download ವಿಫಲವಾಗಿದೆ")

            new_path = os.path.join("downloads", new_name)
            os.replace(path, new_path)

            for channel in CHANNELS:
                await client.send_file(channel, new_path)

            await event.reply(f"ಪೂರ್ಣ: {new_name}")

        except Exception as e:
            await event.reply(f"ದೋಷ: {str(e)[:250]}")

        finally:
            for p in (path, new_path):
                if p and os.path.exists(p):
                    os.remove(p)

async def main():
    os.makedirs("downloads", exist_ok=True)
    await client.start()
    await bot.start(bot_token=BOT_TOKEN)
    print("Bot started")
    await bot.run_until_disconnected()

asyncio.run(main())
