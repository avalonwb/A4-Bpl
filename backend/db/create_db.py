import os
import sqlite3

from backend.utils.env_value import SQL_DB_PATH

def init_db():
  """初始化聊天历史表"""
  db_dir = os.path.dirname(SQL_DB_PATH)
  if db_dir and not os.path.exists(db_dir):
    os.makedirs(db_dir, exist_ok=True)

  with sqlite3.connect(SQL_DB_PATH) as conn:
    conn.execute("""
            CREATE TABLE IF NOT EXISTS chat_messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id TEXT NOT NULL,
                role TEXT NOT NULL,
                content TEXT NOT NULL,
                created_at TEXT NOT NULL
            )""")
    conn.commit()

if __name__ == '__main__':
  init_db()
