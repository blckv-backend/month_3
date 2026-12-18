from db.database import get_db
from db.queries import GET_HISTORY, GET_HARDEST_QUESTION, GET_TOP_USERS


def get_history(telegram_id: int):
    conn = get_db()
    rows = conn.execute(GET_HISTORY, (telegram_id, )).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_hardest_question():
    conn = get_db()
    row = conn.execute(GET_HARDEST_QUESTION).fetchone()
    conn.close()
    return dict(row) if row else None


def get_top_users():
    conn = get_db()
    rows = conn.execute(GET_TOP_USERS).fetchall()
    conn.close()
    return [dict(r) for r in rows]