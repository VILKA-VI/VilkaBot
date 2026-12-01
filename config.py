import os

from dotenv import load_dotenv
from telegram import ReplyKeyboardMarkup

load_dotenv()

PROXY_URL = os.getenv('PROXY_URL') or None
TOKEN = os.getenv('TOKEN')
TOKEN_WEATHER = os.getenv('TOKEN_WEATHER')
TOKEN_CAT = os.getenv('TOKEN_CAT')

# Адреса API (для тестов сюда можно подставить '')
CAT_URL = 'https://api.thecatapi.com/v1/images/search'
RATES_URL = 'https://open.er-api.com/v6/latest/{base}'
WEATHER_URL = 'https://api.openweathermap.org/data/2.5/weather'

CAT_BREEDS = {
    'beng': 'Бенгальская',
    'siam': 'Сиамская',
    'sphy': 'Сфинкс',
    'mcoo': 'Мейн-кун',
    'ragd': 'Регдолл',
    'pers': 'Персидская',
}

MAIN_MENU = ReplyKeyboardMarkup(
    [
        ['Фото котика', 'Сгенери аватар'],
        ['Мой ID', 'Курс валют 💱'],
        ['Погода сегодня'],
    ],
    resize_keyboard=True,
)