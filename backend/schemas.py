from pydantic import BaseModel, HttpUrl


class GetQRCodeResponse(BaseModel):
    token: str
    url: HttpUrl
    short_url: HttpUrl


class CreateQRCodeRequest(BaseModel):
    url: HttpUrl


class CreateQRCodeResponse(BaseModel):
    token: str
    url: HttpUrl
    short_url: HttpUrl
    valid: bool


class UpdateQRCodeRequest(BaseModel):
    new_url: HttpUrl


class UpdateQRCodeResponse(BaseModel):
    url: HttpUrl
    short_url: HttpUrl


class AnalyticsResponse(BaseModel):
    token: str
    url: HttpUrl
    short_url: HttpUrl
    total_visits: int


class QRCodeListItem(BaseModel):
    token: str
    url: HttpUrl
    short_url: HttpUrl
    total_visits: int
