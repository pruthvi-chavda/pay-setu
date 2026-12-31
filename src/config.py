import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent.parent

POLICIES_DIR = BASE_DIR / "policies"
EVAL_DIR = BASE_DIR / "eval"
INDEX_FILE =BASE_DIR / "frontend" / "index.html"

GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")
GROQ_PRIMARY_MODEL = os.getenv("GROQ_PRIMARY_MODEL", "openai/gpt-oss-120b")
GROQ_FALLBACK_MODEL = os.getenv("GROQ_FALLBACK_MODEL", "openai/gpt-oss-120b")


USD_TO_INR = float(os.getenv("USD_TO_INR", 93.64))

if __name__ == "__main__":
    print(BASE_DIR)
    print(POLICIES_DIR)
    print(EVAL_DIR)
    print(GROQ_PRIMARY_MODEL)
    print(GROQ_FALLBACK_MODEL)
    print(type(USD_TO_INR),USD_TO_INR)
