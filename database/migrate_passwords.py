"""One-time migration: replace plain-text passwords with bcrypt hashes.

Run it once on a database created by an older version of the app:

    python database/migrate_passwords.py

It adds the password_hash columns when they are missing, hashes every plain
password it finds and empties the plain-text password column of the Employee
table. Running it again is safe: rows that already have a hash are left alone.
"""

import os
import sqlite3

import bcrypt


BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH  = os.path.join(BASE_DIR, "database", "Test_dbbb.db")


def hash_password(password):
    return bcrypt.hashpw(str(password).encode("utf-8"), bcrypt.gensalt()).decode("utf-8")


def table_columns(cursor, table):
    cursor.execute(f"PRAGMA table_info({table})")
    return [row[1] for row in cursor.fetchall()]


def migrate():
    if not os.path.exists(DB_PATH):
        print(f"No database found at {DB_PATH}. Nothing to migrate.")
        return

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    changed = 0

    for table in ("Admin", "Employee"):
        if "password_hash" not in table_columns(cursor, table):
            cursor.execute(f"ALTER TABLE {table} ADD COLUMN password_hash TEXT")

    # Admin: Password_Admin stays as the account id the other tables point to,
    # the hash becomes the password that is checked at sign-in.
    cursor.execute("SELECT Admin_User_Name, Password_Admin, password_hash FROM Admin")
    for user_name, password, password_hash in cursor.fetchall():
        if password_hash or password is None:
            continue
        cursor.execute("UPDATE Admin SET password_hash = ? WHERE Admin_User_Name = ?",
                       (hash_password(password), user_name))
        changed += 1
        print(f"Admin {user_name}: password hashed")

    # Employee: the plain password column is emptied once the hash is stored.
    cursor.execute("SELECT Emp_Id, Password, password_hash FROM Employee")
    for emp_id, password, password_hash in cursor.fetchall():
        if password_hash or password is None or str(password) == "":
            continue
        cursor.execute("UPDATE Employee SET password_hash = ?, Password = NULL WHERE Emp_Id = ?",
                       (hash_password(password), emp_id))
        changed += 1
        print(f"Employee {emp_id}: password hashed")

    conn.commit()
    conn.close()
    print(f"Done. {changed} password(s) hashed in {DB_PATH}")


if __name__ == "__main__":
    migrate()
