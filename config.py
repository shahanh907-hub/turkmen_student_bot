import os
from dotenv import load_dotenv

load_dotenv()

BOT_TOKEN = os.getenv('BOT_TOKEN')

admin_ids_value = os.getenv("ADMIN_IDS", "")
try:
    ADMIN_IDS = frozenset(
        int(value.strip())
        for value in admin_ids_value.split(",")
        if value.strip()
    )
except ValueError as exc:
    raise ValueError("ADMIN_IDS должен содержать числовые Telegram ID через запятую") from exc
