import asyncio
import logging
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardMarkup, InlineKeyboardButton

# 🛑 MA'LUMOTLARINGIZNI TO'G'RI KIRITING:
BOT_TOKEN = "8774420763:AAHvPyyoRgsaz9qIA8aNt-i8t8i8zwissLs"
KANAL_ID = "@sizning_kanalingiz"  # E'lonlar kanali (bot bu kanalda admin bo'lishi shart)
ADMIN_ID = 123456789  # 👈 BU YERGA O'ZINGIZNING TELEGRAM ID-RAQAMINGIZNI YOZING!

logging.basicConfig(level=logging.INFO)
bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()

class ElonState(StatesGroup):
    sarlavha = State()
    tavsif = State()
    narxi = State()
    rasm = State()
    aloqa = State()

def bosh_menyu():
    kb = [[KeyboardButton(text="📢 E'lon berish")]]
    return ReplyKeyboardMarkup(keyboard=kb, resize_keyboard=True)

@dp.message(CommandStart())
async def cmd_start(message: types.Message):
    await message.answer(
        f"🌟 Salom {message.from_user.full_name}!\n"
        "Eng zamonaviy e'lonlar botiga xush kelibsiz.\n"
        "E'lon berish uchun quyidagi tugmani bosing:",
        reply_markup=bosh_menyu()
    )

@dp.message(F.text == "📢 E'lon berish")
async def elon_boshlash(message: types.Message, state: FSMContext):
    await message.answer("📌 Sarlavha kiriting (Masalan: iPhone 14 Pro Max sotiladi):")
    await state.set_state(ElonState.sarlavha)

@dp.message(ElonState.sarlavha)
async def get_sarlavha(message: types.Message, state: FSMContext):
    await state.update_data(sarlavha=message.text)
    await message.answer("📝 Mahsulot haqida batafsil ma'lumot (tavsif) yozing:")
    await state.set_state(ElonState.tavsif)

@dp.message(ElonState.tavsif)
async def get_tavsif(message: types.Message, state: FSMContext):
    await state.update_data(tavsif=message.text)
    await message.answer("💰 Narxini kiriting (Masalan: 900 $ yoki kelishiladi):")
    await state.set_state(ElonState.narxi)

@dp.message(ElonState.narxi)
async def get_narxi(message: types.Message, state: FSMContext):
    await state.update_data(narxi=message.text)
    await message.answer("📸 Mahsulot rasmini yuboring (Faqat 1 ta rasm):")
    await state.set_state(ElonState.rasm)

@dp.message(ElonState.rasm, F.photo)
async def get_rasm(message: types.Message, state: FSMContext):
    # Eng sifatli rasm ID sini saqlaymiz
    photo_id = message.photo[-1].file_id
    await state.update_data(rasm=photo_id)
    await message.answer("📞 Aloqa uchun telefon raqam yoki Telegram username kiriting:")
    await state.set_state(ElonState.aloqa)

@dp.message(ElonState.rasm)
async def rasm_xato(message: types.Message):
    await message.answer("⚠️ Iltimos, faqat rasm yuboring!")

@dp.message(ElonState.aloqa)
async def get_aloqa(message: types.Message, state: FSMContext):
    await state.update_data(aloqa=message.text)
    data = await state.get_data()
    await state.clear()
    
    await message.answer("🎉 Rahmat! E'loningiz qabul qilindi va me'yor korlar (admin) tekshiruviga yuborildi.", reply_markup=bosh_menyu())
    
    # Admin uchun tugmalar (Inline)
    admin_keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="✅ Tasdiqlash", callback_data="tasdiq"),
            InlineKeyboardButton(text="❌ Rad etish", callback_data="rad")
        ]
    ])
    
    # E'lon matnini shakllantirish
    elon_matni = (
        f"🆕 **YANGI E'LON**\n\n"
        f"📌 **Sarlavha:** {data['sarlavha']}\n"
        f"📝 **Tavsif:** {data['tavsif']}\n"
        f"💰 **Narxi:** {data['narxi']}\n"
        f"📞 **Aloqa:** {data['aloqa']}\n"
    )
    
    # E'lonni ko'rib chiqish uchun Adminga rasm va matn bilan yuborish
    await bot.send_photo(
        chat_id=ADMIN_ID,
        photo=data['rasm'],
        caption=f"Tekshirish uchun yangi e'lon keldi:\n\n{elon_matni}",
        reply_markup=admin_keyboard,
        parse_mode="Markdown"
    )

# Admin tugmani bosganda ishlaydigan qism
@dp.callback_query(F.data.in_({"tasdiq", "rad"}))
async def admin_qarori(call: types.CallbackQuery):
    if call.data == "tasdiq":
        # Adminga kelgan captiondan "Tekshirish uchun yangi e'lon keldi:\n\n" qismini olib tashlaymiz
        toza_matn = call.message.caption.replace("Tekshirish uchun yangi e'lon keldi:\n\n", "")
        toza_matn += f"\n🤖 @{(await bot.get_me()).username} orqali joylandi."
        
        try:
            # Kanalga rasm va matnni yuborish
            await bot.send_photo(chat_id=KANAL_ID, photo=call.message.photo[-1].file_id, caption=toza_matn, parse_mode="Markdown")
            await call.message.edit_caption(caption=f"✅ BU E'LON KANALGA JOYLASHTIRILDI!\n\n{call.message.caption}")
        except Exception as e:
            await call.answer(f"Xatolik: Bot kanalda adminmi yoki Kanal ID to'g'rimi?", show_alert=True)
    else:
        await call.message.edit_caption(caption=f"❌ BU E'LON RAD ETILDI!\n\n{call.message.caption}")
    
    await call.answer()

async def main():
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
