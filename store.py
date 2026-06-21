# ============================================================
# store.py — In-Memory User Storage
# ============================================================
# Instead of a real database, we use a Python dictionary to
# store users in RAM. This is perfect for learning because:
#   - No database setup required
#   - Easy to inspect and debug
#   - Resets every time the server restarts (clean slate)
#
# Data structure stored per user:
# {
#     "email":           "alice@example.com",   ← used as the unique key
#     "hashed_password": "$2b$12$...",           ← NEVER the plain password
#     "name":            "Alice Smith",          ← may be None
#     "role":            "user"                  ← "user" or "admin"
# }
#
# The outer dictionary maps  email → user_dict:
# {
#     "alice@example.com": { ... },
#     "bob@example.com":   { ... },
# }
# ============================================================

# The main in-memory store — starts empty every server run
users: dict[str, dict] = {}


def get_user(email: str) -> dict | None:
    """
    Look up a user by email address.

    Returns the user dict if found, or None if no such user exists.

    Used by:
      - auth_utils.register()  → to check for duplicate emails
      - auth_utils.login()     → to find the user before checking password
      - auth_utils.get_current_user() → to confirm the user still exists
    """
    return users.get(email)


def save_user(
    email: str,
    hashed_password: str,
    name: str | None = None,
    role: str = "user",
) -> dict:
    """
    Create and store a new user entry.

    Parameters:
        email           — the user's email (acts as the unique ID)
        hashed_password — bcrypt hash produced by hash_password()
        name            — optional full name
        role            — "user" (default) or "admin"

    Returns the newly created user dict.

    IMPORTANT: This function expects the password to already be hashed.
    Never call this with a plain-text password.
    """
    user = {
        "email": email,
        "hashed_password": hashed_password,  # ← hash, never plain text
        "name": name,
        "role": role,
    }
    # Store using email as the key — guarantees uniqueness at the dict level
    users[email] = user
    return user
