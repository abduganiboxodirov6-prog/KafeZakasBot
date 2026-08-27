
import asyncio
import json
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import Command

BOT_TOKEN = "8925434702:AAF5zMe4vWP-0G2JGYtnyKgAC_tYT_k2llc"
ADMIN_ID =  "@abdugani_22" # O'zingizning Telegram ID - @userinfobot dan oling
CAFE_NAME = "Burger House"

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()

# Menyuni shu yerda o'zgartirasiz - mijozga qarab
MENU = {
    "🍔 Burger Set": 45000,
    "🌯 Lavash": 28000,
    "🍟 Fri + Cola": 20000,
    "🍕 Pizza": 65000
}

orders = []

@dp.message(Command("start"))
async def start(m: types.Message):
    buttons = [[types.KeyboardButton(text=name)] for name in MENU.keys()]
    buttons.append([types.KeyboardButton(text="📍 Manzil yuborish", request_location=True)])
    kb = types.ReplyKeyboardMarkup(keyboard=buttons, resize_keyboard=True)
    await m.answer(f"*{CAFE_NAME} ga xush kelibsiz!*\n\nMenyudan tanlang va buyurtma bering. Yetkazib berish bepul!", parse_mode="Markdown", reply_markup=kb)

@dp.message(F.text.in_(MENU.keys()))
async def menu_click(m: types.Message):
    price = MENU[m.text]
    kb = types.InlineKeyboardMarkup(inline_keyboard=[
        [types.InlineKeyboardButton(text=f"✅ Buyurtma berish - {price} so'm", callback_data=f"order_{m.text}")]
    ])
    await m.answer(f"*{m.text}*\nNarxi: {price} so'm\n\nBuyurtma berish uchun tugmani bosing:", parse_mode="Markdown", reply_markup=kb)

@dp.callback_query(F.data.startswith("order_"))
async def order_cb(c: types.CallbackQuery):
    product = c.data.replace("order_", "")
    price = MENU[product]
    user = c.from_user
    order_text = f"🆕 YANGI BUYURTMA!\n\n🍽 {product} - {price}\n👤 {user.full_name} (@{user.username})\n🆔 {user.id}\n📞 Tel: {user.id}"
    
    # Admin ga yuborish
    try:
        await bot.send_message(ADMIN_ID, order_text)
    except:
        pass
    
    # Faylga saqlash
    orders.append({"product": product, "user": user.id, "name": user.full_name})
    with open("buyurtmalar.json", "w", encoding="utf-8") as f:
        json.dump(orders, f, ensure_ascii=False, indent=2)
    
    await c.message.answer("✅ Buyurtmangiz qabul qilindi! Operator 5 daqiqada bog'lanadi. Rahmat!")

@dp.message(F.location)
async def location(m: types.Message):
    await m.answer("📍 Manzilingiz qabul qilindi! Buyurtmangiz shu manzilga yetkaziladi.")
    await bot.send_message(ADMIN_ID, f"📍 Yangi manzil: {m.from_user.full_name}\nhttps://maps.google.com/?q={m.location.latitude},{m.location.longitude}")

async def main():
    print(f"{CAFE_NAME} bot ishga tushdi...")
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
