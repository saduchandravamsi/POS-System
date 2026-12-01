
from sqlalchemy.orm import Session
from sqlalchemy import or_

from app.models.product import Product
from app.schemas.product import ProductCreate, ProductUpdate


def generate_product_code(db: Session) -> str:
    last_product = (
        db.query(Product)
        .order_by(Product.product_id.desc())
        .first()
    )

    next_number = (last_product.product_id + 1) if last_product else 1
    return f"SAR{next_number:04d}"


def create_product(db: Session, product_data: ProductCreate):
    product_code = generate_product_code(db)

    product = Product(
        product_code=product_code,
        barcode_value=product_code,
        current_purchase_cost=0,
        **product_data.model_dump()
    )

    db.add(product)
    db.commit()
    db.refresh(product)

    return product


def get_products(
    db: Session,
    search: str | None = None,
    active_only: bool = True
):
    query = db.query(Product)

    if active_only:
        query = query.filter(Product.is_active.is_(True))

    if search:
        term = f"%{search.strip()}%"
        query = query.filter(
            or_(
                Product.product_name.ilike(term),
                Product.product_code.ilike(term),
                Product.barcode_value.ilike(term)
            )
        )

    return query.order_by(Product.product_id.desc()).all()


def get_product(db: Session, product_id: int):
    return db.query(Product).filter(
        Product.product_id == product_id
    ).first()


def update_product(
    db: Session,
    product: Product,
    product_data: ProductUpdate
):
    updates = product_data.model_dump(exclude_unset=True)

    for field, value in updates.items():
        setattr(product, field, value)

    db.commit()
    db.refresh(product)

    return product


def set_product_status(
    db: Session,
    product: Product,
    is_active: bool
):
    product.is_active = is_active

    db.commit()
    db.refresh(product)

    return product
