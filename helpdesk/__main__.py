import argparse
import os
import platform

import pydantic
from openai import APIError

from .config import MODEL_NAME, create_client


def main() -> None:
    parser = argparse.ArgumentParser(description="Kiểm tra môi trường Helpdesk Agent")
    parser.add_argument("--check-model", action="store_true", help="Gửi một câu hỏi thử tới model")
    args = parser.parse_args()

    print(f"Python {platform.python_version()} | Pydantic {pydantic.__version__}")
    print(f"Model đã chọn: {MODEL_NAME}")
    if not args.check_model:
        has_key = bool(os.getenv("OPENAI_API_KEY", "").strip())
        print("API key đã được cấu hình." if has_key else "Chưa cấu hình API key.")
        return

    try:
        with create_client() as client:
            response = client.chat.completions.create(
                model=MODEL_NAME,
                messages=[{"role": "user", "content": "Chỉ trả lời bằng từ OK."}],
            )
    except ValueError as error:
        raise SystemExit(str(error)) from error
    except APIError as error:
        raise SystemExit(f"Lỗi gọi model ({type(error).__name__}). Kiểm tra kết nối và .env.") from error

    if not response.choices or not response.choices[0].message.content:
        raise SystemExit("Model trả về nội dung trống.")
    print(f"Phản hồi: {response.choices[0].message.content}")


if __name__ == "__main__":
    main()
