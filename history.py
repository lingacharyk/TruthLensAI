import sqlite3
from datetime import datetime


DB_NAME = "history.db"


# ==================================================
# INITIALIZE HISTORY DATABASE
# ==================================================

def initialize_history_database():

    connection = sqlite3.connect(DB_NAME)

    cursor = connection.cursor()

    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS analysis_history (

            id INTEGER PRIMARY KEY AUTOINCREMENT,

            username TEXT NOT NULL,

            filename TEXT NOT NULL,

            sha256 TEXT,

            ai_percentage REAL,

            real_percentage REAL,

            result TEXT,

            analyzed_at TEXT

        )
        """
    )

    connection.commit()

    connection.close()


# ==================================================
# SAVE ANALYSIS
# ==================================================

def save_analysis(
    username,
    filename,
    sha256,
    ai_percentage,
    real_percentage,
    result
):

    connection = sqlite3.connect(DB_NAME)

    cursor = connection.cursor()

    analyzed_at = datetime.now().strftime(
        "%d %b %Y, %I:%M %p"
    )

    cursor.execute(
        """
        INSERT INTO analysis_history
        (
            username,
            filename,
            sha256,
            ai_percentage,
            real_percentage,
            result,
            analyzed_at
        )

        VALUES (?, ?, ?, ?, ?, ?, ?)
        """,
        (
            username,
            filename,
            sha256,
            ai_percentage,
            real_percentage,
            result,
            analyzed_at
        )
    )

    connection.commit()

    connection.close()


# ==================================================
# GET USER HISTORY
# ==================================================

def get_analysis_history(username):

    connection = sqlite3.connect(DB_NAME)

    cursor = connection.cursor()

    cursor.execute(
        """
        SELECT
            id,
            filename,
            sha256,
            ai_percentage,
            real_percentage,
            result,
            analyzed_at

        FROM analysis_history

        WHERE username = ?

        ORDER BY id DESC
        """,
        (username,)
    )

    records = cursor.fetchall()

    connection.close()

    return records


# ==================================================
# GET HISTORY STATISTICS
# ==================================================

def get_history_statistics(username):

    connection = sqlite3.connect(DB_NAME)

    cursor = connection.cursor()

    cursor.execute(
        """
        SELECT COUNT(*)
        FROM analysis_history
        WHERE username = ?
        """,
        (username,)
    )

    total = cursor.fetchone()[0]

    cursor.execute(
        """
        SELECT COUNT(*)
        FROM analysis_history
        WHERE username = ?
        AND result LIKE '%AI-GENERATED%'
        """,
        (username,)
    )

    ai_count = cursor.fetchone()[0]

    cursor.execute(
        """
        SELECT COUNT(*)
        FROM analysis_history
        WHERE username = ?
        AND result LIKE '%AUTHENTIC%'
        """,
        (username,)
    )

    authentic_count = cursor.fetchone()[0]

    cursor.execute(
        """
        SELECT COUNT(*)
        FROM analysis_history
        WHERE username = ?
        AND result LIKE '%INCONCLUSIVE%'
        """,
        (username,)
    )

    inconclusive_count = cursor.fetchone()[0]

    connection.close()

    return {
        "total": total,
        "ai": ai_count,
        "authentic": authentic_count,
        "inconclusive": inconclusive_count
    }