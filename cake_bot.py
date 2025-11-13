import telebot
from telebot import types
import datetime

# =======================
# Token va admin ID
# =======================
BOT_TOKEN = "8276897819:AAGXixyGPZzrMaCkvMj3YThNS6E7zkWbGw8"
ADMIN_ID = 6264831877
bot = telebot.TeleBot(BOT_TOKEN)

# =======================
# Foydalanuvchi ma'lumotlari
# =======================
user_data = {}

# Mahsulotlar ro‘yxati
products = {
    "tort1": "🍰 Shokoladli tort - 85 000 so‘m",
    "tort2": "🍓 Mevali tort - 95 000 so‘m",
    "pish1": "🥧 Qaymoqli pishiriq - 15 000 so‘m",
    "pish2": "🍩 Donut - 10 000 so‘m"
}

# =======================
# /start komandasi
# =======================
@bot.message_handler(commands=['start'])
def start(message):
    bot.send_message(message.chat.id, "Salom! 😊\nBuyurtma berishdan oldin ismingizni kiriting:")
    bot.register_next_step_handler(message, get_name)

def get_name(message):
    user_data[message.chat.id] = {"name": message.text, "phone": "", "orders": [], "date": ""}
    bot.send_message(message.chat.id, "Ajoyib! Endi telefon raqamingizni kiriting (faqat +998 bilan boshlang):")
    bot.register_next_step_handler(message, get_phone)

def get_phone(message):
    phone = message.text.strip()
    if not (phone.startswith("+998") and len(phone) == 13 and phone[1:].isdigit()):
        bot.send_message(message.chat.id, "❌ Iltimos, to‘g‘ri formatda kiriting. Masalan: +998901234567")
        bot.register_next_step_handler(message, get_phone)
        return

    user_data[message.chat.id]["phone"] = phone
    ask_date(message)

def ask_date(message):
    bot.send_message(message.chat.id, "🗓 Buyurtma kerak bo‘lgan sanani kiriting (masalan: 2025-11-15):")
    bot.register_next_step_handler(message, get_date)

def get_date(message):
    try:
        order_date = datetime.datetime.strptime(message.text, "%Y-%m-%d").date()
        today = datetime.date.today()
        if order_date < today:
            bot.send_message(message.chat.id, "❌ O‘tgan sana kiritilmadi! Iltimos, kelajakdagi sanani kiriting:")
            bot.register_next_step_handler(message, get_date)
            return
        user_data[message.chat.id]["date"] = str(order_date)
        show_main_menu(message)
    except ValueError:
        bot.send_message(message.chat.id, "❌ Noto‘g‘ri format! To‘g‘ri yozing, masalan: 2025-11-15")
        bot.register_next_step_handler(message, get_date)

# =======================
# Asosiy menyu
# =======================
def show_main_menu(message):
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    markup.add("🎂 Tortlar", "🍪 Pishiriqlar", "📞 Aloqa")
    bot.send_message(message.chat.id, "Zo‘r! Endi menyudan tanlang:", reply_markup=markup)

# =======================
# Mahsulotlar va aloqa bo‘limi
# =======================
@bot.message_handler(func=lambda message: message.text in ["🎂 Tortlar", "🍪 Pishiriqlar", "📞 Aloqa"])
def show_products_or_contact(message):
    if message.text == "📞 Aloqa":
        bot.send_message(message.chat.id, "📞 Biz bilan bog‘lanish:\n\nTel: +998970234141\nTelegram: @Amirov_Baxod1r")
        show_main_menu(message)
        return

    category = message.text
    markup = types.InlineKeyboardMarkup(row_width=2)

    if category == "🎂 Tortlar":
        with open("photos/shokoladli.jpg", "rb") as photo1, open("photos/mevali.jpg", "rb") as photo2:
            bot.send_photo(message.chat.id, photo1, caption=products["tort1"])
            bot.send_photo(message.chat.id, photo2, caption=products["tort2"])
        keys = ["tort1", "tort2"]

    elif category == "🍪 Pishiriqlar":
        with open("photos/qaymoqli.jpg", "rb") as photo1, open("photos/donut.jpg", "rb") as photo2:
            bot.send_photo(message.chat.id, photo1, caption=products["pish1"])
            bot.send_photo(message.chat.id, photo2, caption=products["pish2"])
        keys = ["pish1", "pish2"]

    user_orders = user_data[message.chat.id]["orders"]
    buttons = []
    for key in keys:
        text = "✓ " + products[key] if products[key] in user_orders else products[key]
        buttons.append(types.InlineKeyboardButton(text, callback_data=key))

    buttons.append(types.InlineKeyboardButton("🧁 Menyuga qaytish", callback_data="back"))
    buttons.append(types.InlineKeyboardButton("✅ Buyurtmani yakunlash", callback_data="finish"))
    markup.add(*buttons)

    bot.send_message(message.chat.id, "Tanlang:", reply_markup=markup)

# =======================
# Callback handler
# =======================
@bot.callback_query_handler(func=lambda call: True)
def callback_handler(call):
    user = user_data.get(call.message.chat.id)
    if not user:
        bot.send_message(call.message.chat.id, "Iltimos, /start buyrug‘ini kiriting.")
        return

    if call.data == "back":
        show_main_menu(call.message)
        return

    if call.data == "finish":
        if not user["orders"]:
            bot.send_message(call.message.chat.id, "❌ Siz hech narsa tanlamadingiz.")
            show_main_menu(call.message)
            return

        orders_text = "\n".join(user["orders"])

        # Foydalanuvchiga
        bot.send_message(call.message.chat.id,
                         f"✅ Buyurtmangiz qabul qilindi!\n\n📦 Mahsulotlar:\n{orders_text}\n"
                         f"👤 Ism: {user['name']}\n📞 Tel: {user['phone']}\n📅 Sana: {user['date']}\n\n"
                         "Tez orada siz bilan bog‘lanamiz ❤️")

        # Admin (bot egasi)ga
        bot.send_message(ADMIN_ID,
                         f"🆕 Yangi buyurtma!\n\n👤 Ism: {user['name']}\n📞 Tel: {user['phone']}\n📅 Sana: {user['date']}\n📦 Mahsulotlar:\n{orders_text}")

        user["orders"] = []
        show_main_menu(call.message)
        return

    product_name = products.get(call.data)
    if product_name:
        if product_name in user["orders"]:
            user["orders"].remove(product_name)
            bot.answer_callback_query(call.id, text=f"{product_name} olib tashlandi ❌")
        else:
            user["orders"].append(product_name)
            bot.answer_callback_query(call.id, text=f"{product_name} tanlandi ✅")

        show_products_or_contact(call.message)


print("✅ Bot ishga tushdi!")
bot.infinity_polling()






