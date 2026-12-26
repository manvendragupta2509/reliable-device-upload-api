
from pydantic import BaseModel, Field


class DeviceRegister(BaseModel):
    device_id: str = Field(min_length=1, max_length=100)
    owner_id: str = Field(min_length=1, max_length=100)


class DeviceResponse(BaseModel):
    device_id: str
    owner_id: str
    api_key: str
    is_active: bool
class BookmarkUpload(BaseModel):
    event_id: str = Field(min_length=1, max_length=100)
    content: str = Field(min_length=1)