from os import getenv
from dataclasses import dataclass, field

from dotenv import load_dotenv


load_dotenv()


@dataclass(frozen=True)
class Settings:
    TOKEN_BOT: str = field(default_factory=lambda: getenv("TOKEN_BOT", ""))
    DATABASE_PATH: str = field(default="data/todos.db")


settings = Settings()

if not settings.TOKEN_BOT:
    raise ValueError("TOKEN_BOT no está definido en el archivo .env")