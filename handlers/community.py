import datetime
import logging
from zoneinfo import ZoneInfo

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

router = Router()
logger = logging.getLogger(__name__)
PERM_TIMEZONE = ZoneInfo("Asia/Yekaterinburg")

COMMUNITY_MENU = "🌆 Город и встречи"
COMMUNITY_KEYBOARD = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="📅 Ближайшие события")],
        [KeyboardButton(text="➕ Предложить событие")],
        [KeyboardButton(text="📇 Контакты сообщества")],
        [KeyboardButton(text="➕ Предложить контакт")],
        [KeyboardButton(text="⚠️ Сообщить об устаревшем")],
        [KeyboardButton(text="🔙 Назад")],
    ],
    resize_keyboard=True,
)


class CommunityStates(StatesGroup):
    event_title = State()
    event_details = State()
    contact_suggestion = State()
    contact_report = State()


def moderation_keyboard(post_id: int) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[[
            InlineKeyboardButton(
                text="✅ Одобрить",
                callback_data=f"community:approve:{post_id}",
            ),
            InlineKeyboardButton(
                text="❌ Отклонить",
                callback_data=f"community:reject:{post_id}",
            ),
        ]]
    )


async def notify_admins(bot, text: str, reply_markup=None):
    if not config.ADMIN_IDS:
        logger.warning("Сообщение для модерации сохранено, но ADMIN_IDS не настроен")
        return False

    for admin_id in config.ADMIN_IDS:
        try:
            await bot.send_message(
                admin_id,
                text,
                reply_markup=reply_markup,
            )
        except TelegramAPIError:
            logger.exception("Не удалось отправить уведомление модератору %s", admin_id)
    return True


@router.message(F.text == COMMUNITY_MENU)
async def community_menu(message: Message, state: FSMContext):
    if message.chat.type != "private":
        return
    await state.clear()
    await message.answer(
        "🌆 ГОРОД И ВСТРЕЧИ\n\n"
        "События и новые контакты появляются в каталоге только после проверки. "
        "Если заметил устаревшую информацию — сообщи нам.",
        reply_markup=COMMUNITY_KEYBOARD,
    )


@router.message(F.text == "📅 Ближайшие события")
async def list_events(message: Message):
    if message.chat.type != "private":
        return
    posts = db.get_approved_community_posts("event")
    if not posts:
        await message.answer("📅 Пока нет проверенных событий.", reply_markup=COMMUNITY_KEYBOARD)
        return
    for post in posts:
        event_date = post["event_date"]
        when = (
            datetime.datetime.fromisoformat(event_date).astimezone(PERM_TIMEZONE)
            .strftime("%d.%m.%Y %H:%M")
            if event_date else "время уточняется"
        )
        await message.answer(
            f"📅 {post['title']}\n"
            f"🕒 {when}\n"
            f"{post['details']}\n"
            f"📞 {post['contact']}",
            reply_markup=COMMUNITY_KEYBOARD if post == posts[-1] else None,
        )


@router.message(F.text == "➕ Предложить событие")
async def start_event_submission(message: Message, state: FSMContext):
    if message.chat.type != "private":
        return
    await state.set_state(CommunityStates.event_title)
    await message.answer(
        "Напиши название события. Для отмены отправь /cancel.",
        reply_markup=ReplyKeyboardMarkup(
            keyboard=[[KeyboardButton(text="❌ Отмена")]],
            resize_keyboard=True,
        ),
    )


@router.message(CommunityStates.event_title)
async def receive_event_title(message: Message, state: FSMContext):
    if not message.from_user or not message.text:
        return
    if message.text in {"❌ Отмена", "/cancel"}:
        await state.clear()
        await message.answer("Публикация отменена.", reply_markup=COMMUNITY_KEYBOARD)
        return
    title = message.text.strip()
    if not title or len(title) > 100:
        await message.answer("Название должно быть от 1 до 100 символов.")
        return
    await state.update_data(event_title=title)
    await state.set_state(CommunityStates.event_details)
    await message.answer(
        "Теперь отправь дату и время по Перми в формате ДД.ММ.ГГГГ ЧЧ:ММ, "
        "затем с новой строки — адрес, описание и контакт для связи."
    )


