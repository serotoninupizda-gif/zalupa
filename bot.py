import logging
from telegram import Update, ReplyKeyboardRemove
from telegram.ext import (
    Application, CommandHandler, MessageHandler, filters,
    ContextTypes, ConversationHandler
)
from telegram.error import TelegramError

# Настройка логирования
logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# Состояния диалога
AGE, LOCATION, OCCUPATION, WALLET_TYPE, WALLET_ADDRESS = range(5)

# Токен бота (замени на свой)
BOT_TOKEN = "7711246112:AAG6N-NW8MNZWzdt0g2qEXH8HJWcUdEXwf4"

# ID чата администратора
ADMIN_CHAT_ID = "8300496105"

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    try:
        await update.message.reply_text(
            "<b>Добро пожаловать в наш эксклюзивный проект</b>\n\n"
            "Мы — команда визионеров, формирующая передовой маркетплейс для криптовалют. "
            "Заполните анкету, чтобы присоединиться к элите финансового будущего.\n\n"
            "<b>Шаг первый</b>: Укажите ваш возраст.",
            parse_mode="HTML",
            reply_markup=ReplyKeyboardRemove()
        )
        return AGE
    except TelegramError as e:
        logger.error(f"Ошибка в start: {e}")
        return ConversationHandler.END

async def age(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    context.user_data["age"] = update.message.text
    await update.message.reply_text("<b>Шаг второй</b>: Укажите место жительства (город, страна).", parse_mode="HTML")
    return LOCATION

async def location(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    context.user_data["location"] = update.message.text
    await update.message.reply_text("<b>Шаг третий</b>: Опишите вашу профессию и опыт.", parse_mode="HTML")
    return OCCUPATION

async def occupation(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    context.user_data["occupation"] = update.message.text
    await update.message.reply_text("<b>Шаг четвёртый</b>: Укажите используемый криптокошелёк (MetaMask, Trust Wallet и т.д.).", parse_mode="HTML")
    return WALLET_TYPE

async def wallet_type(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    context.user_data["wallet_type"] = update.message.text
    await update.message.reply_text(
        "<b>Шаг пятый</b>: Предоставьте адрес кошелька для верификации.\n"
        "<i>Конфиденциальность данных гарантирована.</i>",
        parse_mode="HTML"
    )
    return WALLET_ADDRESS

async def wallet_address(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    context.user_data["wallet_address"] = update.message.text

    user_id = update.effective_user.id
    username = update.effective_user.username or "Без username"
    first_name = update.effective_user.first_name or "Без имени"

    resume = (
        f"<b>Новая заявка: Эксклюзивный кандидат</b>\n\n"
        f"<b>Профиль</b>: @{username} ({first_name}, ID: {user_id})\n"
        f"<b>Возраст</b>: {context.user_data['age']}\n"
        f"<b>Жительство</b>: {context.user_data['location']}\n"
        f"<b>Профессия</b>: {context.user_data['occupation']}\n"
        f"<b>Кошелёк</b>: {context.user_data['wallet_type']}\n"
        f"<b>Адрес</b>: {context.user_data['wallet_address']}\n\n"
        f"<b>Профиль</b>: <a href=\"https://t.me/{username}\">Перейти</a>"
    )

    await context.bot.send_message(chat_id=ADMIN_CHAT_ID, text=resume, parse_mode="HTML")
    await update.message.reply_text(
        "<b>Заявка принята</b>\n\n"
        "Благодарим за стремление к совершенству. Ваша анкета передана команде — "
        "мы свяжемся, если вы достойны места среди нас.",
        parse_mode="HTML"
    )

    context.user_data.clear()
    return ConversationHandler.END

async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    await update.message.reply_text("<b>Заявка отменена</b>\n\nВернитесь в любой момент: /start.", parse_mode="HTML")
    context.user_data.clear()
    return ConversationHandler.END

async def error_handler(update: object, context: ContextTypes.DEFAULT_TYPE) -> None:
    logger.error(f"Ошибка: {context.error}")

def main() -> None:
    application = Application.builder().token(BOT_TOKEN).build()

    conv_handler = ConversationHandler(
        entry_points=[CommandHandler("start", start)],
        states={
            AGE: [MessageHandler(filters.TEXT & ~filters.COMMAND, age)],
            LOCATION: [MessageHandler(filters.TEXT & ~filters.COMMAND, location)],
            OCCUPATION: [MessageHandler(filters.TEXT & ~filters.COMMAND, occupation)],
            WALLET_TYPE: [MessageHandler(filters.TEXT & ~filters.COMMAND, wallet_type)],
            WALLET_ADDRESS: [MessageHandler(filters.TEXT & ~filters.COMMAND, wallet_address)],
        },
        fallbacks=[CommandHandler("cancel", cancel)],
    )

    application.add_handler(conv_handler)
    application.add_error_handler(error_handler)

    print("Бот запущен успешно. Нажмите Ctrl+C для остановки.")
    application.run_polling()

if __name__ == "__main__":
    main()
