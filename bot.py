from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters, ContextTypes

# Функция, которая будет вызываться при вводе команды /start
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Привет! Я бот в Telegram. Чем могу помочь?")

# Функция для ответа на текстовые сообщения
async def echo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_message = update.message.text
    await update.message.reply_text(f"Вы сказали: {user_message}")

# Основная функция для запуска бота
def main():
    # Замените 'YOUR_BOT_TOKEN' на токен вашего бота
    app = ApplicationBuilder().token("7951344994:AAGD9eRyu5xKzWGTe0ZxG_MnGXhlVwsAFNU").build()

    # Добавляем обработчики команд и сообщений
    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, echo))

    # Запускаем бота в режиме polling (бот проверяет обновления от Telegram)
    app.run_polling()

if __name__ == "__main__":
    main()
