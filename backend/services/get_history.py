import sqlite3
from datetime import datetime

from backend.utils.env_value import SQL_DB_PATH


def get_user_messages(user_id: str) -> list[dict]:
  """
  查询指定用户的所有消息，按时间升序排列
  """
  conn = sqlite3.connect(SQL_DB_PATH)
  # 使查询结果可以通过列名访问（如 row["role"]）
  conn.row_factory = sqlite3.Row

  try:
    cursor = conn.cursor()
    sql = """
          SELECT id, user_id, role, content, created_at
          FROM chat_messages
          WHERE user_id = ?
          ORDER BY created_at ASC \
          """
    # 使用参数化查询防止 SQL 注入
    cursor.execute(sql, (user_id,))

    rows = cursor.fetchall()

    # 将 sqlite3.Row 转为普通 dict，并将 created_at 解析为 datetime 对象
    messages = []
    for row in rows:
      msg = dict(row)
      # 使用 "%Y-%m-%d %H:%M:%S" 解析
      msg["created_at"] = datetime.strptime(msg["created_at"], "%Y-%m-%d %H:%M:%S")
      messages.append(msg)

    return messages

  finally:
    conn.close()