import asyncio
import bisect
import html
import os
import re
from datetime import datetime, timezone

from aiogram import Bot, Dispatcher, F
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.filters import Command, CommandObject, CommandStart
from aiogram.types import (
    CallbackQuery,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    KeyboardButton,
    Message,
    ReplyKeyboardMarkup,
)

TOKEN = os.getenv("BOT_TOKEN")

ANCHORS = [
    (2_768_409, datetime(2013, 11, 1)),
    (7_679_610, datetime(2013, 12, 31)),
    (38_015_510, datetime(2014, 3, 1)),
    (101_000_000, datetime(2015, 1, 1)),
    (200_000_000, datetime(2016, 4, 1)),
    (300_000_000, datetime(2016, 11, 1)),
    (500_000_000, datetime(2017, 10, 1)),
    (800_000_000, datetime(2018, 12, 1)),
    (1_000_000_000, datetime(2019, 8, 1)),
    (1_500_000_000, datetime(2020, 8, 1)),
    (2_000_000_000, datetime(2021, 3, 1)),
    (5_000_000_000, datetime(2021, 12, 1)),
    (6_000_000_000, datetime(2022, 10, 1)),
    (7_000_000_000, datetime(2023, 10, 1)),
    (8_000_000_000, datetime(2025, 1, 1)),
]
ANCHOR_IDS = [a[0] for a in ANCHORS]

MONTHS = [
    "січня", "лютого", "березня", "квітня", "травня", "червня",
    "липня", "серпня", "вересня", "жовтня", "листопада", "грудня",
]

dp = Dispatcher()


def estimate_date(uid: int) -> datetime:
    if uid <= ANCHORS[0][0]:
        return ANCHORS[0][1]
    if uid >= ANCHORS[-1][0]:
        return ANCHORS[-1][1]
    i = bisect.bisect_right(ANCHOR_IDS, uid)
    id0, d0 = ANCHORS[i - 1]
    id1, d1 = ANCHORS[i]
    k = (uid - id0) / (id1 - id0)
    return d0 + (d1 - d0) * k


def format_date(dt: datetime) -> str:
    return f"{MONTHS[dt.month - 1]} {dt.year}"


def account_age(dt: datetime) -> tuple[int, int, int]:
    now = datetime.now(timezone.utc).replace(tzinfo=None)
    days = max((now - dt).days, 0)
    return days, days // 365, (days % 365) // 30


def category(uid: int) -> str:
    if uid < 100_000_000:
        return "🏛 Легенда (піонер Telegram)"
    if uid < 500_000_000:
        return "🥇 Ветеран"
    if uid < 2_000_000_000:
        return "🥈 Старожил"
    if uid < 6_000_000_000:
        return "🥉 Звичайний користувач"
    return "🌱 Новачок"


def main_keyboard() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="👤 Мій профіль"), KeyboardButton(text="📅 Дата реєстрації")],
            [KeyboardButton(text="🆔 Мій ID"), KeyboardButton(text="ℹ️ Допомога")],
        ],
        resize_keyboard=True,
    )


def profile_inline() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="🔍 Детальніше про вік", callback_data="age_details")],
            [InlineKeyboardButton(text="🌐 Про Telegram", url="https://telegram.org")],
        ]
    )


HELP_TEXT = (
    "Я показую дані твого акаунта й оцінюю дату реєстрації.\n\n"
    "<b>Команди:</b>\n"
    "/start — початок роботи\n"
    "/help — допомога\n"
    "/check &lt;id&gt; — оцінити дату реєстрації за будь-яким ID\n\n"
    "<b>Кнопки меню:</b>\n"
    "👤 Мій профіль — дані з Telegram\n"
    "📅 Дата реєстрації — приблизна дата та вік акаунта\n"
    "🆔 Мій ID — ID і категорія акаунта\n\n"
    "Можна просто надіслати число-ID без команди.\n"
    "⚠️ Дата рахується за ID, тому вона приблизна."
)


