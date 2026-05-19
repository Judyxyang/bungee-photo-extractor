"""
api.py - FastAPI backend for the Bungee Jump Photo Extractor.

Endpoints:
  POST /api/extract        Start extraction job (YouTube URL or file upload)
  GET  /api/job/{job_id}   Poll job status and progress
  GET  /api/photos/{job_id} Get list of extracted photos
  GET  /api/photo/{job_id}/{filename}  Serve a photo file
  POST /api/album/{job_id} Generate PDF album
  GET  /api/album/{job_id}/download   Download PDF album
  POST /api/email/{job_id} Email album to customer
  GET  /health             Health check

Run with:
  uvicorn webapp.api:app --reload --port 8000
"""
import os
import uuid
import asyncio
import shutil
import smtplib
from pathlib import Path
from datetime import date
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email.mime.text import MIMEText
from email import encoders
from typing import Optional
from contextlib import asynccontextmanager

from fastapi import FastAPI, UploadFile, File, Form, BackgroundTasks, HTTPException
from fastapi.responses import FileResponse, JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
import uvicorn

from src.config import AppConfig, AlbumConfig, DetectorConfig, ScoringConfig, SelectionConfig, VideoConfig
from src.video_loader import download_youtube, open_video
from src.pipeline import run_pipeline

JOBS_DIR = Path("jobs")
JOBS_DIR.mkdir(exist_ok=True)

# In-memory job store (use Redis in production)
jobs: dict = {}


@asynccontextmanager
async def lifespan(app: FastAPI):
    print("BungeeAI API starting up...")
    yield
    print("BungeeAI API shutting down...")


