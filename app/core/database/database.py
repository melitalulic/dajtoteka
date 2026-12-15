import sqlite3
import time

from pathlib import Path
from contextlib import closing


class Database:

    def __init__(self, database_path):
        self.database_path = Path(database_path)
        self.database_path.parent.mkdir(
            parents=True,
            exist_ok=True
        )
        self.create_table()

    def connect(self):
        return sqlite3.connect(self.database_path)

    def create_table(self):
        with closing(self.connect()) as connection:
            with connection:
                connection.execute("""
                    CREATE TABLE IF NOT EXISTS devices (
                        device_id TEXT PRIMARY KEY NOT NULL,
                        device_name TEXT NOT NULL,
                        custom_name TEXT,
                        last_seen REAL NOT NULL
                    )
                """)

    def add_device(self, device_id, device_name):
        with closing(self.connect()) as connection:
            with connection:
                connection.execute("""
                    INSERT INTO devices (
                        device_id,
                        device_name,
                        last_seen
                    )
                    VALUES (?, ?, ?)
                """, (device_id, device_name, time.time()))

    def update_device(self, device_id, device_name):
        with closing(self.connect()) as connection:
            with connection:
                connection.execute("""
                    UPDATE devices
                    SET device_name = ?,
                        last_seen = ?
                    WHERE device_id = ?
                """, (device_name, time.time(), device_id))

    def device_exists(self, device_id):
        with closing(self.connect()) as connection:
            cursor = connection.execute("""
                SELECT device_id
                FROM devices
                WHERE device_id = ?
            """, (device_id,))

            return cursor.fetchone() is not None

    def rename_device(self, device_id, new_name):
        with closing(self.connect()) as connection:
            with connection:
                connection.execute("""
                    UPDATE devices
                    SET custom_name = ?
                    WHERE device_id = ?
                """, (new_name, device_id))

    def get_devices(self):
        with closing(self.connect()) as connection:
            cursor = connection.execute("""
                SELECT device_id,
                       device_name,
                       custom_name,
                       last_seen
                FROM devices
            """)

            return cursor.fetchall()

    def get_device(self, device_id):
        with closing(self.connect()) as connection:
            cursor = connection.execute("""
                SELECT device_id,
                       device_name,
                       custom_name,
                       last_seen
                FROM devices
                WHERE device_id = ?
            """, (device_id,))

            return cursor.fetchone()

    def delete_device(self, device_id):
        with closing(self.connect()) as connection:
            with connection:
                connection.execute("""
                    DELETE FROM devices
                    WHERE device_id = ?
                """, (device_id,))
