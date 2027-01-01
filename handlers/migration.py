from aiogram import F, Router
from aiogram.types import (
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    KeyboardButton,
    Message,
    ReplyKeyboardMarkup,
)

router = Router()

MIGRATION_MENU = "🛂 Виза и документы"
MIGRATION_KEYBOARD = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="🛂 Виза и срок пребывания")],
        [KeyboardButton(text="🪪 Миграционный учет")],
        [KeyboardButton(text="💼 Работа и документы")],
        [KeyboardButton(text="🌐 Официальные источники")],
        [KeyboardButton(text="🔙 Назад")],
    ],
    resize_keyboard=True,
)


@router.message(F.text == MIGRATION_MENU)
async def migration_menu(message: Message):
    if message.chat.type != "private":
        return

    await message.answer(
        "🛂 ВИЗА И ДОКУМЕНТЫ\n\n"
        "Выбери тему. Требования зависят от цели въезда, твоего статуса "
        "и документов — сверяй важные решения с официальными источниками.",
        reply_markup=MIGRATION_KEYBOARD,
    )


@router.message(F.text == "🛂 Виза и срок пребывания")
async def visa_information(message: Message):
    if message.chat.type != "private":
        return

    await message.answer(
        "🛂 ВИЗА И СРОК ПРЕБЫВАНИЯ\n\n"
        "Правила могут отличаться в зависимости от основания въезда и твоего "
        "текущего статуса. Не ориентируйся на сроки из чужих историй.\n\n"
        "Перед обращением проверь свои документы и уточни порядок продления "
        "в подразделении по вопросам миграции МВД. Если ты учишься — также "
        "обратись в международный отдел своего вуза; если работаешь — уточни "
        "у работодателя, какие документы оформляются именно в твоём случае.\n\n"
        "Не отправляй боту номер паспорта, фото документов или другие личные данные.",
        reply_markup=MIGRATION_KEYBOARD,
    )


@router.message(F.text == "🪪 Миграционный учет")
async def registration_information(message: Message):
    if message.chat.type != "private":
        return

    await message.answer(
        "🪪 МИГРАЦИОННЫЙ УЧЕТ\n\n"
        "Порядок зависит от обстоятельств въезда и принимающей стороны. "
        "Уточни у хозяина жилья, общежития, работодателя или вуза, кто помогает "
        "с оформлением и как получить подтверждение подачи документов.\n\n"
        "Если меняешь адрес или статус, заранее проверь дальнейшие действия "
        "у принимающей стороны и в подразделении по вопросам миграции МВД. "
        "Не полагайся на универсальный срок из чата — он может не подходить "
        "к твоей ситуации.",
        reply_markup=MIGRATION_KEYBOARD,
    )


@router.message(F.text == "💼 Работа и документы")
async def work_information(message: Message):
    if message.chat.type != "private":
        return

    await message.answer(
        "💼 РАБОТА И ДОКУМЕНТЫ\n\n"
        "До начала работы уточни, разрешает ли твой текущий статус работать "
        "и какие документы нужны именно тебе. Проверь условия у работодателя "
        "и сверяй требования с официальной информацией МВД.\n\n"
        "Не передавай работодателю оригинал паспорта, коды подтверждения "
        "или деньги за обещание «гарантированно оформить» документы.",
        reply_markup=MIGRATION_KEYBOARD,
    )


@router.message(F.text == "🌐 Официальные источники")
async def official_sources(message: Message):
    if message.chat.type != "private":
        return

    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="МВД России",
                    url="https://xn--b1aew.xn--p1ai/",
                )
            ],
            [
                InlineKeyboardButton(
                    text="Госуслуги для иностранных граждан",
                    url="https://www.gosuslugi.ru/foreign-citizens",
                )
            ],
        ]
    )
    await message.answer(
        "🌐 Официальные источники\n\n"
        "Проверяй требования на официальных сайтах. За разъяснением по своей "
        "ситуации обращайся в подразделение по вопросам миграции МВД, а также "
        "в международный отдел вуза или к работодателю, если это относится к тебе.",
        reply_markup=keyboard,
    )
