from aiogram import Router
from aiogram.types import KeyboardButton, Message, ReplyKeyboardMarkup
from aiogram.filters import Command

import database as db

router = Router()

def main_keyboard():
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="🚫 ЧС"), KeyboardButton(text="✅ Проверить")],
            [KeyboardButton(text="🚗 Поездки"), KeyboardButton(text="🏠 Жильё")],
            [KeyboardButton(text="💰 Обмен валют"), KeyboardButton(text="📢 Объявления")],
            [KeyboardButton(text="🏢 Организации"), KeyboardButton(text="📢 Канал")],
            [KeyboardButton(text="🌆 Город и встречи"), KeyboardButton(text="⏰ Напоминания")],
            [KeyboardButton(text="🎓 Вузы Перми")],
            [KeyboardButton(text="🛂 Виза и документы")],
            [KeyboardButton(text="💼 Работа и подработка")],
            [KeyboardButton(text="📣 Пригласить друзей")],
            [KeyboardButton(text="🌐 Язык / Dil"), KeyboardButton(text="❓ Вопросы и ответы"), KeyboardButton(text="ℹ️ Помощь")]
        ],
        resize_keyboard=True
    )

@router.message(Command('start'))
async def cmd_start(message: Message):
    if not message.from_user:
        return
    
    user_id = message.from_user.id
    username = message.from_user.username
    first_name = message.from_user.first_name or "User"
    
    db.add_user(user_id, username, first_name)
    
    await message.answer(
        f"👋 Привет, {first_name}!\n\n"
        f"🇹🇲 Я бот-помощник для туркменов в Перми\n\n"
        f"📌 Что я умею:\n"
        f"• 🚫 Добавлять мошенников в ЧС\n"
        f"• ✅ Проверять людей\n"
        f"• 🚗 Искать попутчиков\n"
        f"• 🏠 Находить жильё\n"
        f"• 💰 Безопасный обмен валют\n"
        f"• 📢 Доска объявлений\n"
        f"• 🏢 Давать контакты организаций\n"
        f"• 📢 Канал с новостями\n"
        f"• 🛂 Официальные источники по визе и документам\n"
        f"• 💼 Искать и публиковать подработку\n\n"
        f"• 🌆 Афиша и контакты сообщества\n"
        f"• 🎓 Новости вузов со ссылками на источники\n"
        f"• ⏰ Напоминания о выбранных датах\n\n"
        f"👇 Нажимай на кнопки внизу!",
        reply_markup=main_keyboard()
    )