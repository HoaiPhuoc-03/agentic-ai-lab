import os
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI


load_dotenv(Path(__file__).resolve().parents[1] / ".env")

MODEL_NAME = os.getenv("MODEL_NAME", "Qwen-27B")
BASE_URL = os.getenv("OPENAI_BASE_URL", "https://api-fit.hcmus.edu.vn/v1")


def create_client() -> OpenAI:
    api_key = os.getenv("OPENAI_API_KEY", "").strip()
    if not api_key:
        raise ValueError("Cần điền OPENAI_API_KEY trong .env để kết nối model.")
    if not MODEL_NAME.strip() or not BASE_URL.strip():
        raise ValueError("Kiểm tra MODEL_NAME và OPENAI_BASE_URL trong .env.")
    return OpenAI(api_key=api_key, base_url=BASE_URL, timeout=30, max_retries=0)
