from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    MONGO_URL: str
    DATABASE_NAME: str
    USER_COLLECTION: str
    OTP_COLLECTION: str
    PROJECT_COLLECTION: str
    TASKS_COLLECTION: str

    SECRET_KEY: str
    ALGORITHM: str
    ACCESS_TOKEN_EXPIRE_MINUTES: int

    # MAIL_USERNAME: str
    # MAIL_PASSWORD: str
    # MAIL_FROM: str
    # MAIL_PORT: int
    # MAIL_SERVER: str

    RESEND_API_KEY: str
    FROM_EMAIL: str

    class Config:
        env_file = ".env"


settings = Settings()