@dp.message(CommandStart())
async def cmd_start(message: Message):
    name = html.escape(message.from_user.first_name or "друже")
    await message.answer(
        f"Привіт, {name}! 👋\nЯ бот «ID-детектив». Обери дію в меню нижче.",
        reply_markup=main_keyboard(),
    )


@dp.message(Command("help"))
@dp.message(F.text == "ℹ️ Допомога")
async def cmd_help(message: Message):
    await message.answer(HELP_TEXT, reply_markup=main_keyboard())


@dp.message(F.text == "👤 Мій профіль")
async def show_profile(message: Message):
    u = message.from_user
    full_name = html.escape(" ".join(filter(None, [u.first_name, u.last_name])))
    username = f"@{html.escape(u.username)}" if u.username else "не вказано"
    premium = "так ⭐" if u.is_premium else "ні"
    text = (
        "<b>👤 Твій профіль</b>\n"
        f"Ім'я: {full_name}\n"
        f"Username: {username}\n"
        f"ID: <code>{u.id}</code>\n"
        f"Мова інтерфейсу: {u.language_code or 'невідомо'}\n"
        f"Telegram Premium: {premium}\n"
        f"Це бот: {'так' if u.is_bot else 'ні'}"
    )
    await message.answer(text, reply_markup=profile_inline())


def date_report(uid: int) -> str:
    dt = estimate_date(uid)
    days, years, months = account_age(dt)
    return (
        f"🆔 ID: <code>{uid}</code>\n"
        f"📅 Орієнтовна реєстрація: <b>{format_date(dt)}</b>\n"
        f"⏳ Вік акаунта: ~{years} р. {months} міс.\n"
        f"⚠️ Це оцінка за ID, похибка може бути кілька місяців."
    )


@dp.message(F.text == "📅 Дата реєстрації")
async def show_date(message: Message):
    await message.answer(date_report(message.from_user.id))


@dp.message(F.text == "🆔 Мій ID")
async def show_id(message: Message):
    uid = message.from_user.id
    await message.answer(f"Твій ID: <code>{uid}</code>\nКатегорія: {category(uid)}")


@dp.message(Command("check"))
async def cmd_check(message: Message, command: CommandObject):
    arg = (command.args or "").strip()
    if not re.fullmatch(r"\d{1,12}", arg) or int(arg) <= 0:
        await message.answer("Формат: <code>/check 123456789</code>\nID має бути додатним числом.")
        returnimport asyncio
import bisect
import html
import os
import re
from datetime import datetime, timezone

from aiogram import Bot, Dispatcher, F
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.filters import Command, CommandObject, CommandStart
from aiogram.types import (
    CallbackQuery,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    KeyboardButton,
    Message,
    ReplyKeyboardMarkup,
)

TOKEN = os.getenv("BOT_TOKEN")

ANCHORS = [
    (2_768_409, datetime(2013, 11, 1)),
    (7_679_610, datetime(2013, 12, 31)),
    (38_015_510, datetime(2014, 3, 1)),
    (101_000_000, datetime(2015, 1, 1)),
    (200_000_000, datetime(2016, 4, 1)),
    (300_000_000, datetime(2016, 11, 1)),
    (500_000_000, datetime(2017, 10, 1)),
    (800_000_000, datetime(2018, 12, 1)),
    (1_000_000_000, datetime(2019, 8, 1)),
    (1_500_000_000, datetime(2020, 8, 1)),
    (2_000_000_000, datetime(2021, 3, 1)),
    (5_000_000_000, datetime(2021, 12, 1)),
    (6_000_000_000, datetime(2022, 10, 1)),
    (7_000_000_000, datetime(2023, 10, 1)),
    (8_000_000_000, datetime(2025, 1, 1)),
]
ANCHOR_IDS = [a[0] for a in ANCHORS]

