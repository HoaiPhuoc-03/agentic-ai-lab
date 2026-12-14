# Agentic AI Lab · Helpdesk Agent

Dự án thực hành của mini-course Agentic AI 2026 tại FIT-HCMUS.
Ở bước khởi tạo, bạn có thể kiểm tra môi trường Python và thử kết nối với model của FIT-AI.

## Cài đặt

Dùng Python 3.10 trở lên. Chạy các lệnh sau từ thư mục gốc của repo trên Linux hoặc macOS.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m helpdesk
```

Lệnh cuối hiển thị phiên bản Python, Pydantic, tên model và trạng thái cấu hình khóa API. Bạn có thể chạy bước này khi chưa có khóa.

Nếu máy thiếu `ensurepip` và đã có `pip` hệ thống, tạo môi trường bằng hai lệnh sau rồi tiếp tục từ bước kích hoạt.

```bash
python3 -m venv --without-pip .venv
python3 -m pip --python .venv install pip
```

## Thử kết nối FIT-AI

Sao chép cấu hình mẫu khi chưa có tệp `.env`.

```bash
cp .env.example .env
```

Điền khóa cá nhân vào `OPENAI_API_KEY` trong `.env`. Cấu hình mẫu dùng model `Qwen-27B` qua `https://api-fit.hcmus.edu.vn/v1`. Git bỏ qua `.env` và thư mục `.venv/`.

Lệnh dưới đây gửi một yêu cầu ngắn đến model và in phản hồi.

```bash
python -m helpdesk --check-model
```
