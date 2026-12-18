from pydantic_settings import BaseSettings, SettingsConfigDict

class BotSettings(BaseSettings):
    MAX_BOT_TOKEN: str = ""
    BACKEND_URL: str = "http://web:8000"

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

bot_settings = BotSettings()
