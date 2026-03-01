from pydantic import BaseModel

class Settings(BaseModel):
    db_url: str = "sqlite:///./app.db"

settings = Settings()