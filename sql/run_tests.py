import os
import sqlite3

DB_PATH = "test_constraints.db"

# Start fresh so tests are always repeatable
if os.path.exists(DB_PATH):
    os.remove(DB_PATH)

conn = sqlite3.connect(DB_PATH)

try:
    with open("sql/schema.sql", "r", encoding="utf-8") as f:
        conn.executescript(f.read())
    print("Schema created successfully!\n")

    with open("sql/test_constraints.sql", "r", encoding="utf-8") as f:
        statements = [s.strip() for s in f.read().split(";") if s.strip()]

    for i, stmt in enumerate(statements, 1):
        try:
            conn.execute(stmt)
            print(f"Statement {i}: ALLOWED")
        except sqlite3.IntegrityError as err:
            print(f"Statement {i}: BLOCKED -> {err}")
finally:
    conn.close()
    if os.path.exists(DB_PATH):
        os.remove(DB_PATH)