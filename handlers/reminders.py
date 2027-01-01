import asyncio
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

import database as db

router = Router()
logger = logging.getLogger(__name__)
PERM_TIMEZONE = ZoneInfo("Asia/Yekaterinburg")
REMINDER_MENU = "⏰ Напоминания"
REMINDER_KEYBOARD = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="➕ Добавить напоминание")],
        [KeyboardButton(text="📋 Мои напоминания")],
        [KeyboardButton(text="🔙 Назад")],
    ],
    resize_keyboard=True,
)


class ReminderStates(StatesGroup):
    waiting_for_title = State()
    waiting_for_date = State()


@router.message(F.text == REMINDER_MENU)
@router.message(Command("reminders"))
async def reminder_menu(message: Message, state: FSMContext):
    if message.chat.type != "private":
        return
    await state.clear()
    await message.answer(
        "⏰ НАПОМИНАНИЯ\n\n"
        "Напомню за 7 и за 1 день до выбранной тобой даты, в 09:00 по Перми. "
        "Это только напоминание по введённой дате — бот не проверяет миграционные "
        "сроки. Не указывай номера документов или другие личные данные.",
        reply_markup=REMINDER_KEYBOARD,
    )


@router.message(F.text == "➕ Добавить напоминание")
async def start_reminder(message: Message, state: FSMContext):
    if message.chat.type != "private" or not message.from_user:
        return
    if len(db.get_user_reminders(message.from_user.id)) >= 20:
        await message.answer("Можно хранить не больше 20 активных напоминаний.")
        return
    await state.set_state(ReminderStates.waiting_for_title)
    await message.answer(
        "Напиши короткое название напоминания, без паспортных номеров и других "
        "личных данных. Для отмены отправь /cancel.",
        reply_markup=ReplyKeyboardMarkup(
            keyboard=[[KeyboardButton(text="❌ Отмена")]],
            resize_keyboard=True,
        ),
    )


@router.message(ReminderStates.waiting_for_title)
async def receive_reminder_title(message: Message, state: FSMContext):
    if not message.from_user or not message.text:
        return
    if message.text in {"❌ Отмена", "/cancel"}:
        await state.clear()
        await message.answer("Напоминание отменено.", reply_markup=REMINDER_KEYBOARD)
        return
    title = message.text.strip()
    if not title or len(title) > 100:
        await message.answer("Название должно быть от 1 до 100 символов.")
        return
    await state.update_data(reminder_title=title)
    await state.set_state(ReminderStates.waiting_for_date)
    await message.answer(
        "Укажи дату в формате ДД.ММ.ГГГГ. Я напомню за 7 и 1 день до неё, "
        "в 09:00 по Перми."
    )


@router.message(ReminderStates.waiting_for_date)
async def receive_reminder_date(message: Message, state: FSMContext):
    if not message.from_user or not message.text:
        return
    if message.text in {"❌ Отмена", "/cancel"}:
        await state.clear()
        await message.answer("Напоминание отменено.", reply_markup=REMINDER_KEYBOARD)
        return
    try:
        due_date = datetime.datetime.strptime(
            message.text.strip(), "%d.%m.%Y"
        ).date()
    except ValueError:
        await message.answer("Не понял дату. Используй формат ДД.ММ.ГГГГ.")
        return
    today = datetime.datetime.now(PERM_TIMEZONE).date()
    if due_date <= today:
        await message.answer("Укажи будущую дату.")
        return
    if len(db.get_user_reminders(message.from_user.id)) >= 20:
        await state.clear()
        await message.answer(
            "Достигнут лимит в 20 активных напоминаний. Удали одно и попробуй снова.",
            reply_markup=REMINDER_KEYBOARD,
        )
        return
    data = await state.get_data()
    db.add_reminder(
        message.from_user.id,
        data["reminder_title"],
        due_date.isoformat(),
    )
    await state.clear()
    await message.answer(
        f"✅ Напоминание сохранено на {due_date:%d.%m.%Y}.",
        reply_markup=REMINDER_KEYBOARD,
    )


@router.message(F.text == "📋 Мои напоминания")
async def list_reminders(message: Message):
    if message.chat.type != "private" or not message.from_user:
        return
    reminders = db.get_user_reminders(message.from_user.id)
    if not reminders:
        await message.answer("У тебя пока нет напоминаний.", reply_markup=REMINDER_KEYBOARD)
        return
    for reminder in reminders:
        reminder_id, title, due_date = reminder
        keyboard = InlineKeyboardMarkup(inline_keyboard=[[
            InlineKeyboardButton(
                text="🗑 Удалить",
                callback_data=f"reminder:delete:{reminder_id}",
            )
        ]])
        await message.answer(
            f"⏰ {title}\n📅 {due_date}",
            reply_markup=keyboard,
        )
    await message.answer("Меню напоминаний:", reply_markup=REMINDER_KEYBOARD)


@router.callback_query(F.data.startswith("reminder:delete:"))
async def delete_reminder(callback: CallbackQuery):
    if not callback.from_user or not callback.data:
        await callback.answer()
        return
    try:
        reminder_id = int(callback.data.rsplit(":", maxsplit=1)[1])
    except ValueError:
        await callback.answer("Некорректный номер напоминания.", show_alert=True)
        return
    deleted = db.delete_user_reminder(reminder_id, callback.from_user.id)
    if callback.message:
        await callback.message.edit_reply_markup(reply_markup=None)
    await callback.answer("Удалено." if deleted else "Напоминание уже удалено.")


async def reminder_worker(bot):
    while True:
        now = datetime.datetime.now(PERM_TIMEZONE)
        today = now.date().isoformat()
        if now.hour >= 9:
            for reminder in db.get_reminders_due_for_notification(today):
                days_before = reminder["days_before"]
                label = "7 дней" if days_before == 7 else "1 день"
                try:
                    await bot.send_message(
                        reminder["user_id"],
                        f"⏰ Напоминание: «{reminder['title']}» через {label} "
                        f"({reminder['due_date']}).",
                    )
                except TelegramAPIError:
                    logger.exception(
                        "Не удалось отправить напоминание id=%s пользователю %s",
                        reminder["id"],
                        reminder["user_id"],
                    )
                    continue
                db.mark_reminder_sent(reminder["id"], days_before)
        await asyncio.sleep(60)
