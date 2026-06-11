"""
ربات تلگرام با چک عضویت چند کانال + چند ویدئو مختلف
نصب: pip install python-telegram-bot
"""

import logging
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application,
    CommandHandler,
    CallbackQueryHandler,
    ContextTypes,
)

# ─────────────────────────────────────────────
#  تنظیمات  ← اینجا رو عوض کن
# ─────────────────────────────────────────────
BOT_TOKEN = "8705907260:AAFQKjLyvEX6kzpNI-Hh-ECGPNCQNZfbPOs"

# ← کانال‌هایی که باید عضو بشن
CHANNELS = [
    {"id": "@channel_one", "name": "کانال اول 🎬"},
    {"id": "@channel_two", "name": "کانال دوم 🎥"},
]

# ← ویدئوها — هر کلید یه لینک جداست
# لینک هر ویدئو: https://t.me/DiabloUplodeBot?start=کلید
VIDEOS = {
    "video1": {
        "file_id": "FILE_ID_VIDEO_1",       # ← فایل‌آیدی ویدئو ۱
        "caption": "🎬 این ویدئوی اول ماست!",
    },
    "video2": {
        "file_id": "FILE_ID_VIDEO_2",       # ← فایل‌آیدی ویدئو ۲
        "caption": "🎥 این ویدئوی دوم ماست!",
    },
    "video3": {
        "file_id": "FILE_ID_VIDEO_3",       # ← فایل‌آیدی ویدئو ۳
        "caption": "📺 این ویدئوی سوم ماست!",
    },
    # هر چند تا ویدئو میخوای اضافه کن...
}
# ─────────────────────────────────────────────

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)


async def is_member(bot, user_id: int) -> bool:
    """چک میکنه کاربر عضو همه کانال‌ها هست یا نه"""
    for ch in CHANNELS:
        try:
            member = await bot.get_chat_member(ch["id"], user_id)
            if member.status not in ("member", "administrator", "creator"):
                return False
        except Exception:
            return False
    return True


def join_keyboard(video_key: str) -> InlineKeyboardMarkup:
    """دکمه‌های عضویت + دکمه بررسی (video_key رو نگه میداره)"""
    buttons = [
        [InlineKeyboardButton(f"📢 {ch['name']}", url=f"https://t.me/{ch['id'].lstrip('@')}")]
        for ch in CHANNELS
    ]
    buttons.append([
        InlineKeyboardButton("✅ عضو شدم، ویدئو رو بده!", callback_data=f"check_{video_key}")
    ])
    return InlineKeyboardMarkup(buttons)


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """هندلر /start?start=video1"""
    user = update.effective_user

    # گرفتن کلید ویدئو از پارامتر لینک
    video_key = context.args[0] if context.args else None

    if not video_key or video_key not in VIDEOS:
        await update.message.reply_text(
            "❌ لینک معتبر نیست. لطفاً از لینک درست استفاده کن."
        )
        return

    if await is_member(context.bot, user.id):
        await send_video(context.bot, update.message.chat_id, video_key)
    else:
        await update.message.reply_text(
            f"👋 سلام {user.first_name}!\n\n"
            "برای دریافت ویدئو، ابتدا باید عضو همه کانال‌های زیر بشی 👇",
            reply_markup=join_keyboard(video_key),
        )


async def check_join_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """وقتی کاربر دکمه «عضو شدم» رو میزنه"""
    query = update.callback_query
    await query.answer()

    # گرفتن کلید ویدئو از callback_data (مثلاً check_video2)
    video_key = query.data.replace("check_", "", 1)

    if video_key not in VIDEOS:
        await query.answer("❌ لینک معتبر نیست.", show_alert=True)
        return

    if await is_member(context.bot, query.from_user.id):
        await query.message.delete()
        await send_video(context.bot, query.message.chat_id, video_key)
    else:
        await query.answer(
            "❌ هنوز عضو همه کانال‌ها نشدی! همه رو چک کن بعد دوباره امتحان کن.",
            show_alert=True,
        )


async def send_video(bot, chat_id: int, video_key: str) -> None:
    """ارسال ویدئو به کاربر"""
    video = VIDEOS[video_key]
    await bot.send_video(
        chat_id=chat_id,
        video=video["file_id"],
        caption=video["caption"],
    )


def main() -> None:
    app = Application.builder().token(BOT_TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CallbackQueryHandler(check_join_callback, pattern=r"^check_"))

    print("✅ ربات استارت شد...")
    print()
    print("لینک‌های ویدئوها:")
    for key in VIDEOS:
        print(f"  https://t.me/DiabloUplodeBot?start={key}")

    app.run_polling()


if __name__ == "__main__":
    main()
