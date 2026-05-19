# BungeeAI Web App

## Architecture

```
Browser (React frontend)
        |
        | HTTP / REST API
        v
FastAPI backend (webapp/api.py)
        |
        v
AI Pipeline (src/pipeline.py)
        |
        +---> best_photos/ (JPEG files)
        +---> album_Name.pdf
```

## Quick Start

### 1. Install dependencies
```powershell
pip install fastapi uvicorn python-multipart aiofiles
```

### 2. Start the server
```powershell
python webapp/run.py
```

Server runs at: http://127.0.0.1:8000
API docs at:    http://127.0.0.1:8000/docs

### 3. Test the API
Open http://127.0.0.1:8000/docs in your browser for the
interactive Swagger UI — you can test every endpoint there.

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | /health | Health check |
| POST | /api/extract | Start extraction job |
| GET | /api/job/{id} | Poll job progress |
| GET | /api/photos/{id} | List extracted photos |
| GET | /api/photo/{id}/{file} | Download a photo |
| GET | /api/album/{id}/download | Download PDF album |
| POST | /api/email/{id} | Email album to customer |

## Example: Start a job via curl
```bash
curl -X POST http://localhost:8000/api/extract   -F "youtube_url=https://www.youtube.com/watch?v=VYBbm9fhbgw"   -F "customer_name=Judy"   -F "base_name=Whistler Bungee"   -F "jump_date=2024-06-15"   -F "top_portrait=6"   -F "top_action=4"
```

## Job Status Flow
```
queued -> downloading -> processing -> complete
                                    -> error
```

## Frontend Integration
The frontend polls GET /api/job/{id} every 2 seconds until
status == "complete", then loads photos from /api/photos/{id}.

## Email Setup
To enable email, configure SMTP settings in the request:
- smtp_host: your mail server (e.g. smtp.gmail.com)
- smtp_port: 587 (TLS)
- smtp_user: your email address
- smtp_password: your app password (Gmail: Settings > App passwords)
