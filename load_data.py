
"""
load_data.py - Load all three datasets into the database.

Run it using: python load_data.py
"""

from pathlib import Path

from app_model.db import connect_database
from app_model.records import load_csv
from app_model.schema import create_user_table
from app_model.users import migrate_users_file

BASE_FOLDER = Path(__file__).resolve().parent
DATA_FOLDER = BASE_FOLDER / "DATA"

print("RUNNING THIS FILE:", Path(__file__).resolve())
print("DATA FOLDER:", DATA_FOLDER)
print("FILES FOUND:", [f.name for f in DATA_FOLDER.iterdir()])

DATASETS = {
    "raw.csv": "records",
    "cybersecurity.csv": "cybersecurity_records",
    "employee_data.csv": "it_records"
}

conn = connect_database()
create_user_table(conn)

for filename, table in DATASETS.items():
    csv_file = DATA_FOLDER / filename

    if csv_file.exists():
        try:
            rows = load_csv(conn, csv_file, table)
            print(f"Loaded {rows} rows from {filename} into {table}.")
        except Exception as error:
            print(f"Could not load {filename}: {error}")
    else:
        print(f"WARNING: {filename} was not found in DATA.")

migrated = migrate_users_file(conn, DATA_FOLDER / "users.txt")
print(f"Moved {migrated} user(s) into the users table.")

conn.close()
