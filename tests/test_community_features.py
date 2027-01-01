import datetime
import sqlite3
import tempfile
import unittest
from pathlib import Path

import database as db
from handlers.community import moderation_keyboard
from handlers.universities import valid_source_url
from i18n import normalize_button, translate_text


class CommunityFeatureTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.original_db_path = db.DB_PATH
        db.DB_PATH = str(Path(self.temp_dir.name) / "test.db")
        db.init_db()

    def tearDown(self):
        db.DB_PATH = self.original_db_path
        self.temp_dir.cleanup()

    def test_existing_users_table_is_migrated_with_language_preference(self):
        db.DB_PATH = str(Path(self.temp_dir.name) / "legacy.db")
        connection = sqlite3.connect(db.DB_PATH)
        connection.execute('''
            CREATE TABLE users (
                user_id INTEGER PRIMARY KEY,
                username TEXT,
                first_name TEXT,
                registered_date TEXT
            )
        ''')
        connection.execute(
            "INSERT INTO users VALUES (1, 'student', 'Test', '2026-01-01')"
        )
        connection.commit()
        connection.close()

        db.init_db()

        self.assertEqual(db.get_user_language(1), "ru")
        db.set_user_language(1, "tk")
        self.assertEqual(db.get_user_language(1), "tk")
        with self.assertRaises(ValueError):
            db.set_user_language(1, "unknown")

    def test_community_posts_are_private_until_moderator_approves_them(self):
        event_id = db.add_community_post(
            "event",
            "Türkmen duşuşygy",
            "Perm şäheri",
            "2027-01-20T18:00:00+05:00",
            "@organizer",
            10,
        )
        self.assertEqual(db.get_approved_community_posts("event"), [])
        self.assertTrue(db.review_community_post(event_id, 99, "approved"))
        self.assertFalse(db.review_community_post(event_id, 99, "rejected"))

        events = db.get_approved_community_posts("event")
        self.assertEqual(len(events), 1)
        self.assertEqual(events[0]["title"], "Türkmen duşuşygy")
        self.assertIsNotNone(events[0]["reviewed_at"])

    def test_university_news_requires_a_valid_source_and_moderator_approval(self):
        self.assertTrue(valid_source_url("https://university.example/news"))
        self.assertFalse(valid_source_url("javascript:alert(1)"))
        self.assertFalse(valid_source_url("https:///missing-host"))

        announcement_id = db.add_university_announcement(
            "ПГНИУ",
            "День открытых дверей",
            "Встреча для абитуриентов",
            "https://university.example/news",
            10,
        )
        self.assertEqual(db.get_pending_university_announcements()[0]["id"], announcement_id)
        self.assertEqual(db.get_approved_university_announcements(), [])
        self.assertTrue(db.review_university_announcement(announcement_id, 99, "approved"))
        self.assertFalse(db.review_university_announcement(announcement_id, 99, "rejected"))

        published = db.get_approved_university_announcements()
        self.assertEqual(published[0]["university"], "ПГНИУ")
        self.assertEqual(published[0]["source_url"], "https://university.example/news")
        self.assertIsNotNone(published[0]["reviewed_at"])

    def test_moderation_queue_uses_the_post_id_callback(self):
        keyboard = moderation_keyboard(42)
        self.assertEqual(
            keyboard.inline_keyboard[0][0].callback_data,
            "community:approve:42",
        )

    def test_contact_reports_and_reminder_notifications_are_user_scoped(self):
        report_id = db.add_contact_report("Клиника", "Телефон устарел", 10)
        self.assertEqual(len(db.get_pending_contact_reports()), 1)
        self.assertTrue(db.review_contact_report(report_id, 99))
        self.assertEqual(db.get_pending_contact_reports(), [])

        today = datetime.date(2027, 1, 1)
        due_in_seven = (today + datetime.timedelta(days=7)).isoformat()
        due_in_one = (today + datetime.timedelta(days=1)).isoformat()
        reminder_seven = db.add_reminder(10, "Проверить дату", due_in_seven)
        reminder_one = db.add_reminder(10, "Позвонить", due_in_one)

        notifications = db.get_reminders_due_for_notification(today.isoformat())
        self.assertEqual(
            {(row["id"], row["days_before"]) for row in notifications},
            {(reminder_seven, 7), (reminder_one, 1)},
        )
        self.assertFalse(db.delete_user_reminder(reminder_seven, 11))
        db.mark_reminder_sent(reminder_seven, 7)
        self.assertNotIn(
            reminder_seven,
            {row["id"] for row in db.get_reminders_due_for_notification(today.isoformat())},
        )

    def test_turkmen_reply_keyboard_labels_map_back_to_existing_handlers(self):
        localized = translate_text("🌆 Город и встречи", "tk")
        self.assertEqual(localized, "🌆 Şäher we duşuşyklar")
        self.assertEqual(normalize_button(localized, "tk"), "🌆 Город и встречи")
        universities = translate_text("🎓 Вузы Перми", "tk")
        self.assertEqual(universities, "🎓 Permiň ýokary okuw jaýlary")
        self.assertEqual(normalize_button(universities, "tk"), "🎓 Вузы Перми")
        self.assertEqual(normalize_button("🌐 Dil", "tk"), "🌐 Язык / Dil")
        command_help = translate_text(
            "❌ Как использовать:\n\n"
            "/чс добавить @ник причина - добавить в ЧС\n"
            "/чс список - посмотреть ЧС\n\n"
            "Пример: /чс добавить @badman кинул на 5000 рублей",
            "tk",
        )
        self.assertIn("gara sanawa goşmak", command_help)
        self.assertNotIn("Как использовать", command_help)


if __name__ == "__main__":
    unittest.main()
