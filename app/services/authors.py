import re
from argon2 import PasswordHasher
from argon2.exceptions import HashingError

from app.db.authors import create_author

password_hasher = PasswordHasher(time_cost=1, memory_cost=5 * 1024, parallelism=1)

ALLOWED_FIELDS = {
    "first_name",
    "last_name",
    "email",
    "password"
}

class RegistrationError(Exception):
    pass

def register_author(data: object) -> dict:
    if not isinstance(data, dict):
        raise RegistrationError("JSON body must be an object")

    unexpected = set(data) - ALLOWED_FIELDS

    if unexpected:
        raise RegistrationError("Unexpected fields in Request")

    first_name = data.get('first_name')
    last_name = data.get('last_name')
    email = data.get('email')
    password = data.get('password')

    if not isinstance(first_name, str) or not first_name.strip():
        raise RegistrationError("First Name is required")

    if not isinstance(email, str) or not email.strip():
        raise RegistrationError("Email is required")

    email = email.strip()

    if len(email) > 254 or not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
        raise RegistrationError("Email is Invalid")

    if last_name is not None and not isinstance(last_name, str):
        raise RegistrationError("Last Name must be a string or null")

    if not isinstance(password, str) or len(password) < 12:
        raise RegistrationError("Password must a string and have atleast 12 characteers")

    if len(password) > 128:
        raise RegistrationError("Password is too long")

    try:
        password_hash = password_hasher.hash(password)
    except HashingError:
        raise

    return create_author(
        first_name=first_name.strip(), 
        last_name=last_name.strip() if last_name else None, 
        email=email, 
        password_hash=password_hash
    )

    

