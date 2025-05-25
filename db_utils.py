import sqlite3
import threading
import logging
from typing import Optional, List, Tuple

logger = logging.getLogger(__name__)

class Database:
    _instance = None
    _lock = threading.Lock()

    def __new__(cls, db_path: str = 'livejobsbot.db'):
        # Singleton pattern to ensure single DB connection across threads
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = super(Database, cls).__new__(cls)
                    cls._instance._init(db_path)
        return cls._instance

    def _init(self, db_path: str):
        try:
            self.conn = sqlite3.connect(db_path, check_same_thread=False)
            self.conn.execute('PRAGMA foreign_keys = ON')
            self.conn.commit()
            self.cursor = self.conn.cursor()
            logger.info(f"Connected to SQLite DB at {db_path}")
        except sqlite3.Error as e:
            logger.error(f"Error connecting to DB: {e}")
            raise

        self._create_tables()

    def _create_tables(self):
        try:
            self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                user_id INTEGER PRIMARY KEY,
                first_name TEXT NOT NULL,
                form_submitted BOOLEAN DEFAULT 0,
                joined_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
            ''')
            self.conn.commit()
            logger.info("Users table ensured in DB.")
        except sqlite3.Error as e:
            logger.error(f"Error creating tables: {e}")
            raise

    def add_user(self, user_id: int, first_name: str, form_submitted: bool = False) -> bool:
        try:
            self.cursor.execute('''
                INSERT OR IGNORE INTO users (user_id, first_name, form_submitted)
                VALUES (?, ?, ?)
            ''', (user_id, first_name, int(form_submitted)))
            self.conn.commit()
            logger.info(f"Added user {first_name} ({user_id}) to DB.")
            return True
        except sqlite3.Error as e:
            logger.error(f"Error adding user {user_id}: {e}")
            return False

    def update_form_status(self, user_id: int, submitted: bool) -> bool:
        try:
            self.cursor.execute('''
                UPDATE users SET form_submitted = ?
                WHERE user_id = ?
            ''', (int(submitted), user_id))
            self.conn.commit()
            logger.info(f"Updated form status for user_id {user_id} to {submitted}.")
            return True
        except sqlite3.Error as e:
            logger.error(f"Error updating form status for user {user_id}: {e}")
            return False

    def get_user(self, user_id: int) -> Optional[Tuple[int, str, bool, str]]:
        try:
            self.cursor.execute('''
                SELECT user_id, first_name, form_submitted, joined_at
                FROM users WHERE user_id = ?
            ''', (user_id,))
            user = self.cursor.fetchone()
            return user
        except sqlite3.Error as e:
            logger.error(f"Error fetching user {user_id}: {e}")
            return None

    def list_users(self, form_submitted: Optional[bool] = None) -> List[Tuple[int, str, bool, str]]:
        try:
            if form_submitted is None:
                self.cursor.execute('SELECT * FROM users')
            else:
                self.cursor.execute('SELECT * FROM users WHERE form_submitted = ?', (int(form_submitted),))
            users = self.cursor.fetchall()
            return users
        except sqlite3.Error as e:
            logger.error(f"Error listing users: {e}")
            return []

    def close(self):
        try:
            self.conn.close()
            logger.info("Database connection closed.")
        except sqlite3.Error as e:
            logger.error(f"Error closing DB connection: {e}")
