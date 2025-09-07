import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    DEBUG = bool(int(os.getenv("DEBUG", "0")))
    SECRET_KEY = os.getenv("SECRET_KEY", "")
    SELENIUM_GRID_ADDRESS = os.getenv("SELENIUM_GRID_ADDRESS", "http://localhost:4444")