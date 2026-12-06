from pwdlib import PasswordHash


password_hash = PasswordHash.recommended()
# A real hash of a throwaway password. Login checks it when the username does
# not exist, so "unknown user" takes about as long as "wrong password".
DUMMY_HASH = password_hash.hash("not-a-real-password-just-for-timing")


def hash_password(password: str) -> str:

    return password_hash.hash(password)


def verify_password(
    plain_password: str,
    hashed_password: str
) -> bool:

    return password_hash.verify(
        plain_password,
        hashed_password
    )