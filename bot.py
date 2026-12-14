import os
import logging
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import Command
from aiogram.webhook.aiohttp_server import SimpleRequestHandler, setup_application
from aiohttp import web

# Environment dan olamiz - Render'da yozasan!
TOKEN = os.getenv("BOT_TOKEN")
ADMIN_ID = int(os.getenv("ADMIN_ID", "0"))
CHANNEL_ID = os.getenv("CHANNEL_ID") # Masalan: @anime_kanal
WEBHOOK_URL = os.getenv("WEBHOOK_URL") # Render linki
PORT = int(os.getenv("PORT", "10000"))

bot = Bot(token=TOKEN)
dp = Dispatcher()

# Anime bazasi - oddiy, keyin to'ldirasan
anime_db = {
    "1": {"nomi": "Naruto", "qism": 720, "link": "https://t.me/anime_kanal/1"},
    "2": {"nomi": "One Piece", "qism": 1100, "link": "https://t.me/anime_kanal/2"},
    "3": {"nomi": "Apothecary Diaries", "qism": 24, "link": "https://t.me/anime_kanal/3"},
}

# Majburiy obuna tekshirish
async def obuna_tekshir(user_id: int):
    try:
        member = await bot.get_chat_member(CHANNEL_ID, user_id)
        return member.status in ["member", "administrator", "creator"]
    except:
        return False

@dp.message(Command("start"))
async def start(msg: types.Message):
    if not await obuna_tekshir(msg.from_user.id):
        kb = types.InlineKeyboardMarkup(inline_keyboard=[
            [types.InlineKeyboardButton(text="📢 Kanalga Obuna Bo'lish", url=f"https://t.me/{CHANNEL_ID.replace('@','')}")],
            [types.InlineKeyboardButton(text="✅ Obuna Bo'ldim", callback_data="check_sub")]
        ])
        await msg.answer("Botdan foydalanish uchun kanalga obuna bo'ling! 👇", reply_markup=kb)
        return

    kb = types.InlineKeyboardMarkup(inline_keyboard=[
        [types.InlineKeyboardButton(text="🔍 Anime Qidirish", callback_data="search")],
        [types.InlineKeyboardButton(text="🎲 Tasodifiy Anime", callback_data="random")],
        [types.InlineKeyboardButton(text="🔥 Top Anime'lar", callback_data="top")],
        [types.InlineKeyboardButton(text="📂 Janrlar", callback_data="genre")],
    ])
    await msg.answer("Assalomu alaykum! Anime tanlang! 🎌", reply_markup=kb)

@dp.callback_query(F.data == "check_sub")
async def check_sub(call: types.CallbackQuery):
    if await obuna_tekshir(call.from_user.id):
        await call.message.answer("Rahmat! Endi foydalanishingiz mumkin! ✅ /start ni bosing")
    else:
        await call.answer("Hali obuna bo'lmadingiz! ❌", show_alert=True)

@dp.message(Command("admin"))
async def admin(msg: types.Message):
    if msg.from_user.id != ADMIN_ID:
        await msg.answer("Siz admin emassiz! ❌")
        return
    kb = types.InlineKeyboardMarkup(inline_keyboard=[
        [types.InlineKeyboardButton(text="➕ Anime Qo'shish", callback_data="add_anime")],
        [types.InlineKeyboardButton(text="❌ Anime O'chirish", callback_data="del_anime")],
        [types.InlineKeyboardButton(text="📊 Statistika", callback_data="stat")],
        [types.InlineKeyboardButton(text="📢 Hammaga Xabar", callback_data="broadcast")],
    ])
    await msg.answer("Admin Panel! 👑", reply_markup=kb)

@dp.message(F.text)
async def qidiruv(msg: types.Message):
    # Kod bilan qidiruv
    kod = msg.text.strip()
    if kod in anime_db:
        a = anime_db[kod]
        await msg.answer(f"🎬 {a['nomi']}\n📺 Qismlar: {a['qism']}\n👉 {a['link']}")
        return
    # Nom bilan qidiruv
    for kod, a in anime_db.items():
        if msg.text.lower() in a['nomi'].lower():
            await msg.answer(f"🎬 {a['nomi']}\n📺 Qismlar: {a['qism']}\n👉 {a['link']}")
            return
    await msg.answer("Topilmadi! 😢 Kodni yoki nomni to'g'ri yozing!")

# Webhook uchun
async def on_startup(app):
    await bot.set_webhook(f"{WEBHOOK_URL}/webhook")

def main():
    app = web.Application()
    SimpleRequestHandler(dispatcher=dp, bot=bot).register(app, path="/webhook")
    setup_application(app, dp, bot=bot)
    app.on_startup.append(on_startup)
    web.run_app(app, host="0.0.0.0", port=PORT)

if __name__ == "__main__":
    main()
