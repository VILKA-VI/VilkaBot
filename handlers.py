import asyncio
import logging

from telegram import KeyboardButton, ReplyKeyboardMarkup, Update
from telegram.error import TelegramError
from telegram.ext import ContextTypes

from config import MAIN_MENU
from utils import get_cat, get_rate, get_user_info, get_weather

logger = logging.getLogger(__name__)


async def wake_up(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_info = get_user_info(update)
    await context.bot.send_message(
        chat_id=user_info[0],
        text=f'Привет {user_info[2]}, спасибо, что присоединился!',
        reply_markup=MAIN_MENU)


async def get_id(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_info = get_user_info(update)
    await context.bot.send_message(
        chat_id=user_info[0], text=f'Твой ID - {user_info[0]}')


async def say_hi(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.message is None or update.message.text is None:
        return
    user_info = get_user_info(update)
    text = update.message.text
    if text == 'Сгенери аватар':
        await send_ava(update, context)
    elif text == 'Мой ID':
        await context.bot.send_message(
            chat_id=user_info[0], text=f'Твой ID: {user_info[4]}')
    elif text == 'Погода сегодня':
        await request_location(update, context)
    elif text == 'Фото котика':
        await send_cat(update, context)
    elif text == 'Курс валют 💱':
        await send_rates(update, context)
    else:
        await context.bot.send_message(
            chat_id=user_info[0], text=f'{user_info[1]}, как твои дела?')


async def request_location(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_info = get_user_info(update)
    location_keyboard = ReplyKeyboardMarkup(
        [[KeyboardButton('Отправить координаты 📍', request_location=True)]],
        resize_keyboard=True, one_time_keyboard=True)
    await context.bot.send_message(
        chat_id=user_info[0],
        text='Пожалуйста, поделитесь своей геолокацией:',
        reply_markup=location_keyboard)


async def handle_location(update: Update, context: ContextTypes.DEFAULT_TYPE):
    location = update.message.location
    if location is None:
        await update.message.reply_text('Геолокация не получена 📍')
        return
    context.user_data['location'] = (location.latitude, location.longitude)
    report = await get_weather(location.latitude, location.longitude)
    await update.message.reply_text(report)
    await update.message.reply_text('👌', reply_markup=MAIN_MENU)


async def send_ava(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_info = get_user_info(update)
    try:
        await context.bot.send_photo(
            chat_id=user_info[0], photo=user_info[3],
            caption='Твой котик-аватар 🐱')
    except TelegramError as e:
        logger.error('Не удалось отправить аватар: %r', e)
        await context.bot.send_message(
            chat_id=user_info[0], text='Не удалось создать аватар 😿')


async def send_cat(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    first_name = update.effective_user.first_name or 'друг'
    result = await get_cat()
    if result is None:
        await context.bot.send_message(
            chat_id=chat_id, text='Не удалось получить котика 😿. Попробуй ещё раз')
        return
    cat_url, breed = result
    try:
        await context.bot.send_photo(
            chat_id=chat_id, photo=cat_url,
            caption=f'{first_name}, держи котика! 🐱\nПорода: {breed}')
    except TelegramError as e:
        logger.error('Не удалось отправить фото: %r', e)
        await context.bot.send_message(
            chat_id=chat_id, text='Фото не загрузилось 😿. Попробуй ещё раз')


async def send_rates(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    usd, eur = await asyncio.gather(get_rate('USD'), get_rate('EUR'))
    if usd is None or eur is None:
        await context.bot.send_message(
            chat_id=chat_id, text='Не удалось получить курс валют 😕')
        return
    await context.bot.send_message(
        chat_id=chat_id,
        text=(f'💱 Курс к рублю:\n'
              f'🇺🇸 1 USD = {usd:.2f} ₽\n'
              f'🇪🇺 1 EUR = {eur:.2f} ₽'))


async def error_handler(update: object, context: ContextTypes.DEFAULT_TYPE):
    logger.error('Необработанная ошибка', exc_info=context.error)
    if isinstance(update, Update) and update.effective_chat:
        try:
            await context.bot.send_message(
                chat_id=update.effective_chat.id,
                text='Что-то пошло не так 😕 Попробуй позже')
        except TelegramError:
            pass