@router.message(CommunityStates.event_details)
async def receive_event_details(message: Message, state: FSMContext):
    if not message.from_user or not message.text:
        return
    if message.text in {"❌ Отмена", "/cancel"}:
        await state.clear()
        await message.answer("Публикация отменена.", reply_markup=COMMUNITY_KEYBOARD)
        return

    lines = message.text.strip().splitlines()
    try:
        event_date = datetime.datetime.strptime(
            lines[0].strip(), "%d.%m.%Y %H:%M"
        ).replace(tzinfo=PERM_TIMEZONE)
    except (ValueError, IndexError):
        await message.answer("Не понял дату. Используй формат ДД.ММ.ГГГГ ЧЧ:ММ.")
        return
    if event_date <= datetime.datetime.now(PERM_TIMEZONE):
        await message.answer("Укажи будущую дату события.")
        return
    details = "\n".join(lines[1:]).strip()
    if not details:
        await message.answer("Добавь адрес или краткое описание события.")
        return
    if len(details) > 2500:
        await message.answer("Сократи описание до 2500 символов.")
        return

    data = await state.get_data()
    username = message.from_user.username
    contact = f"@{username}" if username else "контакт указан в описании"
    post_id = db.add_community_post(
        "event",
        data["event_title"],
        details,
        event_date.isoformat(timespec="minutes"),
        contact,
        message.from_user.id,
    )
    await state.clear()
    await message.answer(
        "✅ Событие отправлено на проверку. Оно появится в афише после одобрения.",
        reply_markup=COMMUNITY_KEYBOARD,
    )
    await notify_admins(
        message.bot,
        f"Новое событие #{post_id}\n"
        f"{data['event_title']}\n"
        f"{event_date:%d.%m.%Y %H:%M}\n"
        f"{details}\nКонтакт: {contact}",
        moderation_keyboard(post_id),
    )


@router.message(F.text == "📇 Контакты сообщества")
async def list_community_contacts(message: Message):
    if message.chat.type != "private":
        return
    contacts = db.get_approved_community_posts("contact")
    if not contacts:
        await message.answer(
            "📇 Пока нет проверенных контактов сообщества.",
            reply_markup=COMMUNITY_KEYBOARD,
        )
        return
    for contact in contacts:
        verified_at = contact["reviewed_at"]
        verified_date = verified_at[:10] if verified_at else "не указана"
        await message.answer(
            f"📇 {contact['title']}\n"
            f"{contact['details']}\n"
            f"📞 {contact['contact']}\n"
            f"🔎 Проверено: {verified_date}",
            reply_markup=COMMUNITY_KEYBOARD if contact == contacts[-1] else None,
        )


@router.message(F.text == "➕ Предложить контакт")
async def start_contact_suggestion(message: Message, state: FSMContext):
    if message.chat.type != "private":
        return
    await state.set_state(CommunityStates.contact_suggestion)
    await message.answer(
        "Отправь одним сообщением название места/организации, чем оно полезно "
        "и его адрес или ссылку. Не присылай чужие личные данные. Для отмены — /cancel.",
        reply_markup=ReplyKeyboardMarkup(
            keyboard=[[KeyboardButton(text="❌ Отмена")]],
            resize_keyboard=True,
        ),
    )


@router.message(CommunityStates.contact_suggestion)
async def receive_contact_suggestion(message: Message, state: FSMContext):
    if not message.from_user or not message.text:
        return
    if message.text in {"❌ Отмена", "/cancel"}:
        await state.clear()
        await message.answer("Предложение отменено.", reply_markup=COMMUNITY_KEYBOARD)
        return
    details = message.text.strip()
    if len(details) < 5 or len(details) > 2500:
        await message.answer("Сообщение должно быть от 5 до 2500 символов.")
        return
    title = details.splitlines()[0][:100]
    username = message.from_user.username
    contact = f"@{username}" if username else "контакт указан в предложении"
    post_id = db.add_community_post(
        "contact", title, details, None, contact, message.from_user.id
    )
    await state.clear()
    await message.answer(
        "✅ Контакт отправлен на проверку и появится в каталоге после одобрения.",
        reply_markup=COMMUNITY_KEYBOARD,
    )
    await notify_admins(
        message.bot,
        f"Новое предложение контакта #{post_id}\n{details}\nАвтор: {contact}",
        moderation_keyboard(post_id),
    )


@router.message(F.text == "⚠️ Сообщить об устаревшем")
async def start_contact_report(message: Message, state: FSMContext):
    if message.chat.type != "private":
        return
    await state.set_state(CommunityStates.contact_report)
    await message.answer(
        "Напиши название контакта и что именно устарело. Не отправляй личные "
        "документы или данные. Для отмены — /cancel.",
        reply_markup=ReplyKeyboardMarkup(
            keyboard=[[KeyboardButton(text="❌ Отмена")]],
            resize_keyboard=True,
        ),
    )


@router.callback_query(F.data == "community:report-contact")
async def start_contact_report_from_directory(
    callback: CallbackQuery,
    state: FSMContext,
):
    if not callback.message or callback.message.chat.type != "private":
        await callback.answer()
        return
    await state.set_state(CommunityStates.contact_report)
    await callback.message.answer(
        "Напиши название контакта и что именно устарело. Не отправляй личные "
        "документы или данные. Для отмены — /cancel.",
        reply_markup=ReplyKeyboardMarkup(
            keyboard=[[KeyboardButton(text="❌ Отмена")]],
            resize_keyboard=True,
        ),
    )
    await callback.answer()


