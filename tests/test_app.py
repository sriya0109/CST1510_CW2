"""Tests. Run from the project folder with: python -m pytest"""

import sqlite3
from unittest.mock import MagicMock

import pandas as pd
import pytest

from app_model.ai import ask_ai
from app_model.records import add_record, delete_record, get_all_records, search_records
from app_model.schema import create_user_table
from app_model.user_manager import UserManager


@pytest.fixture
def conn():
    """A fresh database in memory, so the real one is never touched."""
    connection = sqlite3.connect(":memory:")
    create_user_table(connection)
    connection.execute("CREATE TABLE records (country TEXT, cases INTEGER)")
    yield connection
    connection.close()


@pytest.fixture
def manager(conn):
    return UserManager(conn)


def test_register_then_login(manager):
    assert manager.register("sara", "password123")[0]
    assert manager.login("sara", "password123") is not None


def test_password_is_not_stored_as_text(manager):
    manager.register("sara", "password123")
    assert manager.login("sara", "password123")[2] != "password123"


def test_wrong_password_is_rejected(manager):
    manager.register("sara", "password123")
    assert manager.login("sara", "wrongpassword") is None


def test_duplicate_username_ignores_case(manager):
    manager.register("sara", "password123")
    assert not manager.register("SARA", "password123")[0]


@pytest.mark.parametrize("password", ["short", "a" * 73])
def test_bad_password_length_is_rejected(manager, password):
    assert not manager.register("sara", password)[0]


def test_add_and_delete_record(conn):
    add_record(conn, {"country": "UAE", "cases": 5}, "records")
    assert len(get_all_records(conn, "records")) == 1
    assert delete_record(conn, 1, "records") == 1
    assert get_all_records(conn, "records").empty


def test_injection_text_is_treated_as_data(conn):
    add_record(conn, {"country": "UAE", "cases": 5}, "records")
    assert search_records(conn, "country", "' OR 1=1 --", "records").empty


def test_unknown_table_is_refused(conn):
    with pytest.raises(ValueError):
        get_all_records(conn, "users")


def test_ai_answer_uses_fake_client():
    client = MagicMock()
    client.chat.completions.create.return_value.choices[0].message.content = "Two rows"
    df = pd.DataFrame({"cases": [1, 2]})
    assert ask_ai("How many rows?", df, client=client) == "Two rows"