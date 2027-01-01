import logging
from urllib.parse import urlsplit

from aiogram import F, Router
from aiogram.exceptions import TelegramAPIError
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import (
    CallbackQuery,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    KeyboardButton,
    Message,
    ReplyKeyboardMarkup,
)

import config
import database as db
from .community import notify_admins

router = Router()
logger = logging.getLogger(__name__)

UNIVERSITY_MENU = "🎓 Вузы Перми"
UNIVERSITY_KEYBOARD = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="📰 Новости вузов")],
        [KeyboardButton(text="➕ Предложить новость вузу")],
        [KeyboardButton(text="🔙 Назад")],
    ],
    resize_keyboard=True,
)


class UniversityStates(StatesGroup):
    announcement = State()


def valid_source_url(value: str) -> bool:
    parsed = urlsplit(value)
    return (
        len(value) <= 2048
        and parsed.scheme in {"http", "https"}
        and bool(parsed.hostname)
        and parsed.username is None
        and parsed.password is None
    )


@router.message(F.text == UNIVERSITY_MENU)
async def university_menu(message: Message, state: FSMContext):
    if message.chat.type != "private":
        return
    await state.clear()
    await message.answer(
        "🎓 ВУЗЫ ПЕРМИ\n\n"
        "Здесь публикуются новости вузов после проверки источника. "
        "Для важных сроков и решений всегда сверяйся с официальным сайтом своего вуза.",
        reply_markup=UNIVERSITY_KEYBOARD,
    )


@router.message(F.text == "📰 Новости вузов")
async def list_university_news(message: Message):
    if message.chat.type != "private":
        return
    announcements = db.get_approved_university_announcements()
    if not announcements:
        await message.answer(
            "📰 Проверенных новостей вузов пока нет. "
            "Не полагайся на слухи — проверь информацию на официальном сайте своего вуза.",
            reply_markup=UNIVERSITY_KEYBOARD,
        )
        return

    for announcement in announcements:
        reviewed_date = (
            announcement["reviewed_at"][:10]
            if announcement["reviewed_at"] else "не указана"
        )
        await message.answer(
            f"🎓 {announcement['university']}\n"
            f"📌 {announcement['title']}\n"
            f"{announcement['details']}\n"
            f"🔎 Проверено: {reviewed_date}",
            reply_markup=InlineKeyboardMarkup(inline_keyboard=[[
                InlineKeyboardButton(
                    text="🔗 Открыть источник",
                    url=announcement["source_url"],
                )
            ]]),
        )


@router.message(F.text == "➕ Предложить новость вузу")
async def start_university_announcement(message: Message, state: FSMContext):
    if message.chat.type != "private":
        return
    await state.set_state(UniversityStates.announcement)
    await message.answer(
        "Отправь одним сообщением четыре части, каждую с новой строки:\n"
        "1) название вуза\n2) заголовок\n3) краткое описание\n"
        "4) ссылка на официальный источник (http:// или https://).\n\n"
        "Публикация появится только после проверки. Не отправляй личные данные. "
        "Для отмены отправь /cancel.",
        reply_markup=ReplyKeyboardMarkup(
            keyboard=[[KeyboardButton(text="❌ Отмена")]],
            resize_keyboard=True,
        ),
    )


@router.message(UniversityStates.announcement)
async def receive_university_announcement(message: Message, state: FSMContext):
    if not message.from_user or not message.text:
        return
    if message.text in {"❌ Отмена", "/cancel"}:
        await state.clear()
        await message.answer(
            "Предложение отменено.",
            reply_markup=UNIVERSITY_KEYBOARD,
        )
        return

    lines = [line.strip() for line in message.text.splitlines() if line.strip()]
    if len(lines) < 4:
        await message.answer(
            "Нужны вуз, заголовок, описание и ссылка на источник — каждое с новой строки."
        )
        return

    university, title, source_url = lines[0], lines[1], lines[-1]
    details = "\n".join(lines[2:-1]).strip()
    if len(university) > 120 or len(title) > 180:
        await message.answer("Сократи название вуза до 120, а заголовок до 180 символов.")
        return
    if not details or len(details) > 2500:
        await message.answer("Описание должно быть от 1 до 2500 символов.")
        return
    if not valid_source_url(source_url):
        await message.answer(
            "Ссылка должна начинаться с http:// или https:// и вести на источник."
        )
        return

    announcement_id = db.add_university_announcement(
        university,
        title,
        details,
        source_url,
        message.from_user.id,
    )
    await state.clear()
    await message.answer(
        "✅ Новость отправлена модератору. Она появится в разделе вузов после проверки источника.",
        reply_markup=UNIVERSITY_KEYBOARD,
    )
    await notify_admins(
        message.bot,
        f"Новость вуза #{announcement_id}\n"
        f"{university}: {title}\n{details}\nИсточник: {source_url}",
        university_moderation_keyboard(announcement_id),
    )


def university_moderation_keyboard(announcement_id: int) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[[
        InlineKeyboardButton(
            text="✅ Одобрить",
            callback_data=f"university-news:approve:{announcement_id}",
        ),
        InlineKeyboardButton(
            text="❌ Отклонить",
            callback_data=f"university-news:reject:{announcement_id}",
        ),
    ]])


@router.callback_query(F.data.startswith("university-news:"))
async def moderate_university_announcement(callback: CallbackQuery):
    if not callback.from_user or callback.from_user.id not in config.ADMIN_IDS:
        await callback.answer("Недостаточно прав.", show_alert=True)
        return
    if not callback.data:
        await callback.answer()
        return
    try:
        _, action, announcement_id_text = callback.data.split(":", maxsplit=2)
        announcement_id = int(announcement_id_text)
    except ValueError:
        await callback.answer("Некорректная запись.", show_alert=True)
        return

    status = {"approve": "approved", "reject": "rejected"}.get(action)
    announcement = db.get_university_announcement(announcement_id)
    if status is None:
        await callback.answer("Неизвестное действие.", show_alert=True)
        return
    if not announcement or not db.review_university_announcement(
        announcement_id,
        callback.from_user.id,
        status,
    ):
        await callback.answer("Новость уже обработана или не найдена.", show_alert=True)
        return

    if callback.message:
        await callback.message.edit_reply_markup(reply_markup=None)
    await callback.answer("Одобрено." if status == "approved" else "Отклонено.")
    notice = (
        "✅ Новость проверена и опубликована."
        if status == "approved"
        else "Новость не была опубликована."
    )
    try:
        await callback.bot.send_message(announcement["submitted_by"], notice)
    except TelegramAPIError:
        logger.exception(
            "Could not notify user %s about university announcement %s",
            announcement["submitted_by"],
            announcement_id,
        )
