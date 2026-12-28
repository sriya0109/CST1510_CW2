"""
user_manager.py - A class that handles registering and logging in.
"""

import sqlite3

from app_model.users import add_user, generate_hash, get_user, is_valid_hash


class UserManager:
    """Register and log in users on one database connection."""

    MIN_LENGTH = 8    # characters
    MAX_BYTES = 72    # the most bcrypt can handle

    def __init__(self, conn):
        self.conn = conn

    def register(self, username, password):
        """Return (True or False, a message)."""
        username = username.strip()

        if username == "":
            return False, "Username cannot be empty."

        if len(password) < self.MIN_LENGTH:
            return False, "Password must be at least 8 characters."

        if len(password.encode("utf-8")) > self.MAX_BYTES:
            return False, "Password is too long."

        try:
            add_user(self.conn, username, generate_hash(password))
        except sqlite3.IntegrityError:
            return False, "That username is already taken."

        return True, "Registered. You can log in now."

    def login(self, username, password):
        """Return the user's row if the details are right, otherwise None."""
        if len(password.encode("utf-8")) > self.MAX_BYTES:
            return None

        user = get_user(self.conn, username.strip())

        if user is not None and is_valid_hash(password, user[2]):
            return user

        return None