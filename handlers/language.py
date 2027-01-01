from aiogram import F, Router
from aiogram.filters import Command
from aiogram.types import (
    CallbackQuery,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    Message,
)

import database as db

router = Router()
LANGUAGE_BUTTON = "🌐 Язык / Dil"


def language_keyboard():
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="🇷🇺 Русский", callback_data="language:ru"),
                InlineKeyboardButton(text="🇹🇲 Türkmençe", callback_data="language:tk"),
            ]
        ]
    )


@router.message(F.text == LANGUAGE_BUTTON)
@router.message(Command("language"))
async def choose_language(message: Message):
    if message.chat.type != "private" or not message.from_user:
        return
    db.add_user(
        message.from_user.id,
        message.from_user.username,
        message.from_user.first_name or "User",
    )
    await message.answer(
        "Dili saýla / Выбери язык:",
        reply_markup=language_keyboard(),
    )


@router.message(Command("myid"))
async def show_telegram_id(message: Message):
    if message.chat.type != "private" or not message.from_user:
        return
    await message.answer(f"Твой Telegram ID: {message.from_user.id}")


@router.callback_query(F.data.startswith("language:"))
async def save_language(callback: CallbackQuery):
    if not callback.from_user or not callback.message or not callback.data:
        await callback.answer()
        return
    language = callback.data.split(":", maxsplit=1)[1]
    if language not in {"ru", "tk"}:
        await callback.answer("Язык не поддерживается.", show_alert=True)
        return
    user = callback.from_user
    db.add_user(user.id, user.username, user.first_name or "User")
    db.set_user_language(user.id, language)
    await callback.answer()
    from .private import private_keyboard

    if language == "tk":
        await callback.message.answer(
            "✅ Türkmen dili saýlandy. Dili çalyşmak üçin «🌐 Dil» "
            "düwmesine bas ýa-da /language buýrugyny iber.",
            reply_markup=private_keyboard(),
        )
    else:
        await callback.message.answer(
            "✅ Язык изменён на русский. Для смены языка нажми «🌐 Dil» "
            "или отправь /language.",
            reply_markup=private_keyboard(),
        )
