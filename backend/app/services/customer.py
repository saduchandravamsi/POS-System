
from sqlalchemy.orm import Session
from sqlalchemy import or_

from app.models.customer import Customer
from app.schemas.customer import CustomerCreate, CustomerUpdate


def generate_customer_code(db: Session) -> str:
    last_customer = (
        db.query(Customer)
        .order_by(Customer.customer_id.desc())
        .first()
    )

    next_number = (
        last_customer.customer_id + 1
        if last_customer else 1
    )

    return f"CUS{next_number:04d}"


def create_customer(db: Session, data: CustomerCreate):
    customer = Customer(
        customer_code=generate_customer_code(db),
        **data.model_dump()
    )

    db.add(customer)
    db.commit()
    db.refresh(customer)

    return customer


def get_customers(
    db: Session,
    search: str | None = None
):
    query = db.query(Customer)

    if search:
        term = f"%{search.strip()}%"
        query = query.filter(
            or_(
                Customer.customer_name.ilike(term),
                Customer.customer_code.ilike(term),
                Customer.phone.ilike(term)
            )
        )

    return query.order_by(Customer.customer_id.desc()).all()


def get_customer(db: Session, customer_id: int):
    return db.query(Customer).filter(
        Customer.customer_id == customer_id
    ).first()


def get_customer_by_phone(db: Session, phone: str):
    return (
        db.query(Customer)
        .filter(Customer.phone == phone)
        .order_by(Customer.customer_id.desc())
        .first()
    )


def update_customer(
    db: Session,
    customer: Customer,
    data: CustomerUpdate
):
    updates = data.model_dump(exclude_unset=True)

    for field, value in updates.items():
        setattr(customer, field, value)

    db.commit()
    db.refresh(customer)

    return customer


def delete_customer(db: Session, customer: Customer):
    # Customers linked to bills should not be physically deleted.
    if customer.sales_bills:
        raise ValueError(
            "This customer has billing history and cannot be deleted"
        )

    db.delete(customer)
    db.commit()
