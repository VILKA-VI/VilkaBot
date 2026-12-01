import logging

from telegram.ext import (ApplicationBuilder, CommandHandler, MessageHandler,
                          filters)

import config
from handlers import (error_handler, get_id, handle_location, say_hi,
                      wake_up)


def run_bot():

    if not config.TOKEN:
        raise SystemExit('Не найден TOKEN в файле .env')

    app = ApplicationBuilder().token(config.TOKEN).build()

    app.add_handler(CommandHandler('start', wake_up))
    app.add_handler(CommandHandler('milD', get_id))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, say_hi))
    app.add_handler(MessageHandler(filters.LOCATION, handle_location))
    app.add_error_handler(error_handler)

    app.run_polling()