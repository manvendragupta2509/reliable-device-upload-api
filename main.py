from auth import authenticate_device
from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from database import get_db
from models import Device, Bookmark
from schemas import DeviceRegister, DeviceResponse, BookmarkUpload
from security import generate_api_key, hash_api_key

app = FastAPI(
    title="Reliable Device Upload API",
    description="Reliable device uploads and bookmark management",
    version="1.0.0"
)


@app.get("/")
def home():
    return {"message": "Reliable Device Upload API is running"}


@app.get("/health")
def health_check():
    return {"status": "healthy"}

@app.post("/devices/register", response_model=DeviceResponse, status_code=201)
def register_device(
    data: DeviceRegister,
    db: Session = Depends(get_db)
):
    existing_device = db.query(Device).filter(
        Device.device_id == data.device_id
    ).first()

    if existing_device:
        raise HTTPException(
            status_code=409,
            detail="Device already registered"
        )

    api_key = generate_api_key()

    new_device = Device(
        device_id=data.device_id,
        owner_id=data.owner_id,
        api_key_hash=hash_api_key(api_key),
        is_active=True
    )

    try:
        db.add(new_device)
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Device registration conflict"
        )

    return DeviceResponse(
        device_id=data.device_id,
        owner_id=data.owner_id,
        api_key=api_key,
        is_active=True
    )

@app.get("/devices/me")
def get_current_device(
    device: Device = Depends(authenticate_device)
):
    return {
        "device_id": device.device_id,
        "owner_id": device.owner_id,
        "is_active": device.is_active
    }
@app.post("/bookmarks/upload", status_code=201)
def upload_bookmark(
    payload: BookmarkUpload,
    device: Device = Depends(authenticate_device),
    db: Session = Depends(get_db)
):
    bookmark = Bookmark(
        device_id=device.device_id,
        event_id=payload.event_id,
        content=payload.content
    )

    db.add(bookmark)

    try:
        db.commit()
    except IntegrityError:
        db.rollback()

        existing = db.query(Bookmark).filter(
            Bookmark.device_id == device.device_id,
            Bookmark.event_id == payload.event_id
        ).first()

        if existing is None:
            raise HTTPException(
                status_code=500,
                detail="Database integrity error"
            )

        if existing.content != payload.content:
            raise HTTPException(
                status_code=409,
                detail="Event ID already used with different content"
            )

        return {
            "status": "duplicate",
            "event_id": payload.event_id
        }

    return {
        "status": "uploaded",
        "event_id": payload.event_id
    }


@app.get("/bookmarks")
def get_bookmarks(
    device: Device = Depends(authenticate_device),
    db: Session = Depends(get_db)
):
    bookmarks = (
        db.query(Bookmark)
        .filter(Bookmark.device_id == device.device_id)
        .order_by(Bookmark.created_at.desc())
        .all()
    )

    return {
        "device_id": device.device_id,
        "total": len(bookmarks),
        "bookmarks": [
            {
                "event_id": bookmark.event_id,
                "content": bookmark.content,
                "created_at": bookmark.created_at
            }
            for bookmark in bookmarks
        ]
    }

from pathlib import Path
from fastapi.staticfiles import StaticFiles

frontend_path = Path(__file__).resolve().parent / "frontend"

app.mount(
    "/dashboard",
    StaticFiles(directory=str(frontend_path), html=True),
    name="dashboard"
)
import os
from demo_limits import DemoLimitsMiddleware

if os.getenv("PUBLIC_DEMO", "false").lower() == "true":
    app.add_middleware(DemoLimitsMiddleware)