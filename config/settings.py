import os
from dotenv import load_dotenv

load_dotenv()


class Settings:
    ZAI_API_KEY: str = os.getenv("ZAI_API_KEY")
    OPENAI_API_KEY: str = os.getenv("ZAI_API_KEY")  # 为了兼容deepagents
    TAVILY_API_KEY: str = os.getenv("TAVILY_API_KEY")
    OPEN_API_BASE: str = os.getenv("OPEN_API_BASE")
    EMAIL_PASSWORD: str = os.getenv("EMAIL_PASSWORD")
    EMAIL_SENDER: str = os.getenv("EMAIL_SENDER")
    DEFAULT_EMAIL: str = os.getenv("DEFAULT_EMAIL")
    SMTP_SERVER: str = "smtp.163.com"
    SMTP_SERVER_PORT: int = 465


settings = Settings()
