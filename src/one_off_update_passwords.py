from src.db import SessionLocal
from src import models
from src.security import hash_password

UPDATES = {
    "admin@sno.ru": "admin123",
    "ivanov@stud.ru": "user123",
    "petrova@stud.ru": "user123",
}

with SessionLocal() as db:
    for email, plain in UPDATES.items():
        acc = db.query(models.Account).filter_by(email=email).first()
        if acc is None:
            print(f"[!] {email} не найден — пропускаю")
            continue
        acc.password = hash_password(plain)
        print(f"[+] {email} → bcrypt")
    db.commit()
    print("Готово.")