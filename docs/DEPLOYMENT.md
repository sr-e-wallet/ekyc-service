# Deployment Guide

## Prerequisites

- Docker and Docker Compose
- Python 3.10+
- PostgreSQL 15+
- Redis 7+
- MinIO server

## Environment Setup

1. **Clone repository:**
```bash
git clone <repository-url>
cd ekyc-service
```

2. **Create environment file:**
```bash
cp .env.example .env
```

3. **Edit .env file with your configurations:**
```bash
nano .env
```

Update these critical settings:
- `SECRET_KEY`: Generate a secure key
- `DATABASE_URL`: Your PostgreSQL connection
- `REDIS_URL`: Your Redis connection
- `MINIO_*`: MinIO credentials

## Docker Deployment

### Quick Start

```bash
# Start all services
docker-compose up -d

# View logs
docker-compose logs -f ekyc_api

# Stop services
docker-compose down
```

### Build and Deploy

```bash
# Build image
docker build -t ekyc-service:latest .

# Run container
docker run -d \
  --name ekyc-api \
  -p 8000:8000 \
  --env-file .env \
  ekyc-service:latest
```

## Manual Deployment

### 1. Install Dependencies

```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install packages
pip install -r requirements.txt
```

### 2. Download AI Models

```bash
python scripts/download_models.py
```

This will download:
- PaddleOCR models (~200MB)
- InsightFace models (~500MB)

### 3. Initialize Database

```bash
# Create database
createdb ekyc_db

# Run migrations
alembic upgrade head

# Or use init script
python scripts/init_db.py
```

### 4. Start Services

**Development:**
```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

**Production:**
```bash
gunicorn app.main:app \
  --workers 4 \
  --worker-class uvicorn.workers.UvicornWorker \
  --bind 0.0.0.0:8000 \
  --access-logfile - \
  --error-logfile -
```

## Production Considerations

### 1. Security

- Use HTTPS/TLS certificates
- Set strong `SECRET_KEY`
- Enable authentication
- Implement rate limiting
- Use firewall rules

### 2. Performance

- Enable GPU for AI models (if available)
- Use Redis for caching
- Configure database connection pool
- Use CDN for static files
- Enable compression

### 3. Monitoring

- Setup logging aggregation
- Configure health checks
- Monitor resource usage
- Setup alerts

### 4. Backup

- Regular database backups
- Storage backup (MinIO)
- Model files backup

## Nginx Configuration

```nginx
server {
    listen 80;
    server_name your-domain.com;

    client_max_body_size 20M;

    location / {
        proxy_pass http://localhost:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

## Systemd Service

Create `/etc/systemd/system/ekyc.service`:

```ini
[Unit]
Description=eKYC Service
After=network.target

[Service]
Type=notify
User=www-data
Group=www-data
WorkingDirectory=/opt/ekyc-service
Environment="PATH=/opt/ekyc-service/venv/bin"
ExecStart=/opt/ekyc-service/venv/bin/gunicorn app.main:app \
  --workers 4 \
  --worker-class uvicorn.workers.UvicornWorker \
  --bind 0.0.0.0:8000

[Install]
WantedBy=multi-user.target
```

Enable and start:
```bash
sudo systemctl enable ekyc
sudo systemctl start ekyc
```

## Troubleshooting

### Models Not Loading
```bash
# Re-download models
python scripts/download_models.py

# Check model paths
ls -la models/
```

### Database Connection Issues
```bash
# Test connection
psql postgresql://user:pass@host:5432/dbname

# Check logs
docker-compose logs postgres
```

### Out of Memory
- Reduce number of workers
- Enable swap
- Use GPU for inference
- Increase server memory

## Scaling

### Horizontal Scaling

1. Use load balancer (Nginx/HAProxy)
2. Run multiple API instances
3. Use shared storage (S3/MinIO cluster)
4. Use managed PostgreSQL
5. Use Redis cluster

### Vertical Scaling

1. Increase CPU cores
2. Add more RAM
3. Use GPU for AI inference
4. Use SSD storage
