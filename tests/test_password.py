
from utils.password import hash_password, verify_password


def test_password_is_hashed():
    password = "StrongPass@123"

    hashed_password = hash_password(password)

    assert hashed_password != password


def test_verify_correct_password():
    password = "StrongPass@123"

    hashed_password = hash_password(password)

    assert verify_password(password, hashed_password) is True


def test_verify_incorrect_password():
    password = "StrongPass@123"

    hashed_password = hash_password(password)

    assert verify_password("WrongPass@123", hashed_password) is False


def test_same_password_generates_different_hashes():
    password = "StrongPass@123"

    first_hash = hash_password(password)
    second_hash = hash_password(password)

    assert first_hash != second_hash
