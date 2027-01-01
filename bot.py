import asyncio
import logging
from contextlib import suppress
from aiogram import Bot, Dispatcher
from aiogram.fsm.storage.memory import MemoryStorage

import config
import database as db
from handlers import all_routers
from handlers.reminders import reminder_worker
from i18n import (
    localize_outgoing,
    normalize_incoming,
    remember_callback_language,
)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s: %(message)s",
)
logger = logging.getLogger(__name__)

bot = None
dp = Dispatcher(storage=MemoryStorage())

for router in all_routers:
    dp.include_router(router)

@dp.error()
async def handle_error(event):
    logger.exception("Необработанная ошибка бота", exc_info=event.exception)

async def main():
    if not config.BOT_TOKEN:
        raise ValueError("Нет BOT_TOKEN. Добавь его в переменные окружения или в файл .env")

    global bot
    bot = Bot(token=config.BOT_TOKEN)
    bot.session.middleware.register(localize_outgoing)
    dp.message.outer_middleware.register(normalize_incoming)
    dp.callback_query.outer_middleware.register(remember_callback_language)
    db.init_db()
    reminder_task = asyncio.create_task(reminder_worker(bot))
    try:
        await dp.start_polling(bot)
    finally:
        reminder_task.cancel()
        with suppress(asyncio.CancelledError):
            await reminder_task

if __name__ == '__main__':
    asyncio.run(main())