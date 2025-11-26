from pydantic import BaseSettings

class Settings(BaseSettings):
    DATABASE_URL: str
    REDIS_URL: str = "redis://redis:6379/0"
    FB_VERIFY_TOKEN: str
    FB_PAGE_TOKEN: str
    OPENAI_API_KEY: str
    CRM_API_URL: str
    CRM_API_KEY: str

    class Config:
        env_file = ".env"

settings = Settings()
