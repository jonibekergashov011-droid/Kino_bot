import asyncio
import logging

from aiogram import Bot, Dispatcher, types, F
from aiogram.filters.command import Command
from aiogram.enums import ParseMode
from aiogram.utils.keyboard import InlineKeyboardBuilder, ReplyKeyboardBuilder
from aiogram.types import KeyboardButton
from aiogram.client.default import DefaultBotProperties

# ================== SOZLAMALAR ==================

TOKEN = "8733756919:AAEeOj-7MM3mqovHkWYAzkF6kyXu1V_lnrQ"
CHANNEL_ID = "@ergashov_55"
ADMIN_CONTACT_USERNAME = "@ergashov_5"
ADMIN_ID = 5527380725

# ================== REKLAMA ==================

USERS = set()
ADMIN_WAITING_BROADCAST = False

# ================== KINOLAR ==================

MOVIES = {
    "1": {
        "title": "New-York Maxluqi",
        "parts": {
            "1": { "480p": "FILE_ID" }
        }
    },
    "2": {
        "title": "Masxaraboz U",
        "parts": {
            "1": { "720p": "FILE_ID" },
            "2": { "720p": "FILE_ID" }
        }
    }
}

# ================== LOG ==================

logging.basicConfig(level=logging.INFO)

# ================== BOT ==================

bot = Bot(token=TOKEN, default=DefaultBotProperties(parse_mode=ParseMode.HTML))
dp = Dispatcher()

# ================== YORDAMCHI ==================

async def check_subscription(user_id):
    try:
        member = await bot.get_chat_member(CHANNEL_ID, user_id)
        return member.status in ["creator", "administrator", "member"]
    except:
        return False

def main_menu(user_id=None):
    kb = ReplyKeyboardBuilder()
    kb.row(KeyboardButton(text="Admin bilan aloqa"))
    if user_id == ADMIN_ID:
        kb.row(KeyboardButton(text="📢 Reklama qilish"))
    return kb.as_markup(resize_keyboard=True)

# ================== START ==================

@dp.message(Command("start"))
async def start(message: types.Message):
    USERS.add(message.from_user.id)

    if not await check_subscription(message.from_user.id):
        kb = InlineKeyboardBuilder()
        kb.add(types.InlineKeyboardButton(
            text="Kanalga a'zo bo‘lish",
            url=f"https://t.me/{CHANNEL_ID.replace('@','')}"
        ))
        kb.add(types.InlineKeyboardButton(text="Tekshirish", callback_data="check_sub"))
        await message.answer("Botdan foydalanish uchun kanalga a'zo bo‘ling!", reply_markup=kb.as_markup())
        return

    await message.answer(
        "🎬 Kino botga xush kelibsiz!\n\nKino kodini yuboring:",
        reply_markup=main_menu(message.from_user.id)
    )

# ================== OBUNA TEKSHIRISH ==================

@dp.callback_query(F.data == "check_sub")
async def check_sub(cb: types.CallbackQuery):
    if await check_subscription(cb.from_user.id):
        await cb.message.delete()
        await cb.message.answer("✅ Endi botdan foydalanishingiz mumkin",
                                reply_markup=main_menu(cb.from_user.id))
    else:
        await cb.answer("❌ Avval kanalga a'zo bo‘ling", show_alert=True)

# ================== ADMIN FILE_ID ==================

@dp.message(F.video | F.document)
async def get_file_id(message: types.Message):
    if message.from_user.id == ADMIN_ID:
        file_id = message.video.file_id if message.video else message.document.file_id
        await message.reply(f"📁 FILE_ID:\n<code>{file_id}</code>")

# ================== ADMIN REKLAMA ==================

@dp.message(F.text == "📢 Reklama qilish")
async def start_broadcast(message: types.Message):
    global ADMIN_WAITING_BROADCAST
    if message.from_user.id != ADMIN_ID:
        return
    ADMIN_WAITING_BROADCAST = True
    await message.answer("📨 Reklama matnini yuboring:")

@dp.message()
async def send_broadcast(message: types.Message):
    global ADMIN_WAITING_BROADCAST

    if message.from_user.id != ADMIN_ID:
        return
    if not ADMIN_WAITING_BROADCAST:
        return

    ok = 0
    fail = 0

    for user in USERS:
        try:
            await bot.send_message(user, message.text)
            ok += 1
        except:
            fail += 1

    ADMIN_WAITING_BROADCAST = False
    await message.answer(f"✅ Reklama yuborildi\n📨 Yetdi: {ok}\n❌ Yetmadi: {fail}")

# ================== KINO KOD ==================

@dp.message(F.text.isdigit())
async def movie_code(message: types.Message):
    if message.text not in MOVIES:
        await message.answer("❌ Bunday kino yo‘q")
        return

    movie = MOVIES[message.text]
    kb = InlineKeyboardBuilder()
    for p in movie["parts"]:
        kb.add(types.InlineKeyboardButton(text=f"{p}-qism", callback_data=f"part_{message.text}_{p}"))

    await message.answer(f"🎬 <b>{movie['title']}</b>", reply_markup=kb.as_markup())

# ================== QISM ==================

@dp.callback_query(F.data.startswith("part_"))
async def part_select(cb: types.CallbackQuery):
    _, code, part = cb.data.split("_")
    qualities = MOVIES[code]["parts"][part]

    kb = InlineKeyboardBuilder()
    for q in qualities:
        kb.add(types.InlineKeyboardButton(text=q, callback_data=f"send_{code}_{part}_{q}"))

    await cb.message.edit_text("Sifatni tanlang:", reply_markup=kb.as_markup())

# ================== VIDEO ==================

@dp.callback_query(F.data.startswith("send_"))
async def send_movie(cb: types.CallbackQuery):
    _, code, part, q = cb.data.split("_")
    file_id = MOVIES[code]["parts"][part][q]
    await bot.send_video(cb.from_user.id, file_id)

# ================== RUN ==================

async def main():
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())