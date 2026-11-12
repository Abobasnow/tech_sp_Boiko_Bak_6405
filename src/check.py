from sqlalchemy import select
from src.db import SessionLocal
from src import models
from src.seed import seed

with SessionLocal() as db:
    seed(db)

    tags = db.execute((select(models.Post)).where(models.Post.is_published == True))
    for t in tags:
        print(f"{t[0].tag}")