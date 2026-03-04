from pydantic import BaseModel

class Settings(BaseModel):
    db_url: str = "sqlite:///./app.db"
    admin_key: str = "ibrohim-023410349034903340439430493094"

settings = Settings()