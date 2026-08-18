# DevConnect Auth

Phân hệ đăng nhập an toàn dùng bcrypt (hash mật khẩu) và JWT (xác thực stateless).

## Cài đặt

```bash
pip install -r requirements.txt
```

Tạo database MySQL tên `devconnect`, sau đó copy `.env.example` thành `.env` và điền `DATABASE_URL` + `SECRET_KEY` thật (chạy `python -c "import secrets; print(secrets.token_hex(32))"` để tạo SECRET_KEY ngẫu nhiên).

## Chạy server

```bash
uvicorn app.main:app --reload
```

Bảng `users` sẽ tự tạo khi server khởi động (`Base.metadata.create_all`).

## Test nhanh bằng curl

Đăng ký:
```bash
curl -X POST http://127.0.0.1:8000/api/register -H "Content-Type: application/json" -d "{\"username\":\"tuananh\",\"password\":\"123456\"}"
```

Đăng nhập (lấy access_token trong response):
```bash
curl -X POST http://127.0.0.1:8000/api/login -H "Content-Type: application/json" -d "{\"username\":\"tuananh\",\"password\":\"123456\"}"
```

Gọi route được bảo vệ:
```bash
curl http://127.0.0.1:8000/api/profile -H "Authorization: Bearer <token_vua_lay>"
```
