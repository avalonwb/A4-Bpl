import sqlite3
from datetime import datetime

from backend.utils.env_value import SQL_DB_PATH

def insert_user_msg(user_id, question = ''):
  """保存用户消息到数据库"""
  now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

  user_msg_id = ''
  with sqlite3.connect(SQL_DB_PATH) as conn:
    cursor = conn.execute(
      "INSERT INTO chat_messages (user_id, role, content, created_at) VALUES (?, ?, ?, ?)",
      (user_id, 'human', question, now)
    )
    user_msg_id = cursor.lastrowid
    conn.commit()

  return user_msg_id, now

def insert_ai_msg(user_id, content = '', timestamp = ''):
  """保存Ai消息到数据库"""
  if not timestamp:
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

  ai_msg_id = ''
  with sqlite3.connect(SQL_DB_PATH) as conn:
    cursor = conn.execute(
      "INSERT INTO chat_messages (user_id, role, content, created_at) VALUES (?, ?, ?, ?)",
      (user_id, "ai", content, timestamp)
    )
    ai_msg_id = cursor.lastrowid
    conn.commit()

  return ai_msg_id