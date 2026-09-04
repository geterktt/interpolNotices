import sqlite3
import json
from datetime import datetime, timezone

class NoticesRepository:
    def __init__(self, db_file):
        self.db_file = db_file

    def connect_db(self):
        connect = sqlite3.connect(self.db_file)
        connect.row_factory = sqlite3.Row
        return connect

    def init_db(self):
        connection = self.connect_db()
        connection.execute("""
            CREATE TABLE IF NOT EXISTS notices (
                entity_id TEXT PRIMARY KEY,
                name TEXT,
                forename TEXT,
                nationality TEXT,
                raw_json TEXT,
                first_seen_at TEXT,
                last_updated_at TEXT,
                is_alarm INTEGER)""")
        connection.commit()
        connection.close()

    def get_existing_notices(self, entity_id):
        connection = self.connect_db()
        row = connection.execute("SELECT * FROM notices WHERE entity_id = ?", (entity_id,)).fetchone()
        connection.close()
        return row

    def save_or_update(self, notice):
        entity_id = notice.get("entity_id")
        raw_json = json.dumps(notice, sort_keys=True)
        now = datetime.now(timezone.utc).isoformat()

        nationalities_list = notice.get("nationalities")
        if nationalities_list:
            nationality = nationalities_list[0]
        else:
            nationality = None

        existing_notice = self.get_existing_notices(entity_id)
        connection = self.connect_db()

        if existing_notice is None:
            is_alarm = 0
            connection.execute("""
                INSERT INTO notices (entity_id, name, forename, nationality, raw_json, first_seen_at, last_updated_at, is_alarm)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",(entity_id, notice.get("name"), notice.get("forename"), nationality, raw_json, now, now, is_alarm))
        elif existing_notice["raw_json"] != raw_json:
            is_alarm = 1
            connection.execute("""
                UPDATE notices SET name = ?, forename = ?, nationality = ?, raw_json = ?, last_updated_at = ?, is_alarm = ? WHERE entity_id = ?""",
                               (notice.get("name"), notice.get("forename"), nationality, raw_json, now, is_alarm, entity_id))
        else:
            is_alarm = 0

        connection.commit()
        connection.close()
        return bool(is_alarm)

    def get_all_notices(self):
        connection = self.connect_db()
        rows = connection.execute("SELECT * FROM notices ORDER BY last_updated_at DESC").fetchall()
        connection.close()
        return [dict(row) for row in rows]