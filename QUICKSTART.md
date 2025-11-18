# Quick Start Guide

## Bắt đầu nhanh với Docker (Khuyên dùng)

### 1. Cài đặt Docker và Docker Compose

Đảm bảo bạn đã cài đặt:
- Docker Desktop (Windows/Mac) hoặc Docker Engine (Linux)
- Docker Compose

### 2. Clone và Cấu hình

```bash
# Clone repository
git clone <repository-url>
cd ekyc-service

# Tạo file môi trường
cp .env.example .env

# Chỉnh sửa .env nếu cần (mặc định đã OK cho development)
```

### 3. Khởi động tất cả services

```bash
# Khởi động tất cả services (PostgreSQL, Redis, MinIO, API)
docker-compose up -d

# Xem logs
docker-compose logs -f ekyc_api

# Kiểm tra trạng thái
docker-compose ps
```

### 4. Truy cập API

- **API Documentation**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc
- **Health Check**: http://localhost:8000/health
- **MinIO Console**: http://localhost:9001 (admin/admin123)

### 5. Tắt services

```bash
docker-compose down

# Hoặc xóa cả volumes
docker-compose down -v
```

## Cài đặt thủ công (Development)

### 1. Yêu cầu hệ thống

- Python 3.10 hoặc mới hơn
- PostgreSQL 15+
- Redis 7+
- MinIO server
- 4GB RAM trở lên
- 2GB dung lượng trống (cho AI models)

### 2. Cài đặt Python dependencies

```bash
# Tạo virtual environment
python -m venv venv

# Kích hoạt
# Windows PowerShell:
venv\Scripts\Activate.ps1

# Linux/Mac:
source venv/bin/activate

# Cài đặt packages
pip install -r requirements.txt
```

### 3. Cài đặt PostgreSQL

**Windows:**
```powershell
# Tải và cài từ https://www.postgresql.org/download/windows/

# Tạo database
psql -U postgres
CREATE DATABASE ekyc_db;
\q
```

**Linux:**
```bash
sudo apt install postgresql postgresql-contrib
sudo systemctl start postgresql
sudo -u postgres createdb ekyc_db
```

### 4. Cài đặt Redis

**Windows:**
```powershell
# Sử dụng Docker
docker run -d -p 6379:6379 redis:7-alpine

# Hoặc tải từ https://github.com/microsoftarchive/redis/releases
```

**Linux:**
```bash
sudo apt install redis-server
sudo systemctl start redis
```

### 5. Cài đặt MinIO

**Windows PowerShell:**
```powershell
# Sử dụng Docker
docker run -d -p 9000:9000 -p 9001:9001 `
  -e "MINIO_ROOT_USER=minioadmin" `
  -e "MINIO_ROOT_PASSWORD=minioadmin" `
  minio/minio server /data --console-address ":9001"
```

**Linux:**
```bash
docker run -d -p 9000:9000 -p 9001:9001 \
  -e "MINIO_ROOT_USER=minioadmin" \
  -e "MINIO_ROOT_PASSWORD=minioadmin" \
  minio/minio server /data --console-address ":9001"
```

### 6. Cấu hình môi trường

```bash
# Copy file .env
cp .env.example .env

# Chỉnh sửa .env với cấu hình của bạn
# Ví dụ:
# DATABASE_URL=postgresql://postgres:postgres@localhost:5432/ekyc_db
# REDIS_URL=redis://localhost:6379/0
# MINIO_ENDPOINT=localhost:9000
```

### 7. Download AI Models

```bash
# Download các model cần thiết (~700MB)
python scripts/download_models.py
```

Quá trình này sẽ tải:
- PaddleOCR models (Vietnamese & English)
- InsightFace models (buffalo_l)

### 8. Khởi tạo Database

```bash
# Tạo tables
python scripts/init_db.py

# Hoặc dùng Alembic
alembic upgrade head
```

### 9. Chạy ứng dụng

```bash
# Development mode (auto-reload)
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# Hoặc dùng Python
python app/main.py
```

### 10. Kiểm tra

Mở trình duyệt và truy cập:
- http://localhost:8000/docs

Bạn sẽ thấy Swagger UI với tất cả các API endpoints.

## Test API với curl

### Upload Document

```bash
curl -X POST "http://localhost:8000/api/v1/documents/upload" \
  -H "Content-Type: multipart/form-data" \
  -F "user_id=123e4567-e89b-12d3-a456-426614174000" \
  -F "document_type=cccd" \
  -F "front_image=@path/to/front.jpg" \
  -F "back_image=@path/to/back.jpg"
```

### Detect Faces

```bash
curl -X POST "http://localhost:8000/api/v1/faces/detect" \
  -H "Content-Type: multipart/form-data" \
  -F "image=@path/to/face.jpg"
```

### Health Check

```bash
curl http://localhost:8000/health
```

## Chạy Tests

```bash
# Chạy tất cả tests
pytest

# Với coverage report
pytest --cov=app --cov-report=html

# Chỉ test một file
pytest tests/test_api.py -v

# Xem coverage report
open htmlcov/index.html  # Mac
start htmlcov/index.html # Windows
```

## Troubleshooting

### Lỗi "Import could not be resolved"

Đây chỉ là cảnh báo của IDE. Code vẫn chạy OK.

Giải pháp:
```bash
# Đảm bảo đã install dependencies
pip install -r requirements.txt

# Reload VS Code window
# Ctrl+Shift+P -> "Developer: Reload Window"
```

### Lỗi kết nối Database

```bash
# Kiểm tra PostgreSQL đang chạy
# Windows:
Get-Service postgresql*

# Linux:
sudo systemctl status postgresql

# Test connection
psql -U postgres -d ekyc_db -c "SELECT 1"
```

### Lỗi kết nối Redis

```bash
# Kiểm tra Redis
redis-cli ping
# Kết quả: PONG

# Hoặc
docker ps | grep redis
```

### Models không tải được

```bash
# Xóa và download lại
rm -rf models/*
python scripts/download_models.py

# Hoặc chỉ định GPU (nếu có)
# Sửa trong services để dùng GPU
```

### Port đã được sử dụng

```bash
# Thay đổi port trong .env
PORT=8001

# Hoặc kill process đang dùng port 8000
# Windows:
netstat -ano | findstr :8000
taskkill /PID <PID> /F

# Linux:
lsof -ti:8000 | xargs kill -9
```

## Các bước tiếp theo

1. **Đọc API Documentation**: http://localhost:8000/docs
2. **Xem examples**: Kiểm tra file `examples/api_usage.py`
3. **Deploy production**: Đọc `docs/DEPLOYMENT.md`
4. **Customize**: Điều chỉnh config trong `.env`

## Support

Nếu gặp vấn đề, hãy:
1. Check logs: `docker-compose logs -f`
2. Xem health status: `http://localhost:8000/health`
3. Tạo issue trên repository

---

**Chúc bạn sử dụng eKYC service hiệu quả!** 🚀
