from app.core.security import get_password_hash, verify_password

hashed = get_password_hash("123456")

print(hashed)
print(verify_password("123456", hashed))
print(verify_password("wrongpass", hashed))