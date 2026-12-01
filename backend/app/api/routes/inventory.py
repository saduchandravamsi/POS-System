
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas.inventory import InventoryResponse
from app.services import inventory as inventory_service


router = APIRouter(
    prefix="/api/inventory",
    tags=["Inventory"]
)


@router.get("/search", response_model=list[InventoryResponse])
def search_inventory(
    search: str = Query(..., min_length=1),
    db: Session = Depends(get_db)
):
    try:
        return inventory_service.search_inventory(db, search)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/", response_model=list[InventoryResponse])
def get_inventory(db: Session = Depends(get_db)):
    return inventory_service.get_all_inventory(db)


@router.get("/{product_id}", response_model=InventoryResponse)
def get_product_stock(
    product_id: int,
    db: Session = Depends(get_db)
):
    result = inventory_service.get_product_stock(db, product_id)

    if not result:
        raise HTTPException(
            status_code=404,
            detail="Active product not found"
        )

    return result
