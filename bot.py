import sqlite3
from datetime import datetime
from telegram import (
    Update,
    ReplyKeyboardMarkup,
    KeyboardButton,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    InputFile
)
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    MessageHandler,
    CallbackQueryHandler,
    ContextTypes,
    filters,
)

TOKEN = "8510156851:AAF0KgSGpAbJCP_BYX7J10J8NQ6jpKw6Pyw"
ADMIN_CHAT_ID = 123456789  # <-- сюда вставьте ID админа
DB_PATH = "responses.db"

# ====== DB setup ======
conn = sqlite3.connect(DB_PATH)
cursor = conn.cursor()
cursor.execute('''
CREATE TABLE IF NOT EXISTS responses (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT,
    name TEXT,
    phone TEXT,
    request TEXT,
    timestamp TEXT
)
''')
conn.commit()
conn.close()

# ====== Главное меню ======
def main_menu():
    keyboard = [["📁 Портфолио", "✉ Связаться со мной"]]
    return ReplyKeyboardMarkup(keyboard, resize_keyboard=True, one_time_keyboard=False)

# ====== START / HELP ======
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Главное меню", reply_markup=main_menu())

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Доступные команды:\n/start\n/help", reply_markup=main_menu())

# ====== Handle messages ======
async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text
    step = context.user_data.get("step", 0)

    if step == 1:
        context.user_data["name"] = text
        context.user_data["step"] = 2
        await update.message.reply_photo(
            photo="https://i.postimg.cc/SR2w4Hgp/Chat-GPT-Image-24-fevr-2026-g-20-23-48.png",
            caption="[2/3] Поделитесь вашим номером телефона, нажав кнопку ниже ↓",
            reply_markup=ReplyKeyboardMarkup(
                [[KeyboardButton("Отправить номер телефона", request_contact=True)]],
                resize_keyboard=True,
                one_time_keyboard=True
            )
        )
        return

    elif step == 3:
        context.user_data["request"] = text
        context.user_data["step"] = 0
        # Сохраняем в БД
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        timestamp = datetime.now().strftime("%H:%M %d.%m")
        username = update.effective_user.username or "неизвестно"
        cursor.execute(
            "INSERT INTO responses (username, name, phone, request, timestamp) VALUES (?, ?, ?, ?, ?)",
            (username, context.user_data["name"], context.user_data.get("phone", ""), context.user_data["request"], timestamp)
        )
        response_id = cursor.lastrowid
        conn.commit()
        conn.close()

        # Отправляем сообщение пользователю
        await update.message.reply_photo(
            photo="https://i.postimg.cc/DyzcSqTC/photo-2026-02-24-20-29-19.jpg",
            caption="Благодарю за ответы! Свяжусь с Вами уже совсем скоро!",
            reply_markup=main_menu()
        )

        # Отправляем уведомление администратору
        await send_admin_notification(context, response_id, username, timestamp)
        return

    if text == "📁 Портфолио":
        await update.message.reply_photo(
            photo="https://i.postimg.cc/0yBDM3ft/portfolio.jpg",
            caption="Здесь вы можете узнать о моих проектах, работах и достижениях.",
            reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("Перейти к статье", url="https://telegra.ph/Portfolio-02-20-54")]])
        )

    elif text == "✉ Связаться со мной":
        context.user_data["step"] = 1
        await update.message.reply_photo(
            photo="https://i.postimg.cc/L6ST2rCZ/qs1.jpg",
            caption="[1/3] Здравствуйте! Как я могу к Вам обращаться? Напишите Ваше имя ↓"
        )

    else:
        await update.message.reply_text(f"Вы выбрали: {text}", reply_markup=main_menu())

# ====== Handle contact ======
async def contact_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    step = context.user_data.get("step", 0)
    if step == 2 and update.message.contact:
        context.user_data["phone"] = update.message.contact.phone_number
        context.user_data["step"] = 3
        await update.message.reply_photo(
            photo="https://i.postimg.cc/tCtYGcfL/Chat-GPT-Image-24-fevr-2026-g-20-32-56.png",
            caption="[3/3] Напишите в двух словах, какой у вас запрос ↓"
        )

# ====== Send admin notification ======
async def send_admin_notification(context, response_id, username, timestamp):
    # Краткая форма
    keyboard = [[InlineKeyboardButton("Подробнее", callback_data=f"show_{response_id}")]]
    await context.bot.send_message(
        chat_id=1725041818,
        text=f"Зарегистрирован ответ на форму 'Связаться со мной' в {timestamp} от пользователя @{username}",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )

# ====== Show full response ======
async def show_full_response(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    response_id = int(query.data.split("_")[1])
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("SELECT username, name, phone, request, timestamp FROM responses WHERE id=?", (response_id,))
    row = cursor.fetchone()
    conn.close()
    if row:
        username, name, phone, request, timestamp = row
        full_text = (
            f"Зарегистрирован ответ на форму 'Связаться со мной' в {timestamp} от пользователя @{username}\n\n"
            f"1 - Здравствуйте! Как я могу к Вам обращаться? Напишите Ваше имя ↓\n{name}\n\n"
            f"2 - Поделитесь, пожалуйста, вашим номером телефона ↓\n{phone}\n\n"
            f"3 - Напишите, пожалуйста, в двух словах, какой у вас запрос ↓\n{request}"
        )
        await query.edit_message_text(full_text)

# ====== MAIN ======
def main():
    app = ApplicationBuilder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    app.add_handler(MessageHandler(filters.CONTACT, contact_handler))
    app.add_handler(CallbackQueryHandler(show_full_response, pattern=r"show_\d+"))

    print("Bot started...")
    app.run_polling()

if __name__ == "__main__":
    main()