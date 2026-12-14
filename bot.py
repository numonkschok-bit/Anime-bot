import os, asyncio, json, random
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup

TOKEN = os.getenv("BOT_TOKEN")
ADMIN_ID = int(os.getenv("ADMIN_ID", "0"))

bot = Bot(token=TOKEN)
dp = Dispatcher()

# --- FAYL ---
def load(fayl, default):
    try:
        with open(fayl, "r", encoding="utf-8") as f:
            return json.load(f)
    except:
        return default

def save(fayl, data):
    with open(fayl, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

anime_db = load("anime.json", {
    "1": {"nomi": "Naruto", "link": "https://t.me/anime_kanal/1"},
    "2": {"nomi": "One Piece", "link": "https://t.me/anime_kanal/2"},
    "3": {"nomi": "Apothecary Diaries", "link": "https://t.me/anime_kanal/3"},
})
kanallar = load("kanallar.json", ["@anime_kanal"])
sozlama = load("sozlama.json", {"majburiy": True})

class AdminState(StatesGroup):
    kanal_qoshish = State()
    anime_kod = State()
    anime_nom = State()
    anime_link = State()

# --- KEYBOARD BUTTONLAR ---
def user_kb():
    return types.ReplyKeyboardMarkup(keyboard=[
        [types.KeyboardButton(text="🔍 Anime Qidirish"), types.KeyboardButton(text="🎲 Tasodifiy Anime")],
        [types.KeyboardButton(text="🔥 Top Anime'lar"), types.KeyboardButton(text="📂 Barcha Anime'lar")],
    ], resize_keyboard=True)

def admin_kb():
    return types.ReplyKeyboardMarkup(keyboard=[
        [types.KeyboardButton(text="➕ Anime Qo'shish"), types.KeyboardButton(text="📂 Anime Ro'yxati")],
        [types.KeyboardButton(text="📢 Majburiy Obuna"), types.KeyboardButton(text="➕ Kanal Qo'shish")],
        [types.KeyboardButton(text="📂 Kanal Ro'yxati"), types.KeyboardButton(text="🏠 Bosh Menyu")],
    ], resize_keyboard=True)

# --- MAJBURIY OBUNA TEKSHIRISH ---
async def obuna_tekshir(user_id: int):
    if not sozlama.get("majburiy", True) or not kanallar:
        return True, []
    yoq = []
    for kanal in kanallar:
        try:
            m = await bot.get_chat_member(kanal, user_id)
            if m.status not in ["member", "administrator", "creator"]:
                yoq.append(kanal)
        except:
            yoq.append(kanal)
    return len(yoq) == 0, yoq

async def obuna_xabar(msg, yoq):
    kb = types.InlineKeyboardMarkup(inline_keyboard=[])
    matn = "Botdan foydalanish uchun kanalga obuna bo'ling! 👇\n\n"
    for k in yoq:
        matn += f"📢 {k}\n"
        kb.inline_keyboard.append([types.InlineKeyboardButton(text=f"📢 {k} ga obuna bo'lish", url=f"https://t.me/{k.replace('@','')}")])
    kb.inline_keyboard.append([types.InlineKeyboardButton(text="✅ Obuna Bo'ldim", callback_data="check_sub")])
    await msg.answer(matn, reply_markup=kb)

# --- START ---
@dp.message(Command("start"))
async def start(msg: types.Message):
    ok, yoq = await obuna_tekshir(msg.from_user.id)
    if not ok:
        await obuna_xabar(msg, yoq)
        return
    await msg.answer("Assalomu alaykum! Anime tanlang! 🎌\n\nAnime nomini yoki kodini yozing!", reply_markup=user_kb())

@dp.callback_query(F.data == "check_sub")
async def check_sub(call: types.CallbackQuery):
    ok, yoq = await obuna_tekshir(call.from_user.id)
    if ok:
        await call.message.answer("Rahmat! ✅ Endi foydalanishingiz mumkin!", reply_markup=user_kb())
    else:
        await call.answer("Hali hamma kanalga obuna bo'lmadingiz! ❌", show_alert=True)

# --- ADMIN PANEL - KEYBOARD BUTTON ---
@dp.message(Command("admin"))
async def admin(msg: types.Message):
    if msg.from_user.id != ADMIN_ID:
        await msg.answer("Siz admin emassiz! ❌")
        return
    holat = "YONIQ ✅" if sozlama.get("majburiy") else "O'CHIQ ❌"
    await msg.answer(f"Admin Panel! 👑\n\nMajburiy obuna: {holat}\nKanallar: {len(kanallar)} ta\nAnime: {len(anime_db)} ta", reply_markup=admin_kb())

@dp.message(F.text == "🏠 Bosh Menyu")
async def bosh_menyu(msg: types.Message):
    await msg.answer("Bosh menyu 🏠", reply_markup=user_kb())

# --- MAJBURIY OBUNA PANEL ---
@dp.message(F.text == "📢 Majburiy Obuna")
async def majburiy_panel(msg: types.Message):
    if msg.from_user.id != ADMIN_ID: return
    holat = "YONIQ ✅" if sozlama.get("majburiy") else "O'CHIQ ❌"
    kb = types.InlineKeyboardMarkup(inline_keyboard=[
        [types.InlineKeyboardButton(text="✅ Yoqish", callback_data="maj_on")],
        [types.InlineKeyboardButton(text="❌ O'chirish", callback_data="maj_off")],
        [types.InlineKeyboardButton(text="📂 Kanal Ro'yxati", callback_data="kanal_list")],
    ])
    await msg.answer(f"📢 Majburiy Obuna: {holat}\nKanallar soni: {len(kanallar)}", reply_markup=kb)

@dp.callback_query(F.data == "maj_on")
async def maj_on(call: types.CallbackQuery):
    sozlama["majburiy"] = True; save("sozlama.json", sozlama)
    await call.answer("Majburiy obuna YOQILDI ✅")

@dp.callback_query(F.data == "maj_off")
async def maj_off(call: types.CallbackQuery):
    sozlama["majburiy"] = False; save("sozlama.json", sozlama)
    await call.answer("Majburiy obuna O'CHIRILDI ❌")

# --- KANAL QO'SHISH / RO'YXAT / O'CHIRISH ---
@dp.message(F.text == "➕ Kanal Qo'shish")
async def kanal_qosh_start(msg: types.Message, state: FSMContext):
    if msg.from_user.id != ADMIN_ID: return
    await state.set_state(AdminState.kanal_qoshish)
    await msg.answer("Yangi kanal userini yozing:\nMasalan: @anime_kanal")

@dp.message(AdminState.kanal_qoshish)
async def kanal_qosh_qabul(msg: types.Message, state: FSMContext):
    kanal = msg.text.strip()
    if not kanal.startswith("@"):
        kanal = "@" + kanal
    if kanal not in kanallar:
        kanallar.append(kanal); save("kanallar.json", kanallar)
        await msg.answer(f"Qo'shildi! ✅ {kanal}", reply_markup=admin_kb())
    else:
        await msg.answer("Bu kanal allaqachon bor! ❌", reply_markup=admin_kb())
    await state.clear()

@dp.message(F.text == "📂 Kanal Ro'yxati")
async def kanal_list_msg(msg: types.Message):
    if msg.from_user.id != ADMIN_ID: return
    await kanal_list_show(msg)

async def kanal_list_show(msg_or_call):
    if not kanallar:
        txt = "Kanal yo'q! 😢"
    else:
        txt = "📂 Kanal Ro'yxati:\n\n"
        for i, k in enumerate(kanallar, 1):
            txt += f"{i}. {k}\n"
        txt += "\nO'chirish uchun kanalni bosing 👇"
    kb = types.InlineKeyboardMarkup(inline_keyboard=[])
    for k in kanallar:
        kb.inline_keyboard.append([types.InlineKeyboardButton(text=f"❌ {k} ni o'chirish", callback_data=f"del_kanal:{k}")])
    if hasattr(msg_or_call, "answer"):
        await msg_or_call.answer(txt, reply_markup=kb)
    else:
        await msg_or_call.message.edit_text(txt, reply_markup=kb)

@dp.callback_query(F.data == "kanal_list")
async def kanal_list_cb(call: types.CallbackQuery):
    await kanal_list_show(call)

@dp.callback_query(F.data.startswith("del_kanal:"))
async def del_kanal(call: types.CallbackQuery):
    kanal = call.data.split(":", 1)[1]
    if kanal in kanallar:
        kanallar.remove(kanal); save("kanallar.json", kanallar)
    await call.answer(f"O'chirildi! ❌ {kanal}")
    await call.message.answer(f"O'chirildi! ✅ {kanal}", reply_markup=admin_kb())

# --- ANIME QO'SHISH ---
@dp.message(F.text == "➕ Anime Qo'shish")
async def anime_qosh_start(msg: types.Message, state: FSMContext):
    if msg.from_user.id != ADMIN_ID: return
    await state.set_state(AdminState.anime_kod)
    await msg.answer("Anime kodini yozing:\nMasalan: 4")

@dp.message(AdminState.anime_kod)
async def anime_kod_qabul(msg: types.Message, state: FSMContext):
    await state.update_data(kod=msg.text.strip())
    await state.set_state(AdminState.anime_nom)
    await msg.answer("Anime nomini yozing:\nMasalan: Demon Slayer")

@dp.message(AdminState.anime_nom)
async def anime_nom_qabul(msg: types.Message, state: FSMContext):
    await state.update_data(nomi=msg.text.strip())
    await state.set_state(AdminState.anime_link)
    await msg.answer("Anime linkini yozing:\nTelegram kanal linki\nMasalan: https://t.me/anime_kanal/10")

@dp.message(AdminState.anime_link)
async def anime_link_qabul(msg: types.Message, state: FSMContext):
    data = await state.get_data()
    anime_db[data["kod"]] = {"nomi": data["nomi"], "link": msg.text.strip()}
    save("anime.json", anime_db)
    await state.clear()
    await msg.answer(f"Qo'shildi! ✅\n\n🎬 {data['nomi']}\n🔢 Kodi: {data['kod']}\n🔗 {msg.text}", reply_markup=admin_kb())

# --- ANIME RO'YXATI / O'CHIRISH ---
@dp.message(F.text == "📂 Anime Ro'yxati")
async def anime_list_msg(msg: types.Message):
    if msg.from_user.id != ADMIN_ID: return
    if not anime_db:
        await msg.answer("Anime yo'q! 😢"); return
    txt = "📂 Anime Ro'yxati:\n\n"
    for kod, a in anime_db.items():
        txt += f"🔢 {kod} - {a['nomi']}\n"
    txt += "\nO'chirish uchun bosing 👇"
    kb = types.InlineKeyboardMarkup(inline_keyboard=[])
    for kod, a in anime_db.items():
        kb.inline_keyboard.append([types.InlineKeyboardButton(text=f"❌ {kod} - {a['nomi']}", callback_data=f"del_anime:{kod}")])
    await msg.answer(txt, reply_markup=kb)

@dp.callback_query(F.data.startswith("del_anime:"))
async def del_anime(call: types.CallbackQuery):
    kod = call.data.split(":", 1)[1]
    nomi = anime_db.get(kod, {}).get("nomi", kod)
    if kod in anime_db:
        del anime_db[kod]; save("anime.json", anime_db)
    await call.answer(f"O'chirildi! ❌ {nomi}")
    await call.message.answer(f"O'chirildi! ✅ {nomi}", reply_markup=admin_kb())

# --- ODDIY ODAM KNOPKALARI ---
@dp.message(F.text == "🎲 Tasodifiy Anime")
async def tasodifiy(msg: types.Message):
    ok, yoq = await obuna_tekshir(msg.from_user.id)
    if not ok:
        await obuna_xabar(msg, yoq); return
    if not anime_db:
        await msg.answer("Hozircha anime yo'q! 😢"); return
    kod, a = random.choice(list(anime_db.items()))
    await msg.answer(f"🎲 Tasodifiy Anime!\n\n🎬 {a['nomi']}\n🔢 Kodi: {kod}\n🔗 {a['link']}")

@dp.message(F.text == "🔥 Top Anime'lar")
async def top_anime(msg: types.Message):
    ok, yoq = await obuna_tekshir(msg.from_user.id)
    if not ok:
        await obuna_xabar(msg, yoq); return
    txt = "🔥 Top Anime'lar:\n\n"
    for kod, a in list(anime_db.items())[:10]:
        txt += f"🔢 {kod} - {a['nomi']}\n"
    txt += "\nKodini yoki nomini yozing!"
    await msg.answer(txt)

@dp.message(F.text == "📂 Barcha Anime'lar")
async def barcha_anime(msg: types.Message):
    ok, yoq = await obuna_tekshir(msg.from_user.id)
    if not ok:
        await obuna_xabar(msg, yoq); return
    txt = "📂 Barcha Anime'lar:\n\n"
    for kod, a in anime_db.items():
        txt += f"🔢 {kod} - {a['nomi']}\n"
    await msg.answer(txt)

@dp.message(F.text == "🔍 Anime Qidirish")
async def qidirish_info(msg: types.Message):
    await msg.answer("Anime nomini yoki kodini yozing!\nMasalan: Naruto yoki 1")

# --- KOD ORQALI / NOM ORQALI QIDIRISH ---
@dp.message(F.text)
async def qidiruv(msg: types.Message):
    if msg.text.startswith("/") or msg.text in ["🔍 Anime Qidirish", "🎲 Tasodifiy Anime", "🔥 Top Anime'lar", "📂 Barcha Anime'lar", "➕ Anime Qo'shish", "📂 Anime Ro'yxati", "📢 Majburiy Obuna", "➕ Kanal Qo'shish", "📂 Kanal Ro'yxati", "🏠 Bosh Menyu"]:
        return
    ok, yoq = await obuna_tekshir(msg.from_user.id)
    if not ok:
        await obuna_xabar(msg, yoq); return

    soz = msg.text.strip()

    # 1. KOD ORQALI
    if soz in anime_db:
        a = anime_db[soz]
        await msg.answer(f"🎬 {a['nomi']}\n🔢 Kodi: {soz}\n🔗 {a['link']}")
        return

    # 2. NOM ORQALI
    for kod, a in anime_db.items():
        if soz.lower() in a['nomi'].lower() or a['nomi'].lower() in soz.lower():
            await msg.answer(f"🎬 {a['nomi']}\n🔢 Kodi: {kod}\n🔗 {a['link']}")
            return

    # 3. TOPILMASA
    await msg.answer(
        "Topilmadi! 😢\n\n"
        "Nomidan topolmadim!\n"
        "Kodini yozib ko'ring!\n"
        "Kod Telegram kanalda! 📢\n\n"
        "Kanalga kiring, anime ostida kodi yozilgan!\n"
        "Masalan: 1, 2, 3..."
    )

async def main():
    print("Bot ishga tushdi! 🚀 Polling...")
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
