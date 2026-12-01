import asyncio
import logging
import random
from urllib.parse import quote

import aiohttp
from telegram import Update

import config

logger = logging.getLogger(__name__)


async def fetch_json(url: str, params=None, headers=None):
    """GET-запрос, возвращает JSON или None при любой ошибке."""
    timeout = aiohttp.ClientTimeout(total=10)
    try:
        async with aiohttp.ClientSession(timeout=timeout) as session:
            async with session.get(url, params=params, headers=headers,
                                   proxy=config.PROXY_URL) as resp:
                if resp.status != 200:
                    logger.warning('API %s вернул статус %s', url, resp.status)
                    return None
                return await resp.json()

    except (aiohttp.ClientError, asyncio.TimeoutError, ValueError) as e:
        logger.error('Ошибка запроса %r: %r', url, e)
        return None


def get_user_info(update: Update):
    chat_id = update.effective_chat.id
    user = update.effective_user
    user_id = user.id
    timestamp = int(update.effective_message.date.timestamp())

    first_name = user.first_name or ''
    last_name = user.last_name or ''
    full_name = f'{first_name} {last_name}'.strip()

    ava_str = quote(f'{user_id}-{first_name}-{timestamp}')
    ava_url = f'https://robohash.org/{ava_str}?set=set4&bgset=bg1&size=400x400'

    return chat_id, first_name, full_name, ava_url, user_id


async def get_weather(lat: float, lon: float) -> str:
    if not config.TOKEN_WEATHER:
        return 'Не задан ключ погоды (TOKEN_WEATHER)'
    params = {'APPID': config.TOKEN_WEATHER, 'lang': 'ru',
              'units': 'metric', 'lat': lat, 'lon': lon}
    data = await fetch_json(config.WEATHER_URL, params=params)
    if data is None:
        return 'Ошибка при получении данных о погоде'
    try:
        city = data.get('name', 'Неизвестное место')
        weather = data['weather'][0]['description']
        temp = data['main']['temp']
        feels_like = data['main']['feels_like']
        wind_speed = data['wind']['speed']
    except (KeyError, IndexError, TypeError) as e:
        logger.error('Неожиданный ответ погоды: %r', e)
        return 'Погода пришла в неожиданном формате 🤔'

    if wind_speed < 5:
        wind_recom = '🌤 Погода хорошая, ветра почти нет'
    elif wind_speed < 10:
        wind_recom = '🌫 На улице ветрено, оденьтесь чуть теплее'
    elif wind_speed < 20:
        wind_recom = '🌬 Ветер очень сильный, будьте осторожны, выходя из дома'
    else:
        wind_recom = '🌪 На улице шторм, на улицу лучше не выходить'
    return (f'Сейчас в {city} {weather}\n'
            f'🌡 Температура: {temp}°C (ощущается как {feels_like}°C)\n'
            f'💨 Ветер: {wind_speed} м/с\n'
            f'{wind_recom}')


async def get_cat() -> tuple[str, str] | None:
    """Возвращает (url фото, название породы) или None."""
    breed_id = random.choice(list(config.CAT_BREEDS))
    data = await fetch_json(
        config.CAT_URL,
        params={'breed_ids': breed_id, 'limit': 1},
        headers={'x-api-key': config.TOKEN_CAT or ''})
    if data is None:
        return None
    try:
        return data[0]['url'], config.CAT_BREEDS[breed_id]
    except (KeyError, IndexError, TypeError) as e:
        logger.error('Неожиданный ответ TheCatAPI: %r', e)
        return None


async def get_rate(base: str, target: str = 'RUB') -> float | None:
    data = await fetch_json(config.RATES_URL.format(base=base))
    if data is None or data.get('result') != 'success':
        return None
    try:
        return data['rates'][target]
    except (KeyError, TypeError) as e:
        logger.error('Нет курса %s: %r', target, e)
        return None

