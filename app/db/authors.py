from sqlalchemy import text
from sqlalchemy.exc import IntegrityError
from .connection import get_transcation, get_connection


INSERT_USER = text("""
    INSERT INTO authors (
        first_name,
        last_name,
        email,
        password_hash
    ) VALUES (
        :first_name,
        :last_name,
        :email,
        :password_hash
    ) RETURNING author_id, first_name, last_name, email
""")

class DuplicateEmailError(Exception):
    pass

def create_author(
    first_name: str,
    last_name: str | None,
    email: str,
    password_hash: str
) -> dict:
    try:
        with get_transcation() as transaction:
            result = transaction.execute(
                INSERT_USER,
                {
                    "first_name": first_name,
                    "last_name": last_name,
                    "email": email,
                    "password_hash": password_hash
                }
            )

            author = dict(result.mappings().one())

        return author
    except IntegrityError as exception:
        og = exception.orig
        sqlstate = getattr(og, "sqlstate", None)

        if sqlstate is None:
            sqlstate = getattr(og, "pgcode", None)

        constraint = getattr(
            getattr(og, "diag", None),
            "constraint_name",
            None
        )

        if sqlstate == "23505" and constraint == "authors_email_key":
            raise DuplicateEmailError from exception
        raise
