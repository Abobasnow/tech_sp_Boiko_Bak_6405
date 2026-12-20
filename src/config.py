import os
from pathlib import Path
from urllib.parse import quote_plus


def read_secret(env_name: str, file_env_name: str, default: str = "") -> str:
    file_path = os.getenv(file_env_name)
    if file_path and Path(file_path).is_file():
        return Path(file_path).read_text(encoding="utf-8").strip()
    return os.getenv(env_name, default)


DB_USER = os.getenv("DB_USER", "sno")
DB_PASSWORD = read_secret("DB_PASSWORD", "DB_PASSWORD_FILE", "sno_pass")
DB_HOST = os.getenv("DB_HOST", "db")
DB_PORT = os.getenv("DB_PORT", "5432")
DB_NAME = os.getenv("DB_NAME", "sno_db")

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    f"postgresql+psycopg2://{DB_USER}:{quote_plus(DB_PASSWORD)}@{DB_HOST}:{DB_PORT}/{DB_NAME}",
)

SECRET_KEY = read_secret("SECRET_KEY", "SECRET_KEY_FILE", "dev-fallback-key")
ALGORITHM = os.getenv("JWT_ALGORITHM", os.getenv("ALGORITHM", "HS256"))
JWT_ALGORITHM = ALGORITHM
JWT_ALGORITHM = os.getenv("JWT_ALGORITHM", "HS256")
ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "120"))