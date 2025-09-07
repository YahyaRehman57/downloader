from typing import Optional, List
from pydantic import BaseModel, HttpUrl

class VideoRequest(BaseModel):
    url: HttpUrl

class InstagramReelResponse(BaseModel):
    url: str
    title: Optional[str]


class YTStreamResponse(BaseModel):
    resolution: str
    has_audio: bool
    url: str


class YTVideoResponse(BaseModel):
    title: str
    streams: List[YTStreamResponse]
    audio: Optional[str]

# General error schema
class ErrorResponse(BaseModel):
    error: str
    detail: str | None = None
