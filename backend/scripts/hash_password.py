import getpass
import sys

import bcrypt

SPECIAL_CHARACTERS = set("!@#$%^&*()-_=+[]{};:, .?/~") - {" "}


def validate_password(password: str) -> None:
    if len(password) < 12:
        raise ValueError("Password must be at least 12 characters long.")
    if len(password.encode("utf-8")) > 72:
        raise ValueError("Password must not exceed 72 UTF-8 bytes.")
    if password != password.strip():
        raise ValueError("Password must not start or end with whitespace.")
    if not any(character.isupper() for character in password):
        raise ValueError("Password must contain an uppercase letter.")
    if not any(character.islower() for character in password):
        raise ValueError("Password must contain a lowercase letter.")
    if not any(character.isdigit() for character in password):
        raise ValueError("Password must contain a digit.")
    if not any(character in SPECIAL_CHARACTERS for character in password):
        raise ValueError("Password must contain a permitted special character.")


def main() -> None:
    password = getpass.getpass("Admin password: ")
    try:
        validate_password(password)
    except ValueError as error:
        sys.stderr.write(f"{error}\n")
        raise SystemExit(1) from None

    password_hash = bcrypt.hashpw(
        password.encode("utf-8"),
        bcrypt.gensalt(rounds=12),
    )
    sys.stdout.write(password_hash.decode("utf-8") + "\n")


if __name__ == "__main__":
    main()