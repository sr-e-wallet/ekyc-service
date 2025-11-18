# Models directory
# AI model files will be stored here

## Directory Structure

```
models/
├── ocr/              # PaddleOCR models
├── insightface/      # InsightFace models
└── liveness/         # Liveness detection models
```

## Download Models

Run the following command to download required models:

```bash
python scripts/download_models.py
```

This will download:
- PaddleOCR Vietnamese and English models (~200MB)
- InsightFace buffalo_l model (~500MB)

## Model Details

### PaddleOCR
- **Purpose**: Document text extraction
- **Languages**: Vietnamese (vi), English (en)
- **Size**: ~200MB
- **License**: Apache 2.0

### InsightFace
- **Purpose**: Face detection and recognition
- **Model**: buffalo_l
- **Size**: ~500MB
- **License**: MIT

### Custom Liveness Model
- **Purpose**: Liveness detection and anti-spoofing
- **Implementation**: OpenCV-based
- **Size**: N/A (rule-based)

## Note

Model files are excluded from git (.gitignore).
Download them before running the application.
