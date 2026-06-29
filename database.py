import sqlite3
import os
import bcrypt
from datetime import datetime

class Database:
    def __init__(self, db_path="phantom_mdm.db"):
        self.db_path = db_path
        self.init_db()

    def get_connection(self):
        return sqlite3.connect(self.db_path)

    def init_db(self):
        conn = self.get_connection()
        cursor = conn.cursor()

        # Tabela de dispositivos
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS devices (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                serial TEXT UNIQUE,
                brand TEXT,
                model TEXT,
                android_version TEXT,
                security_patch TEXT,
                first_seen DATETIME,
                last_seen DATETIME
            )
        ''')

        # Tabela de ações/logs
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS actions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp DATETIME,
                user TEXT,
                device_serial TEXT,
                action_type TEXT,
                target TEXT,
                command TEXT,
                result TEXT,
                profile_name TEXT
            )
        ''')

        # Tabela de perfis
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS profiles (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                profile_name TEXT UNIQUE,
                json_data TEXT,
                created_at DATETIME,
                updated_at DATETIME
            )
        ''')

        # Tabela de usuários (configurações)
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS settings (
                key TEXT PRIMARY KEY,
                value TEXT
            )
        ''')

        # Criar usuário admin padrão se não existir
        cursor.execute("SELECT value FROM settings WHERE key='admin_password'")
        if not cursor.fetchone():
            hashed = bcrypt.hashpw("1234".encode('utf-8'), bcrypt.gensalt())
            cursor.execute("INSERT INTO settings (key, value) VALUES (?, ?)", ("admin_password", hashed.decode('utf-8')))
            cursor.execute("INSERT INTO settings (key, value) VALUES (?, ?)", ("admin_username", "admin"))

        conn.commit()
        conn.close()

    def log_action(self, user, device_serial, action_type, target, command, result, profile_name=None):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO actions (timestamp, user, device_serial, action_type, target, command, result, profile_name)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ''', (datetime.now(), user, device_serial, action_type, target, command, result, profile_name))
        conn.commit()
        conn.close()

    def update_device(self, serial, brand, model, android_version, security_patch):
        conn = self.get_connection()
        cursor = conn.cursor()
        now = datetime.now()
        cursor.execute("SELECT id FROM devices WHERE serial=?", (serial,))
        if cursor.fetchone():
            cursor.execute('''
                UPDATE devices SET brand=?, model=?, android_version=?, security_patch=?, last_seen=?
                WHERE serial=?
            ''', (brand, model, android_version, security_patch, now, serial))
        else:
            cursor.execute('''
                INSERT INTO devices (serial, brand, model, android_version, security_patch, first_seen, last_seen)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', (serial, brand, model, android_version, security_patch, now, now))
        conn.commit()
        conn.close()
