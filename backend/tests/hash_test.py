from app.core.security import get_password_hash, verify_password


def test_password_hash_verification():
    hashed = get_password_hash("123456")

    assert verify_password("123456", hashed) is True
    assert verify_password("wrongpass", hashed) is False
