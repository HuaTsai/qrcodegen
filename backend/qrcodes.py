import io
import secrets

import qrcode
from fastapi import APIRouter, HTTPException, Response
from pydantic import HttpUrl
from sqlalchemy import select

from backend.config import settings
from backend.database import SessionDep
from backend.models import QRCode
from backend.schemas import (
    AnalyticsResponse,
    CreateQRCodeRequest,
    CreateQRCodeResponse,
    GetQRCodeResponse,
    QRCodeListItem,
    UpdateQRCodeRequest,
    UpdateQRCodeResponse,
)

router = APIRouter(prefix="/qrcodes", tags=["qrcodes"])


def urlshorter(token: str) -> HttpUrl:
    return HttpUrl(f"{settings.base_url}/r/{token}")


@router.get("", response_model=list[QRCodeListItem])
def list_qrcodes(db: SessionDep) -> list[QRCodeListItem]:
    qrs = db.scalars(
        select(QRCode).where(QRCode.valid.is_(True)).order_by(QRCode.id.desc())
    ).all()
    return [
        QRCodeListItem(
            token=qr.token,
            url=HttpUrl(qr.url),
            short_url=urlshorter(qr.token),
            total_visits=qr.scan_count,
        )
        for qr in qrs
    ]


@router.get("/{token}", response_model=GetQRCodeResponse)
def get_qrcode(token: str, db: SessionDep) -> GetQRCodeResponse:
    qr = db.scalars(select(QRCode).where(QRCode.token == token)).one_or_none()
    if qr is None:
        raise HTTPException(404, "QR code not found")
    if not qr.valid:
        raise HTTPException(410, "QR code is no longer valid")
    return GetQRCodeResponse(token=qr.token, url=HttpUrl(qr.url), short_url=urlshorter(qr.token))


@router.post("/create", response_model=CreateQRCodeResponse)
def create_qrcode(req: CreateQRCodeRequest, db: SessionDep) -> CreateQRCodeResponse:
    qr = db.scalars(select(QRCode).where(QRCode.url == str(req.url))).one_or_none()
    if qr is not None:
        if not qr.valid:  # 之前被軟刪除過 → 復活
            qr.valid = True
            db.commit()
        return CreateQRCodeResponse(
            token=qr.token, url=req.url, short_url=urlshorter(qr.token), valid=qr.valid
        )
    token = secrets.token_urlsafe(settings.token_length)
    db.add(QRCode(url=str(req.url), token=token))
    db.commit()
    return CreateQRCodeResponse(
        token=token, url=req.url, short_url=urlshorter(token), valid=True
    )


@router.patch("/{token}", response_model=UpdateQRCodeResponse)
def update_qrcode(
    token: str, req: UpdateQRCodeRequest, db: SessionDep
) -> UpdateQRCodeResponse:
    qr = db.scalars(select(QRCode).where(QRCode.token == token)).one_or_none()
    if qr is None:
        raise HTTPException(404, "QR code not found")
    qr.url = str(req.new_url)
    db.commit()
    return UpdateQRCodeResponse(url=req.new_url, short_url=urlshorter(qr.token))


@router.delete("/{token}")
def delete_qrcode(token: str, db: SessionDep) -> Response:
    qr = db.scalars(select(QRCode).where(QRCode.token == token)).one_or_none()
    if qr is None:
        raise HTTPException(404, "QR code not found")
    qr.valid = False
    db.commit()
    return Response("OK", status_code=200)


@router.get("/{token}/image")
def get_qrcode_image(token: str, db: SessionDep) -> Response:
    qr = db.scalars(select(QRCode).where(QRCode.token == token)).one_or_none()
    if qr is None:
        raise HTTPException(404, "QR code not found")
    buf = io.BytesIO()
    qrcode.make(qr.url).save(buf, format="PNG")
    return Response(buf.getvalue(), media_type="image/png")


@router.get("/{token}/analytics", response_model=AnalyticsResponse)
def get_qrcode_analytics(token: str, db: SessionDep) -> AnalyticsResponse:
    qr = db.scalars(select(QRCode).where(QRCode.token == token)).one_or_none()
    if qr is None:
        raise HTTPException(404, "QR code not found")

    return AnalyticsResponse(
        token=qr.token,
        url=HttpUrl(qr.url),
        short_url=urlshorter(qr.token),
        total_visits=qr.scan_count,
    )
