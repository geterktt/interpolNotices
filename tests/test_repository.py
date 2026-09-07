import sys
import unittest
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "webserver"))
from repository import NoticesRepository


class TestNoticesRepository(unittest.TestCase):

    def setUp(self):
        self.db_file = "test_notices.db"
        self.repo = NoticesRepository(self.db_file)
        self.repo.init_db()

    def tearDown(self):
        if os.path.exists(self.db_file):
            os.remove(self.db_file)

    def test_new_notice_is_not_an_alarm(self):
        notice = {"entity_id": "TEST-001", "name": "ERKUT", "forename": "GUL", "nationalities": ["TR"]}
        is_alarm = self.repo.save_or_update(notice)
        self.assertFalse(is_alarm)

    def test_unchanged_notice_is_not_an_alarm(self):
        notice = {"entity_id": "TEST-002", "name": "ERKUT", "forename": "GUL", "nationalities": ["TR"]}
        self.repo.save_or_update(notice)
        is_alarm_second = self.repo.save_or_update(notice)
        self.assertFalse(is_alarm_second)

    def test_changed_notice_is_an_alarm(self):
        notice = {"entity_id": "TEST-003", "name": "ERKUT", "forename": "GUL", "nationalities": ["TR"]}
        self.repo.save_or_update(notice)
        notice["name"] = "CHANGED"
        is_alarm = self.repo.save_or_update(notice)
        self.assertTrue(is_alarm)

    def test_changed_notice_updated_data(self):
        notice = {"entity_id": "TEST-004", "name": "ERKUT", "forename": "GUL", "nationalities": ["TR"]}
        self.repo.save_or_update(notice)

        notice["name"] = "UPDATED"
        self.repo.save_or_update(notice)

        all_notices = self.repo.get_all_notices()
        stored = [n for n in all_notices if n["entity_id"] == "TEST-004"][0]
        self.assertEqual(stored["name"], "UPDATED")
        self.assertEqual(stored["is_alarm"], 1)


if __name__ == "__main__":
    unittest.main()