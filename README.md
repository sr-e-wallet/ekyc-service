# eKYC Service

Complete eKYC (Electronic Know Your Customer) service built with Python 3.10, FastAPI, and AI/ML models.

## Features

### 1. OCR Document Extraction
- Vietnamese CCCD (Citizen ID) - both sides
- International passports
- Driver licenses
- Multi-language support (Vietnamese & English)

### 2. Face Recognition & Matching
- Face detection from portrait images
- Face matching between selfie and document photo
- Facial embedding extraction
- Configurable similarity thresholds

### 3. Liveness Detection
- Real person vs photo/video detection
- Eye blink detection
- Head movement analysis
- Anti-spoofing mechanisms

### 4. RESTful API
- Document upload and verification
- Face matching endpoints
- Liveness check endpoints
- Complete verification workflow

## Tech Stack

**Backend:**
- Python 3.10
- FastAPI
- PostgreSQL
- Redis
- SQLAlchemy ORM

**AI/ML:**
- PaddleOCR - Document OCR
- InsightFace - Face recognition
- OpenCV - Image processing
- Custom CNN - Liveness detection

**Storage:**
- MinIO (S3-compatible)
- Local file storage

## Installation

### Prerequisites
- Python 3.10+
- Docker & Docker Compose
- PostgreSQL 15+
- Redis 7+
- MinIO

### Quick Start with Docker

```bash
# Clone repository
git clone <repository-url>
cd ekyc-service

# Copy environment file
cp .env.example .env

# Edit .env with your configurations
nano .env

# Start all services
docker-compose up -d

# Check services status
docker-compose ps

# View logs
docker-compose logs -f ekyc_api
```

### Manual Installation

```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Setup database
alembic upgrade head

# Download AI models (run once)
python scripts/download_models.py

# Run development server
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

## API Documentation

Once running, access:
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc
- Health Check: http://localhost:8000/health

### Key Endpoints

#### Documents API
```
POST /api/v1/documents/upload - Upload document images
POST /api/v1/documents/verify - Verify document authenticity
GET /api/v1/documents/{document_id} - Get document info
```

#### Face API
```
POST /api/v1/faces/detect - Detect faces in image
POST /api/v1/faces/compare - Compare two faces
POST /api/v1/faces/verify - Verify face against document
```

#### Liveness API
```
POST /api/v1/liveness/check - Check liveness from video
POST /api/v1/liveness/challenge - Generate liveness challenge
```

#### Verification API
```
POST /api/v1/verification/full - Complete eKYC process
GET /api/v1/verification/status/{session_id} - Check status
```

## Configuration

Edit `.env` file for configuration:

### Model Thresholds
```env
FACE_MATCH_THRESHOLD=0.6
LIVENESS_THRESHOLD=0.8
OCR_CONFIDENCE_THRESHOLD=0.7
```

### API Limits
```env
MAX_FILE_SIZE=10485760  # 10MB
MAX_VIDEO_DURATION=30   # seconds
```

## Testing

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=app --cov-report=html

# Run specific test
pytest tests/test_face_service.py -v
```

## Project Structure

```
ekyc-service/
├── app/
│   ├── api/
│   │   └── v1/
│   │       ├── endpoints/
│   │       │   ├── documents.py
│   │       │   ├── faces.py
│   │       │   ├── liveness.py
│   │       │   └── verification.py
│   │       └── router.py
│   ├── core/
│   │   ├── config.py
│   │   ├── database.py
│   │   ├── security.py
│   │   └── logging.py
│   ├── models/
│   │   ├── user.py
│   │   ├── document.py
│   │   └── verification.py
│   ├── schemas/
│   │   ├── document.py
│   │   ├── face.py
│   │   └── verification.py
│   ├── services/
│   │   ├── ocr_service.py
│   │   ├── face_service.py
│   │   ├── liveness_service.py
│   │   ├── storage_service.py
│   │   └── cache_service.py
│   ├── utils/
│   │   ├── image_processing.py
│   │   ├── validators.py
│   │   └── exceptions.py
│   └── main.py
├── tests/
├── alembic/
├── models/
├── logs/
├── requirements.txt
├── Dockerfile
├── docker-compose.yml
└── README.md
```

## License

MIT License

## Support

For issues and questions, please create an issue in the repository.
