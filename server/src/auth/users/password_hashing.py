import bcrypt


def hash_password(plain_password: str) -> str:
    """
    Hash a plain text password for storage in the database.

    :param plain_password: The plain text password to hash
    :return: The hashed password as a string
    """
    # Convert the password to bytes
    password_bytes = plain_password.encode('utf-8')

    # Generate a salt and hash the password
    salt = bcrypt.gensalt()
    hashed_bytes = bcrypt.hashpw(password_bytes, salt)

    # Convert the hashed password back to a string for storage
    return hashed_bytes.decode('utf-8')
