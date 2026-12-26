
from fastapi import Depends, Header, HTTPException
from sqlalchemy.orm import Session

from database import get_db
from models import Device
from security import verify_api_key


def authenticate_device(
    x_device_id: str = Header(...),
    x_api_key: str = Header(...),
    db: Session = Depends(get_db)
):
    device = db.query(Device).filter(
        Device.device_id == x_device_id
    ).first()

    if not device:
        raise HTTPException(
            status_code=401,
            detail="Invalid device credentials"
        )

    if not verify_api_key(x_api_key, device.api_key_hash):
        raise HTTPException(
            status_code=401,
            detail="Invalid device credentials"
        )

    if not device.is_active:
        raise HTTPException(
            status_code=403,
            detail="Device is inactive"
        )

    return device
