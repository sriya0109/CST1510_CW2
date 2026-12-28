
"""
records.py - Load and manage records from all three datasets.
"""

import pandas as pd

TABLE = "records"

TABLES = {
    "records",
    "cybersecurity_records",
    "it_records"
}


def _check_table(table):
    if table not in TABLES:
        raise ValueError(f"Invalid table name: {table}")


def load_csv(conn, csv_path, table=TABLE):
    """Load a CSV file into its corresponding database table."""

    _check_table(table)

    df = pd.read_csv(csv_path)

    df.to_sql(
        table,
        conn,
        if_exists="replace",
        index=False
    )

    return len(df)


def get_columns(conn, table=TABLE):
    """Return the column names of a selected table."""

    _check_table(table)

    cur = conn.cursor()

    cur.execute(f'PRAGMA table_info("{table}")')

    return [column[1] for column in cur.fetchall()]


def get_all_records(conn, table=TABLE):
    _check_table(table)

    query = f'SELECT rowid AS row_id, * FROM "{table}"'

    return pd.read_sql_query(query, conn)


def count_records(conn, table=TABLE):
    """Count records in a selected table."""

    _check_table(table)

    cur = conn.cursor()

    cur.execute(f'SELECT COUNT(*) FROM "{table}"')

    return cur.fetchone()[0]


def _check_column(conn, column, table):
    """Check whether a column exists in the selected table."""

    _check_table(table)

    if column not in get_columns(conn, table):
        raise ValueError(f"Unknown column: {column}")


def search_records(conn, column, text, table=TABLE):
    """Search a selected column."""

    _check_column(conn, column, table)

    sql = (
        f'SELECT rowid AS row_id, * FROM "{table}" '
        f'WHERE "{column}" LIKE ?'
    )

    return pd.read_sql(
        sql,
        conn,
        params=(f"%{text}%",)
    )


def add_record(conn, values, table=TABLE):
    """Add a new record."""

    _check_table(table)

    for column in values:
        _check_column(conn, column, table)

    if not values:
        raise ValueError("No values supplied.")

    names = ", ".join(f'"{column}"' for column in values)

    marks = ", ".join("?" for _ in values)

    cur = conn.cursor()

    cur.execute(
        f'INSERT INTO "{table}" ({names}) VALUES ({marks})',
        tuple(values.values())
    )

    conn.commit()


def update_record(conn, row_id, column, value, table=TABLE):
    """Update an existing record."""

    _check_column(conn, column, table)

    cur = conn.cursor()

    cur.execute(
        f'UPDATE "{table}" SET "{column}" = ? WHERE rowid = ?',
        (value, row_id)
    )

    conn.commit()

    return cur.rowcount


def delete_record(conn, row_id, table=TABLE):
    """Delete a record."""

    _check_table(table)

    cur = conn.cursor()

    cur.execute(
        f'DELETE FROM "{table}" WHERE rowid = ?',
        (row_id,)
    )

    conn.commit()

    return cur.rowcount
