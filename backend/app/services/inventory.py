
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.models.product import Product
from app.models.inventory import InventoryMovement


def calculate_available_stock(db: Session, product_id: int) -> int:
    movements = (
        db.query(
            InventoryMovement.movement_type,
            func.coalesce(func.sum(InventoryMovement.quantity), 0)
        )
        .filter(InventoryMovement.product_id == product_id)
        .group_by(InventoryMovement.movement_type)
        .all()
    )

    stock = 0

    for movement_type, quantity in movements:
        if movement_type in ("PURCHASE_IN", "SALE_CANCEL"):
            stock += int(quantity)

        elif movement_type in ("SALE_OUT", "PURCHASE_CANCEL"):
            stock -= int(quantity)

    return stock


def get_inventory_item(db: Session, product: Product):
    return {
        "product_id": product.product_id,
        "product_code": product.product_code,
        "product_name": product.product_name,
        "barcode_value": product.barcode_value,
        "current_selling_price": product.current_selling_price,
        "gst_percent": product.gst_percent,
        "available_quantity": calculate_available_stock(
            db, product.product_id
        ),
        "is_active": product.is_active,
    }


def search_inventory(db: Session, search: str):
    search = search.strip()

    if not search:
        raise ValueError("Enter a barcode, product code or product name")

    products = (
        db.query(Product)
        .filter(
            Product.is_active.is_(True),
            (
                Product.barcode_value == search
            ) | (
                Product.product_code.ilike(f"%{search}%")
            ) | (
                Product.product_name.ilike(f"%{search}%")
            )
        )
        .order_by(Product.product_name.asc())
        .limit(50)
        .all()
    )

    return [
        get_inventory_item(db, product)
        for product in products
    ]


def get_all_inventory(db: Session):
    products = (
        db.query(Product)
        .filter(Product.is_active.is_(True))
        .order_by(Product.product_name.asc())
        .all()
    )

    return [
        get_inventory_item(db, product)
        for product in products
    ]


def get_product_stock(db: Session, product_id: int):
    product = db.query(Product).filter(
        Product.product_id == product_id,
        Product.is_active.is_(True)
    ).first()

    if not product:
        return None

    return get_inventory_item(db, product)
