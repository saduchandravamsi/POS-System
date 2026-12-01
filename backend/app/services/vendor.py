
from sqlalchemy.orm import Session
from sqlalchemy import or_

from app.models.vendor import Vendor
from app.schemas.vendor import VendorCreate, VendorUpdate


def generate_vendor_code(db: Session) -> str:
    last_vendor = (
        db.query(Vendor)
        .order_by(Vendor.vendor_id.desc())
        .first()
    )

    next_number = (last_vendor.vendor_id + 1) if last_vendor else 1

    return f"VEN{next_number:04d}"


def create_vendor(db: Session, vendor_data: VendorCreate):
    vendor = Vendor(
        vendor_code=generate_vendor_code(db),
        **vendor_data.model_dump()
    )

    db.add(vendor)
    db.commit()
    db.refresh(vendor)

    return vendor


def get_vendors(
    db: Session,
    search: str | None = None,
    active_only: bool = True
):
    query = db.query(Vendor)

    if active_only:
        query = query.filter(Vendor.is_active.is_(True))

    if search:
        term = f"%{search.strip()}%"
        query = query.filter(
            or_(
                Vendor.firm_name.ilike(term),
                Vendor.vendor_code.ilike(term),
                Vendor.phone.ilike(term)
            )
        )

    return query.order_by(Vendor.vendor_id.desc()).all()


def get_vendor(db: Session, vendor_id: int):
    return db.query(Vendor).filter(
        Vendor.vendor_id == vendor_id
    ).first()


def update_vendor(
    db: Session,
    vendor: Vendor,
    vendor_data: VendorUpdate
):
    updates = vendor_data.model_dump(exclude_unset=True)

    for field, value in updates.items():
        setattr(vendor, field, value)

    db.commit()
    db.refresh(vendor)

    return vendor


def set_vendor_status(
    db: Session,
    vendor: Vendor,
    is_active: bool
):
    vendor.is_active = is_active

    db.commit()
    db.refresh(vendor)

    return vendor
