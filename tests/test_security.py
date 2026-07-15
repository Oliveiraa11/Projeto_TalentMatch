from app.core.security import hash_password, verify_password

def test_argon2_password_hash():
    hashed = hash_password("Senha@123")
    assert hashed != "Senha@123" and hashed.startswith("$argon2")
    assert verify_password("Senha@123", hashed)
    assert not verify_password("errada", hashed)

