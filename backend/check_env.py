# backend/check_env.py
from dotenv import load_dotenv
import os

load_dotenv()

print("Loaded key:", os.getenv("OPENROUTER_API_KEY"))
