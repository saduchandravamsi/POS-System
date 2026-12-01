
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from app.schemas.sales import BillCancelRequest
from app.database import get_db
from app.models.sales import SalesItem
from app.schemas.sales import (
    SalesBillCreate,
    SalesBillResponse,
    SalesItemCreate,
    SalesItemUpdate,
    BillDiscountUpdate,
    BillFinalizeRequest,
)
from app.services import sales as sales_service


router = APIRouter(
    prefix="/api/sales",
    tags=["Sales Billing"]
)


@router.post("/", response_model=SalesBillResponse, status_code=201)
def create_bill(
    data: SalesBillCreate,
    db: Session = Depends(get_db)
):
    try:
        return sales_service.create_bill(db, data.customer_id)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/", response_model=list[SalesBillResponse])
def list_bills(
    status: str | None = Query(default=None),
    db: Session = Depends(get_db)
):
    return sales_service.list_bills(db, status)


@router.get("/{bill_id}", response_model=SalesBillResponse)
def get_bill(
    bill_id: int,
    db: Session = Depends(get_db)
):
    bill = sales_service.get_bill(db, bill_id)

    if not bill:
        raise HTTPException(status_code=404, detail="Bill not found")

    return bill


@router.post(
    "/{bill_id}/items",
    response_model=SalesBillResponse
)
def add_item(
    bill_id: int,
    data: SalesItemCreate,
    db: Session = Depends(get_db)
):
    bill = sales_service.get_bill(db, bill_id)

    if not bill:
        raise HTTPException(status_code=404, detail="Bill not found")

    try:
        return sales_service.add_bill_item(
            db,
            bill,
            data.product_id,
            data.quantity,
            data.discount_type,
            data.discount_value
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.put(
    "/{bill_id}/items/{item_id}",
    response_model=SalesBillResponse
)
def update_item(
    bill_id: int,
    item_id: int,
    data: SalesItemUpdate,
    db: Session = Depends(get_db)
):
    bill = sales_service.get_bill(db, bill_id)

    if not bill:
        raise HTTPException(status_code=404, detail="Bill not found")

    item = db.query(SalesItem).filter(
        SalesItem.sales_item_id == item_id,
        SalesItem.bill_id == bill_id
    ).first()

    if not item:
        raise HTTPException(status_code=404, detail="Bill item not found")

    try:
        return sales_service.update_bill_item(
            db,
            bill,
            item,
            data.quantity,
            data.discount_type,
            data.discount_value
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.delete("/{bill_id}/items/{item_id}")
def remove_item(
    bill_id: int,
    item_id: int,
    db: Session = Depends(get_db)
):
    bill = sales_service.get_bill(db, bill_id)

    if not bill:
        raise HTTPException(status_code=404, detail="Bill not found")

    item = db.query(SalesItem).filter(
        SalesItem.sales_item_id == item_id,
        SalesItem.bill_id == bill_id
    ).first()

    if not item:
        raise HTTPException(status_code=404, detail="Bill item not found")

    try:
        sales_service.remove_bill_item(db, bill, item)
        return {"message": "Item removed successfully"}
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.patch(
    "/{bill_id}/discount",
    response_model=SalesBillResponse
)
def update_bill_discount(
    bill_id: int,
    data: BillDiscountUpdate,
    db: Session = Depends(get_db)
):
    bill = sales_service.get_bill(db, bill_id)

    if not bill:
        raise HTTPException(status_code=404, detail="Bill not found")

    try:
        return sales_service.apply_bill_discount(
            db,
            bill,
            data.discount_type,
            data.discount_value
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post(
    "/{bill_id}/hold",
    response_model=SalesBillResponse
)
def hold_bill(
    bill_id: int,
    db: Session = Depends(get_db)
):
    bill = sales_service.get_bill(db, bill_id)

    if not bill:
        raise HTTPException(status_code=404, detail="Bill not found")

    try:
        return sales_service.hold_bill(db, bill)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post(
    "/{bill_id}/resume",
    response_model=SalesBillResponse
)
def resume_bill(
    bill_id: int,
    db: Session = Depends(get_db)
):
    bill = sales_service.get_bill(db, bill_id)

    if not bill:
        raise HTTPException(status_code=404, detail="Bill not found")

    try:
        return sales_service.resume_bill(db, bill)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post(
    "/{bill_id}/finalize",
    response_model=SalesBillResponse
)
def finalize_bill(
    bill_id: int,
    data: BillFinalizeRequest,
    db: Session = Depends(get_db)
):
    bill = sales_service.get_bill(db, bill_id)

    if not bill:
        raise HTTPException(status_code=404, detail="Bill not found")

    try:
        return sales_service.finalize_bill(
            db, bill, data.payments
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.post(
    "/{bill_id}/cancel",
    response_model=SalesBillResponse
)
def cancel_bill(
    bill_id: int,
    data: BillCancelRequest,
    db: Session = Depends(get_db)
):
    bill = sales_service.get_bill(db, bill_id)

    if not bill:
        raise HTTPException(
            status_code=404,
            detail="Bill not found"
        )

    try:
        return sales_service.cancel_bill(
            db,
            bill,
            data.reason,
            data.explanation,
            data.pin
        )

    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