MONTHS = [
    "січня", "лютого", "березня", "квітня", "травня", "червня",
    "липня", "серпня", "вересня", "жовтня", "листопада", "грудня",
]

dp = Dispatcher()


def estimate_date(uid: int) -> datetime:
    if uid <= ANCHORS[0][0]:
        return ANCHORS[0][1]
    if uid >= ANCHORS[-1][0]:
        return ANCHORS[-1][1]
    i = bisect.bisect_right(ANCHOR_IDS, uid)
    id0, d0 = ANCHORS[i - 1]
    id1, d1 = ANCHORS[i]
    k = (uid - id0) / (id1 - id0)
    return d0 + (d1 - d0) * k


def format_date(dt: datetime) -> str:
    return f"{MONTHS[dt.month - 1]} {dt.year}"


def account_age(dt: datetime) -> tuple[int, int, int]:
    now = datetime.now(timezone.utc).replace(tzinfo=None)
    days = max((now - dt).days, 0)
    return days, days // 365, (days % 365) // 30


def category(uid: int) -> str:
    if uid < 100_000_000:
        return "🏛 Легенда (піонер Telegram)"
    if uid < 500_000_000:
        return "🥇 Ветеран"
    if uid < 2_000_000_000:
        return "🥈 Старожил"
    if uid < 6_000_000_000:
        return "🥉 Звичайний користувач"
    return "🌱 Новачок"


def main_keyboard() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="👤 Мій профіль"), KeyboardButton(text="📅 Дата реєстрації")],
            [KeyboardButton(text="🆔 Мій ID"), KeyboardButton(text="ℹ️ Допомога")],
        ],
        resize_keyboard=True,
    )


def profile_inline() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="🔍 Детальніше про вік", callback_data="age_details")],
            [InlineKeyboardButton(text="🌐 Про Telegram", url="https://telegram.org")],
        ]
    )


HELP_TEXT = (
    "Я показую дані твого акаунта й оцінюю дату реєстрації.\n\n"
    "<b>Команди:</b>\n"
    "/start — початок роботи\n"
    "/help — допомога\n"
    "/check &lt;id&gt; — оцінити дату реєстрації за будь-яким ID\n\n"
    "<b>Кнопки меню:</b>\n"
    "👤 Мій профіль — дані з Telegram\n"
    "📅 Дата реєстрації — приблизна дата та вік акаунта\n"
    "🆔 Мій ID — ID і категорія акаунта\n\n"
    "Можна просто надіслати число-ID без команди.\n"
    "⚠️ Дата рахується за ID, тому вона приблизна."
)


@dp.message(CommandStart())
async def cmd_start(message: Message):
    name = html.escape(message.from_user.first_name or "друже")
    await message.answer(
        f"Привіт, {name}! 👋\nЯ бот «ID-детектив». Обери дію в меню нижче.",
        reply_markup=main_keyboard(),
    )


@dp.message(Command("help"))
@dp.message(F.text == "ℹ️ Допомога")
async def cmd_help(message: Message):
    await message.answer(HELP_TEXT, reply_markup=main_keyboard())


@dp.message(F.text == "👤 Мій профіль")
async def show_profile(message: Message):
    u = message.from_user
    full_name = html.escape(" ".join(filter(None, [u.first_name, u.last_name])))
    username = f"@{html.escape(u.username)}" if u.username else "не вказано"
    premium = "так ⭐" if u.is_premium else "ні"
    text = (
        "<b>👤 Твій профіль</b>\n"
        f"Ім'я: {full_name}\n"
        f"Username: {username}\n"
        f"ID: <code>{u.id}</code>\n"
        f"Мова інтерфейсу: {u.language_code or 'невідомо'}\n"
        f"Telegram Premium: {premium}\n"
        f"Це бот: {'так' if u.is_bot else 'ні'}"
    )
    await message.answer(text, reply_markup=profile_inline())


