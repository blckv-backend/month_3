#QUESTIONS
#USERS
#RESULTS

#USERS
CREATE_USERS_TABLE = """
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        telegram_id INTEGER NOT NULL UNIQUE,
        username TEXT
    )
"""
#QUESTIONS
CREATE_QUESTIONS_TABLE = """
    CREATE TABLE IF NOT EXISTS questions(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        questions_text TEXT NOT NULL,
        correct_answers TEXT NOT NULL
    )
"""
#RESULTS
CREATE_RESULTS_TABLE = """
CREATE TABLE IF NOT EXISTS results(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    question_id INTEGER NOT NULL,
    is_correct BOOLEAN NOT NULL DEFAULT 0,

    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (question_id) REFERENCES questions(id) ON DELETE CASCADE
    )
"""
#--USERS--
GET_USER_BY_TG_ID = "SELECT * FROM users WHERE telegram_id = ?"

INSERT_USER = 'INSERT INTO users (telegram_id, username) VALUES (?, ?)'

UPDATE_USER_USERNAME = 'UPDATE users SET username = ? WHERE telegram_id = ?'

DELETE_USER = 'DELETE FROM users WHERE telegram_id = ?'

#--QUESTIONS
GET_ALL_QUESTIONS = """
    SELECT id,
        questions_text AS question_text,
        correct_answers AS correct_answer
    FROM questions
"""

GET_QUESTION_BY_ID = """
    SELECT id,
        questions_text AS question_text,
        correct_answers AS correct_answer
    FROM questions
    WHERE id = ?
"""

INSERT_QUESTIONS = "INSERT INTO questions (questions_text, correct_answers) VALUES (?, ?)"

INSERT_RESULT = "INSERT INTO results (user_id, question_id, is_correct) VALUES(?, ?, ?)"

GET_SCORE_BY_USER_ID = """
    SELECT COUNT(*) AS total,
        SUM(is_correct) AS correct
        FROM results
        WHERE user_id = ?
"""

GET_HISTORY = """
    SELECT q.questions_text AS question_text, r.is_correct
    FROM results AS r
    INNER JOIN users AS u
        ON u.id = r.user_id
    INNER JOIN questions AS q
        ON q.id = r.question_id
    WHERE u.telegram_id = ?
    ORDER BY r.id DESC
    LIMIT 5
"""

GET_HARDEST_QUESTION = """
    SELECT q.questions_text AS question_text,
        COUNT(r.id) AS total,
        SUM(r.is_correct) AS correct
    FROM results AS r
    INNER JOIN questions AS q
        ON q.id = r.question_id
    GROUP BY q.id
    ORDER BY correct ASC, total DESC
    LIMIT 1
"""

GET_TOP_USERS = """
    SELECT u.username,
        COUNT(r.id) AS total,
        SUM(r.is_correct) AS correct
    FROM results AS r
    INNER JOIN users AS u
        ON u.id = r.user_id
    GROUP BY u.id
    ORDER BY correct DESC, total ASC
    LIMIT 3
"""