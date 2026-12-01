
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas.customer import (
    CustomerCreate,
    CustomerUpdate,
    CustomerResponse
)
from app.services import customer as customer_service


router = APIRouter(
    prefix="/api/customers",
    tags=["Customer Management"]
)


@router.post("/", response_model=CustomerResponse, status_code=201)
def create_customer(
    data: CustomerCreate,
    db: Session = Depends(get_db)
):
    return customer_service.create_customer(db, data)


@router.get("/", response_model=list[CustomerResponse])
def list_customers(
    search: str | None = Query(default=None),
    db: Session = Depends(get_db)
):
    return customer_service.get_customers(db, search)


@router.get("/by-phone/{phone}", response_model=CustomerResponse)
def find_customer_by_phone(
    phone: str,
    db: Session = Depends(get_db)
):
    customer = customer_service.get_customer_by_phone(db, phone)

    if not customer:
        raise HTTPException(
            status_code=404,
            detail="Customer not found"
        )

    return customer


@router.get("/{customer_id}", response_model=CustomerResponse)
def get_customer(
    customer_id: int,
    db: Session = Depends(get_db)
):
    customer = customer_service.get_customer(db, customer_id)

    if not customer:
        raise HTTPException(
            status_code=404,
            detail="Customer not found"
        )

    return customer


@router.put("/{customer_id}", response_model=CustomerResponse)
def update_customer(
    customer_id: int,
    data: CustomerUpdate,
    db: Session = Depends(get_db)
):
    customer = customer_service.get_customer(db, customer_id)

    if not customer:
        raise HTTPException(
            status_code=404,
            detail="Customer not found"
        )

    return customer_service.update_customer(db, customer, data)
