"""
این ربات کمکی برای گرفتن FILE_ID ویدئوست.
ویدئو رو به این ربات بفرست، file_id رو بهت میده.
بعد اون رو در telegram_bot.py جایگزین VIDEO_FILE_ID کن.
"""

from telegram import Update
from telegram.ext import Application, MessageHandler, filters, ContextTypes

BOT_TOKEN = "8705907260:AAFQKjLyvEX6kzpNI-Hh-ECGPNCQNZfbPOs"


async def get_file_id(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.message.video:
        file_id = update.message.video.file_id
        await update.message.reply_text(f"✅ VIDEO_FILE_ID:\n`{file_id}`", parse_mode="Markdown")
    else:
        await update.message.reply_text("لطفاً یه ویدئو بفرست.")


def main():
    app = Application.builder().token(BOT_TOKEN).build()
    app.add_handler(MessageHandler(filters.VIDEO, get_file_id))
    print("ویدئو رو به ربات بفرست تا file_id بگیری...")
    app.run_polling()


if __name__ == "__main__":
    main()
