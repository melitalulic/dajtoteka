
import sqlite3
import os
import time


PROJECT_ROOT = os.path.abspath(
    os.path.join(os.path.dirname(__file__), "../../../")
)

DATABASE_PATH = os.path.join(PROJECT_ROOT, "devices.db")


class Database:
    def __init__(self, database_path=DATABASE_PATH):
        self.database_path = database_path
        self.create_table()

    def connect(self):
        return sqlite3.connect(self.database_path)

    def create_table(self):
        with self.connect() as connection:
            connection.execute("""
                CREATE TABLE IF NOT EXISTS devices (
                    mac_address TEXT PRIMARY KEY,
                    device_name TEXT NOT NULL,
                    ip_address TEXT NOT NULL,
                    status INTEGER NOT NULL DEFAULT 1
                        CHECK (status IN (0, 1)),
                    last_seen REAL NOT NULL
                )
            """)

    def add_device(self, mac_address, device_name, ip_address):
        with self.connect() as connection:
            connection.execute("""
                INSERT INTO devices
                VALUES (?, ?, ?, 1, ?)
            """, (mac_address, device_name, ip_address, time.time()))

    def update_device(self, mac_address, ip_address):
        with self.connect() as connection:
            connection.execute("""
                UPDATE devices
                SET ip_address = ?,
                    status = 1,
                    last_seen = ?
                WHERE mac_address = ?
            """, (ip_address, time.time(), mac_address))

    def device_exists(self, mac_address):
        with self.connect() as connection:
            cursor = connection.execute("""
                SELECT mac_address
                FROM devices
                WHERE mac_address = ?
            """, (mac_address,))

            return cursor.fetchone() is not None

    def rename_device(self, mac_address, new_name):
        with self.connect() as connection:
            connection.execute("""
                UPDATE devices
                SET device_name = ?
                WHERE mac_address = ?
            """, (new_name, mac_address))

    def set_device_offline(self, timeout=6):
        inactive_time = time.time() - timeout

        with self.connect() as connection:
            connection.execute("""
                UPDATE devices
                SET status = 0
                WHERE last_seen < ?
            """, (inactive_time,))

    def get_devices(self):
        with self.connect() as connection:
            cursor = connection.execute("""
                SELECT mac_address, device_name, ip_address, status
                FROM devices
            """)

            return cursor.fetchall()

    def get_device(self, mac_address):
        with self.connect() as connection:
            cursor = connection.execute("""
                SELECT mac_address, device_name, ip_address, status
                FROM devices
                WHERE mac_address = ?
            """, (mac_address,))

            return cursor.fetchone()
