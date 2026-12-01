
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas.vendor import (
    VendorCreate,
    VendorUpdate,
    VendorResponse
)
from app.services import vendor as vendor_service


router = APIRouter(
    prefix="/api/vendors",
    tags=["Vendor Management"]
)


@router.post("/", response_model=VendorResponse, status_code=201)
def create_vendor(
    vendor_data: VendorCreate,
    db: Session = Depends(get_db)
):
    return vendor_service.create_vendor(db, vendor_data)


@router.get("/", response_model=list[VendorResponse])
def list_vendors(
    search: str | None = Query(default=None),
    active_only: bool = Query(default=True),
    db: Session = Depends(get_db)
):
    return vendor_service.get_vendors(db, search, active_only)


@router.get("/{vendor_id}", response_model=VendorResponse)
def get_vendor(
    vendor_id: int,
    db: Session = Depends(get_db)
):
    vendor = vendor_service.get_vendor(db, vendor_id)

    if not vendor:
        raise HTTPException(status_code=404, detail="Vendor not found")

    return vendor


@router.put("/{vendor_id}", response_model=VendorResponse)
def update_vendor(
    vendor_id: int,
    vendor_data: VendorUpdate,
    db: Session = Depends(get_db)
):
    vendor = vendor_service.get_vendor(db, vendor_id)

    if not vendor:
        raise HTTPException(status_code=404, detail="Vendor not found")

    return vendor_service.update_vendor(db, vendor, vendor_data)


@router.patch("/{vendor_id}/status", response_model=VendorResponse)
def update_vendor_status(
    vendor_id: int,
    is_active: bool,
    db: Session = Depends(get_db)
):
    vendor = vendor_service.get_vendor(db, vendor_id)

    if not vendor:
        raise HTTPException(status_code=404, detail="Vendor not found")

    return vendor_service.set_vendor_status(db, vendor, is_active)