def date_report(uid: int) -> str:
    dt = estimate_date(uid)
    days, years, months = account_age(dt)
    return (
        f"🆔 ID: <code>{uid}</code>\n"
        f"📅 Орієнтовна реєстрація: <b>{format_date(dt)}</b>\n"
        f"⏳ Вік акаунта: ~{years} р. {months} міс.\n"
        f"⚠️ Це оцінка за ID, похибка може бути кілька місяців."
    )


@dp.message(F.text == "📅 Дата реєстрації")
async def show_date(message: Message):
    await message.answer(date_report(message.from_user.id))


@dp.message(F.text == "🆔 Мій ID")
async def show_id(message: Message):
    uid = message.from_user.id
    await message.answer(f"Твій ID: <code>{uid}</code>\nКатегорія: {category(uid)}")


@dp.message(Command("check"))
async def cmd_check(message: Message, command: CommandObject):
    arg = (command.args or "").strip()
    if not re.fullmatch(r"\d{1,12}", arg) or int(arg) <= 0:
        await message.answer("Формат: <code>/check 123456789</code>\nID має бути додатним числом.")
        return
    uid = int(arg)
    await message.answer(f"{date_report(uid)}\nКатегорія: {category(uid)}")


@dp.message(F.text.regexp(r"^\d{1,12}$"))
async def digits_as_id(message: Message):
    uid = int(message.text)
    if uid <= 0:
        await message.answer("ID має бути більше нуля.")
        return
    await message.answer(f"{date_report(uid)}\nКатегорія: {category(uid)}")


@dp.callback_query(F.data == "age_details")
async def cb_age_details(callback: CallbackQuery):
    uid = callback.from_user.id
    dt = estimate_date(uid)
    days, years, months = account_age(dt)
    await callback.message.answer(
        "<b>🔍 Деталі віку акаунта</b>\n"
        f"Орієнтовна дата: {format_date(dt)}\n"
        f"Приблизно днів в Telegram: {days}\n"
        f"Це ~{years} р. {months} міс.\n"
        f"Категорія: {category(uid)}"
    )
    await callback.answer("Готово!")


@dp.message()
async def fallback(message: Message):
    await message.answer(
        "Не розумію це повідомлення 🤔\n"
        "Скористайся кнопками меню, командою /help або надішли числовий ID.",
        reply_markup=main_keyboard(),
    )


async def main():
    if not TOKEN:
        raise SystemExit("Задай токен: export BOT_TOKEN=...")
    bot = Bot(token=TOKEN, default=DefaultBotProperties(parse_mode=ParseMode.HTML))
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
    uid = int(arg)
    await message.answer(f"{date_report(uid)}\nКатегорія: {category(uid)}")


@dp.message(F.text.regexp(r"^\d{1,12}$"))
async def digits_as_id(message: Message):
    uid = int(message.text)
    if uid <= 0:
        await message.answer("ID має бути більше нуля.")
        return
    await message.answer(f"{date_report(uid)}\nКатегорія: {category(uid)}")


@dp.callback_query(F.data == "age_details")
async def cb_age_details(callback: CallbackQuery):
    uid = callback.from_user.id
    dt = estimate_date(uid)
    days, years, months = account_age(dt)
    await callback.message.answer(
        "<b>🔍 Деталі віку акаунта</b>\n"
        f"Орієнтовна дата: {format_date(dt)}\n"
        f"Приблизно днів в Telegram: {days}\n"
        f"Це ~{years} р. {months} міс.\n"
        f"Категорія: {category(uid)}"
    )
    await callback.answer("Готово!")


@dp.message()
async def fallback(message: Message):
    await message.answer(
        "Не розумію це повідомлення 🤔\n"
        "Скористайся кнопками меню, командою /help або надішли числовий ID.",
        reply_markup=main_keyboard(),
    )


async def main():
    if not TOKEN:
        raise SystemExit("Задай токен: export BOT_TOKEN=...")
    bot = Bot(token=TOKEN, default=DefaultBotProperties(parse_mode=ParseMode.HTML))
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