@router.message(CommunityStates.contact_report)
async def receive_contact_report(message: Message, state: FSMContext):
    if not message.from_user or not message.text:
        return
    if message.text in {"❌ Отмена", "/cancel"}:
        await state.clear()
        await message.answer("Сообщение отменено.", reply_markup=COMMUNITY_KEYBOARD)
        return
    details = message.text.strip()
    if len(details) < 5 or len(details) > 1500:
        await message.answer("Опиши проблему от 5 до 1500 символов.")
        return
    contact_name = details.splitlines()[0][:100]
    report_id = db.add_contact_report(
        contact_name,
        details,
        message.from_user.id,
    )
    await state.clear()
    await message.answer(
        "Спасибо! Сообщение сохранено и отправлено на проверку.",
        reply_markup=COMMUNITY_KEYBOARD,
    )
    await notify_admins(
        message.bot,
        f"Сообщение об устаревшем контакте #{report_id}\n{details}",
        InlineKeyboardMarkup(inline_keyboard=[[
            InlineKeyboardButton(
                text="✅ Отметить просмотренным",
                callback_data=f"contact-report:review:{report_id}",
            )
        ]]),
    )


@router.message(Command("moderate"))
async def show_moderation_queue(message: Message):
    if not message.from_user or message.from_user.id not in config.ADMIN_IDS:
        return
    posts = db.get_pending_community_posts()
    reports = db.get_pending_contact_reports()
    university_announcements = db.get_pending_university_announcements()
    if not posts and not reports and not university_announcements:
        await message.answer("Очередь модерации пуста.")
        return
    for post in posts:
        event_date = post["event_date"] or "—"
        kind_label = "событие" if post["kind"] == "event" else "контакт"
        await message.answer(
            f"На проверку: {kind_label} #{post['id']}\n"
            f"{post['title']}\n{event_date}\n{post['details']}\n"
            f"Контакт: {post['contact']}",
            reply_markup=moderation_keyboard(post["id"]),
        )
    for announcement in university_announcements:
        await message.answer(
            f"На проверку: новость вуза #{announcement['id']}\n"
            f"{announcement['university']}: {announcement['title']}\n"
            f"{announcement['details']}\nИсточник: {announcement['source_url']}",
            reply_markup=InlineKeyboardMarkup(inline_keyboard=[[
                InlineKeyboardButton(
                    text="✅ Одобрить",
                    callback_data=f"university-news:approve:{announcement['id']}",
                ),
                InlineKeyboardButton(
                    text="❌ Отклонить",
                    callback_data=f"university-news:reject:{announcement['id']}",
                ),
            ]]),
        )
    for report in reports:
        await message.answer(
            f"Жалоба на контакт #{report['id']}: {report['contact_name']}\n"
            f"{report['details']}",
            reply_markup=InlineKeyboardMarkup(inline_keyboard=[[
                InlineKeyboardButton(
                    text="✅ Отметить просмотренным",
                    callback_data=f"contact-report:review:{report['id']}",
                )
            ]]),
        )


@router.callback_query(F.data.startswith("community:"))
async def moderate_community_post(callback: CallbackQuery):
    if not callback.from_user or callback.from_user.id not in config.ADMIN_IDS:
        await callback.answer("Недостаточно прав.", show_alert=True)
        return
    if not callback.data:
        await callback.answer()
        return
    _, action, post_id_text = callback.data.split(":", maxsplit=2)
    post_id = int(post_id_text)
    status = {"approve": "approved", "reject": "rejected"}.get(action)
    if status is None:
        await callback.answer("Неизвестное действие.", show_alert=True)
        return
    post = db.get_community_post(post_id)
    if not post or not db.review_community_post(post_id, callback.from_user.id, status):
        await callback.answer("Запись уже обработана или не найдена.", show_alert=True)
        return
    if callback.message:
        await callback.message.edit_reply_markup(reply_markup=None)
    await callback.answer("Одобрено." if status == "approved" else "Отклонено.")
    notice = (
        "✅ Твоё предложение проверено и опубликовано."
        if status == "approved"
        else "Твоё предложение не было опубликовано."
    )
    try:
        await callback.bot.send_message(post["submitted_by"], notice)
    except TelegramAPIError:
        logger.exception(
            "Не удалось сообщить пользователю %s результат модерации поста %s",
            post["submitted_by"],
            post_id,
        )


@router.callback_query(F.data.startswith("contact-report:review:"))
async def mark_contact_report_reviewed(callback: CallbackQuery):
    if not callback.from_user or callback.from_user.id not in config.ADMIN_IDS:
        await callback.answer("Недостаточно прав.", show_alert=True)
        return
    if not callback.data:
        await callback.answer()
        return
    report_id = int(callback.data.rsplit(":", maxsplit=1)[1])
    if not db.review_contact_report(report_id, callback.from_user.id):
        await callback.answer("Сообщение уже просмотрено или не найдено.", show_alert=True)
        return
    if callback.message:
        await callback.message.edit_reply_markup(reply_markup=None)
    await callback.answer("Отмечено.")