app = FastAPI(
    title="BungeeAI Photo Extractor API",
    description="AI-powered bungee jump photo extraction and album generation",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def get_job_dir(job_id: str) -> Path:
    d = JOBS_DIR / job_id
    d.mkdir(exist_ok=True)
    return d


def update_job(job_id: str, **kwargs):
    if job_id in jobs:
        jobs[job_id].update(kwargs)


# ── Background task ───────────────────────────────────────────────────────────
async def run_extraction_job(
    job_id: str,
    video_path: str,
    customer_name: str,
    base_name: str,
    jump_date: str,
    top_portrait: int,
    top_action: int,
    frame_skip: int,
    detector: str,
):
    job_dir = get_job_dir(job_id)

    try:
        update_job(job_id, status="downloading", progress=10,
                   message="Preparing video...")

        cfg = AppConfig(
            video=VideoConfig(frame_skip=frame_skip),
            detector=DetectorConfig(face_backend=detector),
            scoring=ScoringConfig(min_sharpness=60.0, min_face_ratio=0.02),
            selection=SelectionConfig(top_portrait=top_portrait, top_action=top_action),
            album=AlbumConfig(
                customer_name=customer_name,
                base_name=base_name,
                jump_date=jump_date,
            ),
            output_dir=str(job_dir),
        )

        update_job(job_id, status="processing", progress=25,
                   message="Analysing frames...")

        # Run pipeline in thread pool to avoid blocking event loop
        loop = asyncio.get_event_loop()
        result = await loop.run_in_executor(
            None, run_pipeline, video_path, cfg)

        update_job(
            job_id,
            status="complete",
            progress=100,
            message="Done!",
            photos=[os.path.basename(p) for p in result["photos"]],
            album=os.path.basename(result["album"]),
            portrait_count=result["portrait_count"],
            action_count=result["action_count"],
        )

    except Exception as e:
        update_job(job_id, status="error", message=str(e), progress=0)


# ── Routes ────────────────────────────────────────────────────────────────────
@app.get("/health")
async def health():
    return {"status": "ok", "version": "1.0.0"}


@app.post("/api/extract")
async def start_extraction(
    background_tasks: BackgroundTasks,
    youtube_url: Optional[str] = Form(None),
    video_file: Optional[UploadFile] = File(None),
    customer_name: str = Form("Customer"),
    base_name: str = Form("Bungee Location"),
    jump_date: str = Form(str(date.today())),
    top_portrait: int = Form(6),
    top_action: int = Form(4),
    frame_skip: int = Form(5),
    detector: str = Form("opencv"),
):
    if not youtube_url and not video_file:
        raise HTTPException(400, "Provide either youtube_url or video_file")

    job_id = str(uuid.uuid4())[:8]
    job_dir = get_job_dir(job_id)

    jobs[job_id] = {
        "job_id": job_id,
        "status": "queued",
        "progress": 0,
        "message": "Queued",
        "photos": [],
        "album": None,
        "portrait_count": 0,
        "action_count": 0,
        "customer_name": customer_name,
        "base_name": base_name,
        "jump_date": jump_date,
    }

    # Handle video source
    if video_file:
        video_path = str(job_dir / video_file.filename)
        with open(video_path, "wb") as f:
            shutil.copyfileobj(video_file.file, f)
    else:
        # Download YouTube in background
        video_path = str(job_dir / "source_video.mp4")
        try:
            cfg_video = VideoConfig()
            download_youtube(youtube_url, str(job_dir), cfg_video)
        except Exception as e:
            raise HTTPException(400, "Failed to download YouTube video: " + str(e))

    background_tasks.add_task(
        run_extraction_job,
        job_id, video_path,
        customer_name, base_name, jump_date,
        top_portrait, top_action, frame_skip, detector,
    )

    return {"job_id": job_id, "status": "queued"}


@app.get("/api/job/{job_id}")
async def get_job_status(job_id: str):
    if job_id not in jobs:
        raise HTTPException(404, "Job not found")
    return jobs[job_id]


@app.get("/api/photos/{job_id}")
async def list_photos(job_id: str):
    if job_id not in jobs:
        raise HTTPException(404, "Job not found")
    job = jobs[job_id]
    photos = []
    for fname in job.get("photos", []):
        photos.append({
            "filename": fname,
            "url": "/api/photo/{}/{}".format(job_id, fname),
            "type": "portrait" if "portrait" in fname else "action",
            "score": _parse_score(fname),
            "timestamp": _parse_timestamp(fname),
        })
    return {"photos": photos}


@app.get("/api/photo/{job_id}/{filename}")
async def get_photo(job_id: str, filename: str):
    job_dir = get_job_dir(job_id)
    photo_path = job_dir / "best_photos" / filename
    if not photo_path.exists():
        raise HTTPException(404, "Photo not found")
    return FileResponse(str(photo_path), media_type="image/jpeg")


@app.post("/api/album/{job_id}")
async def generate_album_endpoint(job_id: str):
    if job_id not in jobs:
        raise HTTPException(404, "Job not found")
    job = jobs[job_id]
    if job["status"] != "complete":
        raise HTTPException(400, "Job not complete yet")
    album = job.get("album")
    if not album:
        raise HTTPException(400, "No album generated")
    return {"album_url": "/api/album/{}/download".format(job_id)}


@app.get("/api/album/{job_id}/download")
async def download_album(job_id: str):
    if job_id not in jobs:
        raise HTTPException(404, "Job not found")
    job = jobs[job_id]
    album_filename = job.get("album")
    if not album_filename:
        raise HTTPException(404, "Album not found")
    job_dir = get_job_dir(job_id)
    album_path = job_dir / album_filename
    if not album_path.exists():
        raise HTTPException(404, "Album file not found")
    return FileResponse(
        str(album_path),
        media_type="application/pdf",
        filename=album_filename,
    )


@app.post("/api/email/{job_id}")
async def email_album(
    job_id: str,
    customer_email: str = Form(...),
    smtp_host: str = Form("smtp.gmail.com"),
    smtp_port: int = Form(587),
    smtp_user: str = Form(""),
    smtp_password: str = Form(""),
):
    if job_id not in jobs:
        raise HTTPException(404, "Job not found")
    job = jobs[job_id]
    album_filename = job.get("album")
    if not album_filename:
        raise HTTPException(400, "No album to send")

    job_dir = get_job_dir(job_id)
    album_path = job_dir / album_filename

    try:
        msg = MIMEMultipart()
        msg["From"]    = smtp_user
        msg["To"]      = customer_email
        msg["Subject"] = "Your Bungee Jump Memory Album!"

        body = "Hi {}! Thank you for jumping with {}! Please find your memory album attached. Best wishes, {}".format(
            job["customer_name"], job["base_name"], job["base_name"]).format(
            job["customer_name"], job["base_name"], job["base_name"])
        msg.attach(MIMEText(body, "plain"))

        with open(album_path, "rb") as f:
            part = MIMEBase("application", "octet-stream")
            part.set_payload(f.read())
            encoders.encode_base64(part)
            part.add_header("Content-Disposition",
                            "attachment; filename={}".format(album_filename))
            msg.attach(part)

        with smtplib.SMTP(smtp_host, smtp_port) as server:
            server.starttls()
            server.login(smtp_user, smtp_password)
            server.send_message(msg)

        return {"message": "Album sent to " + customer_email}
    except Exception as e:
        raise HTTPException(500, "Email failed: " + str(e))


def _parse_score(filename: str) -> float:
    try:
        return float(filename.split("score")[1].replace(".jpg", ""))
    except Exception:
        return 0.0


def _parse_timestamp(filename: str) -> str:
    try:
        return filename.split("_t")[1].split("s_")[0] + "s"
    except Exception:
        return "?"


if __name__ == "__main__":
    uvicorn.run("webapp.api:app", host="0.0.0.0", port=8000, reload=True)
