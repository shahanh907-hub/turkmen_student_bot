from aiogram import Router, F
from aiogram.types import Message, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.filters import Command

import database as db

router = Router()

@router.message(Command('новости'))
@router.message(F.text == "📢 Новости")
async def show_news(message: Message):
    announcements = db.get_approved_university_announcements()
    if not announcements:
        await message.answer(
            "📰 Проверенных новостей вузов пока нет. "
            "Не полагайся на слухи — проверь информацию на официальном сайте своего вуза."
        )
    for announcement in announcements:
        await message.answer(
            f"🎓 {announcement['university']}\n"
            f"📌 {announcement['title']}\n"
            f"{announcement['details']}",
            reply_markup=InlineKeyboardMarkup(inline_keyboard=[[
                InlineKeyboardButton(
                    text="🔗 Открыть источник",
                    url=announcement["source_url"],
                )
            ]]),
        )

    channel_keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="📢 Перейти в канал", url="https://t.me/TurkmenStudentHub")]
    ])
    await message.answer(
        "👉 Подпишись на канал сообщества",
        reply_markup=channel_keyboard,
    )