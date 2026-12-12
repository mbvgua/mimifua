"""
Helper functions for allowing password hashing and password hash verification.
Contrary to previous escapades, I have used plain argon2-cffi from the start,
and not using "pwdlib[argon2]" which was a wrapper to passlib. Passlibhas been
inactive for a minute and is no longer an industry standard.
"""

from __future__ import annotations

from argon2 import PasswordHasher
from argon2.exceptions import InvalidHashError, VerificationError, VerifyMismatchError

hashing_algo = PasswordHasher()


def hash_password(password: str) -> str:
    """
    function to hash passwords. takes in a "password" arguments and returns
    its value as a hash. hashes are preferred to encryption values since
    decryption is not possible even when data is leaked. also the "argon2"
    package generates random salts for each hash, which is nice

    Args:
        password:str - password to be hashed

    Returns:
        hashed_password:str - hashed value of the password passed in

    Examples:
        >>> hashed_pass = hash_password("@1234")
        qtuvcegcegyw87398y
    """

    return hashing_algo.hash(password)


def verify_password(password: str, hashed_password: str) -> bool:
    """
    method to confirm if "password" passed in by user and "hashed_password"
    present in the database are a match. if true, it returns "True" else "False"

    Args:
        password:str        - password input by user
        hashed_password:str - user data existing in database to verify against

    Returns:
        True if the password matches the hash, False otherwise.

    Raises:
        exceptions.UnknownHashError: If the hash is not recognized by any of
        the hashers.

    Examples:
        >>> hashed_pass = verify_password("@1234","hashed_password")
        True

        >>> hashed_pass = PasswordUtils.verify_password("INVALID_PASSWORD","hashed_password")
        False
    """

    try:
        return hashing_algo.verify(hash=hashed_password, password=password)
    except (VerificationError, VerifyMismatchError, InvalidHashError):
        return False