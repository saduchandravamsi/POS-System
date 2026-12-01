
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from app.schemas.security import PurchaseCancelRequest
from app.database import get_db
from app.models.purchase import PurchaseItem
from app.schemas.purchase import (
    PurchaseInvoiceCreate,
    PurchaseInvoiceResponse,
    PurchaseItemCreate,
    PurchaseItemUpdate,
    PurchaseItemResponse
)
from app.services import purchase as purchase_service


router = APIRouter(
    prefix="/api/purchases",
    tags=["Purchase Management"]
)


@router.post(
    "/",
    response_model=PurchaseInvoiceResponse,
    status_code=201
)
def create_purchase_invoice(
    data: PurchaseInvoiceCreate,
    db: Session = Depends(get_db)
):
    try:
        return purchase_service.create_invoice(db, data)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/", response_model=list[PurchaseInvoiceResponse])
def list_purchase_invoices(
    status: str | None = Query(default=None),
    db: Session = Depends(get_db)
):
    return purchase_service.list_invoices(db, status)


@router.get("/{purchase_id}", response_model=PurchaseInvoiceResponse)
def get_purchase_invoice(
    purchase_id: int,
    db: Session = Depends(get_db)
):
    invoice = purchase_service.get_invoice(db, purchase_id)

    if not invoice:
        raise HTTPException(status_code=404, detail="Purchase invoice not found")

    return invoice


@router.post(
    "/{purchase_id}/items",
    response_model=PurchaseItemResponse,
    status_code=201
)
def add_purchase_item(
    purchase_id: int,
    data: PurchaseItemCreate,
    db: Session = Depends(get_db)
):
    invoice = purchase_service.get_invoice(db, purchase_id)

    if not invoice:
        raise HTTPException(status_code=404, detail="Purchase invoice not found")

    try:
        return purchase_service.add_purchase_item(db, invoice, data)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.put(
    "/{purchase_id}/items/{item_id}",
    response_model=PurchaseItemResponse
)
def update_purchase_item(
    purchase_id: int,
    item_id: int,
    data: PurchaseItemUpdate,
    db: Session = Depends(get_db)
):
    invoice = purchase_service.get_invoice(db, purchase_id)

    if not invoice:
        raise HTTPException(status_code=404, detail="Purchase invoice not found")

    item = db.query(PurchaseItem).filter(
        PurchaseItem.purchase_item_id == item_id,
        PurchaseItem.purchase_id == purchase_id
    ).first()

    if not item:
        raise HTTPException(status_code=404, detail="Purchase item not found")

    try:
        return purchase_service.update_purchase_item(
            db, invoice, item, data
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.delete("/{purchase_id}/items/{item_id}")
def delete_purchase_item(
    purchase_id: int,
    item_id: int,
    db: Session = Depends(get_db)
):
    invoice = purchase_service.get_invoice(db, purchase_id)

    if not invoice:
        raise HTTPException(status_code=404, detail="Purchase invoice not found")

    item = db.query(PurchaseItem).filter(
        PurchaseItem.purchase_item_id == item_id,
        PurchaseItem.purchase_id == purchase_id
    ).first()

    if not item:
        raise HTTPException(status_code=404, detail="Purchase item not found")

    try:
        purchase_service.delete_purchase_item(db, invoice, item)
        return {"message": "Purchase item deleted successfully"}
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post(
    "/{purchase_id}/confirm",
    response_model=PurchaseInvoiceResponse
)
def confirm_purchase_invoice(
    purchase_id: int,
    db: Session = Depends(get_db)
):
    invoice = purchase_service.get_invoice(db, purchase_id)

    if not invoice:
        raise HTTPException(status_code=404, detail="Purchase invoice not found")

    try:
        return purchase_service.confirm_invoice(db, invoice)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/{purchase_id}/cancel")
def cancel_purchase_invoice(
    purchase_id: int,
    data: PurchaseCancelRequest,
    db: Session = Depends(get_db)
):
    try:
        return purchase_service.cancel_invoice(
            db,
            purchase_id,
            data.pin,
            data.reason
        )

    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
