"""
config.py — Configuration for AI Career Guidance App
"""
import os
from dotenv import load_dotenv

load_dotenv(dotenv_path=os.path.join(os.path.dirname(__file__), "config.env"))
load_dotenv()


class Config:
    IBM_API_KEY: str    = os.getenv("IBM_API_KEY", "")
    IBM_PROJECT_ID: str = os.getenv("IBM_PROJECT_ID", "")
    IBM_ENDPOINT: str   = os.getenv("IBM_ENDPOINT", "https://us-south.ml.cloud.ibm.com")
    IBM_MODEL_ID: str   = os.getenv("IBM_MODEL_ID", "ibm/granite-4-h-small")

    SECRET_KEY: str = os.getenv("FLASK_SECRET_KEY", "dev-secret-key")
    DEBUG: bool     = os.getenv("FLASK_DEBUG", "False").lower() == "true"
    PORT: int       = int(os.getenv("FLASK_PORT", "5001"))

    # LLM chat params
    MAX_TOKENS: int   = 2000
    TEMPERATURE: float = 0.7
    TOP_P: float       = 0.9


config = Config()
