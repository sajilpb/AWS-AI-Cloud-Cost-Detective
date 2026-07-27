import asyncio
import uuid

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from database import get_db
from models import Scan, User
from schemas import ScanCreateRequest, ScanResponse
from security import get_current_user
from services.scan_service import execute_scan

router = APIRouter(prefix="/api/scans", tags=["scans"])


@router.post("", response_model=ScanResponse, status_code=status.HTTP_202_ACCEPTED)
async def create_scan(
    payload: ScanCreateRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Scan:
    scan = Scan(user_id=user.id, resource_group=payload.resource_group, status="pending")
    db.add(scan)
    db.commit()
    db.refresh(scan)

    # Runs independently of the request/response cycle; progress streams over the scan's
    # WebSocket connection (see routers/ws.py) and the final report lands in the DB.
    asyncio.create_task(execute_scan(scan.id, payload.resource_group))

    return scan


@router.get("", response_model=list[ScanResponse])
def list_scans(user: User = Depends(get_current_user), db: Session = Depends(get_db)) -> list[Scan]:
    return (
        db.query(Scan)
        .filter(Scan.user_id == user.id)
        .order_by(Scan.created_at.desc())
        .all()
    )


@router.get("/{scan_id}", response_model=ScanResponse)
def get_scan(
    scan_id: uuid.UUID,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Scan:
    scan = db.get(Scan, scan_id)
    if scan is None or scan.user_id != user.id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Scan not found")
    return scan
