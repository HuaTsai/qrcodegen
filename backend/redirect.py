from fastapi import APIRouter, HTTPException
from fastapi.responses import RedirectResponse
from sqlalchemy import select

from backend.database import SessionDep
from backend.models import QRCode

router = APIRouter(tags=["redirect"])


@router.get("/r/{token}")
def redirect(token: str, db: SessionDep) -> RedirectResponse:
    qr = db.scalars(select(QRCode).where(QRCode.token == token)).one_or_none()
    if qr is None:
        raise HTTPException(404, "QR code not found")
    if not qr.valid:
        raise HTTPException(410, "QR code is no longer valid")
    qr.scan_count += 1
    db.commit()
    return RedirectResponse(url=qr.url, status_code=302)
