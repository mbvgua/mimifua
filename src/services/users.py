"""
Includes all services and actions perfomed on the user, mostly CRUD operations.
"""

# add_user
# deactivate_user
# add_subscriber
# remove_subscriber
# get_user_by_email
# get_user_by_username
# save_message


def create_user(name: str, email: str, phone: str, password_hash: str) -> int:
    with get_connection() as connection:
        cursor = connection.execute(
            "INSERT INTO users (name, email, phone, password_hash) VALUES (?, ?, ?, ?)",
            (name, email, phone or None, password_hash),
        )
        return int(cursor.lastrowid)


def get_user_by_email(email: str) -> sqlite3.Row | None:
    with get_connection() as connection:
        return connection.execute(
            "SELECT * FROM users WHERE email = ?", (email,)
        ).fetchone()


def save_message(name: str, email: str, phone: str, service: str, message: str) -> None:
    with get_connection() as connection:
        connection.execute(
            """
            INSERT INTO messages (name, email, phone, service, message)
            VALUES (?, ?, ?, ?, ?)
            """,
            (name, email, phone or None, service or None, message),
        )


def add_subscriber(email: str) -> None:
    with get_connection() as connection:
        connection.execute(
            "INSERT OR IGNORE INTO subscribers (email) VALUES (?)", (email,)
        )


async def lookup_user_by_username(
    db: AsyncSession, username: str
) -> models.User | None:
    data = await db.execute(
        select(models.User).where(models.User.username == username),
    )

    return data.scalar_one_or_none()
