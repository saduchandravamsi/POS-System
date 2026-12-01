
from decimal import Decimal, ROUND_HALF_UP

from sqlalchemy.orm import Session, joinedload
from sqlalchemy.exc import IntegrityError
from datetime import datetime

from app.core.security import verify_pos_pin
from app.services.audit import record_audit
from app.models.inventory import InventoryMovement
from app.models.vendor import Vendor
from app.models.product import Product
from app.models.purchase import PurchaseInvoice, PurchaseItem
from app.models.inventory import InventoryMovement
from app.schemas.purchase import (
    PurchaseInvoiceCreate,
    PurchaseItemCreate,
    PurchaseItemUpdate
)


def money(value):
    return Decimal(str(value)).quantize(
        Decimal("0.01"), rounding=ROUND_HALF_UP
    )


def get_invoice(db: Session, purchase_id: int):
    return (
        db.query(PurchaseInvoice)
        .options(joinedload(PurchaseInvoice.items))
        .filter(PurchaseInvoice.purchase_id == purchase_id)
        .first()
    )


def create_invoice(db: Session, data: PurchaseInvoiceCreate):
    vendor = db.query(Vendor).filter(
        Vendor.vendor_id == data.vendor_id,
        Vendor.is_active.is_(True)
    ).first()

    if not vendor:
        raise ValueError("Active vendor not found")

    duplicate = db.query(PurchaseInvoice).filter(
        PurchaseInvoice.vendor_id == data.vendor_id,
        PurchaseInvoice.invoice_number == data.invoice_number
    ).first()

    if duplicate:
        raise ValueError(
            "This invoice number already exists for this vendor"
        )

    invoice = PurchaseInvoice(
        vendor_id=data.vendor_id,
        invoice_number=data.invoice_number.strip(),
        invoice_date=data.invoice_date,
        status="draft"
    )

    db.add(invoice)

    try:
        db.commit()
        db.refresh(invoice)
        return get_invoice(db, invoice.purchase_id)
    except IntegrityError:
        db.rollback()
        raise ValueError("Duplicate vendor invoice number")


def calculate_item_values(
    quantity: int,
    purchase_cost: Decimal,
    gst_percent: Decimal
):
    base_amount = money(Decimal(quantity) * purchase_cost)

    gst_amount = money(
        base_amount * gst_percent / Decimal("100")
    )

    total = money(base_amount + gst_amount)

    return base_amount, gst_amount, total


def add_purchase_item(
    db: Session,
    invoice: PurchaseInvoice,
    data: PurchaseItemCreate
):
    if invoice.status != "draft":
        raise ValueError("Only draft invoices can be modified")

    product = db.query(Product).filter(
        Product.product_id == data.product_id,
        Product.is_active.is_(True)
    ).first()

    if not product:
        raise ValueError("Active product not found")

    base, gst, total = calculate_item_values(
        data.quantity,
        data.purchase_cost,
        data.gst_percent
    )

    suggested_price = None

    if data.margin_percent is not None:
        suggested_price = money(
            data.purchase_cost *
            (Decimal("1") + data.margin_percent / Decimal("100"))
        )

    item = PurchaseItem(
        purchase_id=invoice.purchase_id,
        product_id=product.product_id,
        quantity=data.quantity,
        purchase_cost=data.purchase_cost,
        gst_percent=data.gst_percent,
        gst_amount=gst,
        line_total=total,
        margin_percent=data.margin_percent,
        suggested_selling_price=suggested_price,
        approved_selling_price=data.approved_selling_price
    )

    db.add(item)
    recalculate_invoice(db, invoice)

    db.commit()
    db.refresh(item)

    return item


def recalculate_invoice(db: Session, invoice: PurchaseInvoice):
    items = db.query(PurchaseItem).filter(
        PurchaseItem.purchase_id == invoice.purchase_id
    ).all()

    subtotal = Decimal("0.00")
    gst_total = Decimal("0.00")

    for item in items:
        base, gst, total = calculate_item_values(
            item.quantity,
            item.purchase_cost,
            item.gst_percent
        )

        item.gst_amount = gst
        item.line_total = total

        subtotal += base
        gst_total += gst

    invoice.subtotal = money(subtotal)
    invoice.gst_amount = money(gst_total)
    invoice.total_amount = money(subtotal + gst_total)


def update_purchase_item(
    db: Session,
    invoice: PurchaseInvoice,
    item: PurchaseItem,
    data: PurchaseItemUpdate
):
    if invoice.status != "draft":
        raise ValueError("Only draft invoices can be modified")

    updates = data.model_dump(exclude_unset=True)

    for field, value in updates.items():
        setattr(item, field, value)

    base, gst, total = calculate_item_values(
        item.quantity,
        item.purchase_cost,
        item.gst_percent
    )

    item.gst_amount = gst
    item.line_total = total

    if item.margin_percent is not None:
        item.suggested_selling_price = money(
            item.purchase_cost *
            (Decimal("1") + item.margin_percent / Decimal("100"))
        )
    else:
        item.suggested_selling_price = None

    recalculate_invoice(db, invoice)

    db.commit()
    db.refresh(item)

    return item


def delete_purchase_item(
    db: Session,
    invoice: PurchaseInvoice,
    item: PurchaseItem
):
    if invoice.status != "draft":
        raise ValueError("Only draft invoices can be modified")

    db.delete(item)
    db.flush()

    recalculate_invoice(db, invoice)

    db.commit()


def confirm_invoice(db: Session, invoice: PurchaseInvoice):
    if invoice.status != "draft":
        raise ValueError("Only draft invoices can be confirmed")

    items = db.query(PurchaseItem).filter(
        PurchaseItem.purchase_id == invoice.purchase_id
    ).all()

    if not items:
        raise ValueError("Cannot confirm an empty purchase invoice")

    for item in items:
        product = db.query(Product).filter(
            Product.product_id == item.product_id
        ).with_for_update().first()

        if not product:
            raise ValueError("Product not found")

        # Approved selling price is optional.
        # Never overwrite the current selling price automatically.
        if item.approved_selling_price is not None:
            product.current_selling_price = item.approved_selling_price

        product.current_purchase_cost = item.purchase_cost

        movement = InventoryMovement(
            product_id=item.product_id,
            purchase_id=invoice.purchase_id,
            movement_type="PURCHASE_IN",
            quantity=item.quantity
        )

        db.add(movement)

    invoice.status = "confirmed"
    invoice.confirmed_at = __import__("datetime").datetime.utcnow()

    db.commit()
    db.refresh(invoice)

    return get_invoice(db, invoice.purchase_id)


def list_invoices(db: Session, status: str | None = None):
    query = db.query(PurchaseInvoice).options(
        joinedload(PurchaseInvoice.items)
    )

    if status:
        query = query.filter(PurchaseInvoice.status == status)

    return query.order_by(
        PurchaseInvoice.purchase_id.desc()
    ).all()
def cancel_invoice(
    db: Session,
    purchase_id: int,
    pin: str,
    reason: str
):
    invoice = get_invoice(db, purchase_id)

    if not invoice:
        raise ValueError("Purchase invoice not found")

    if invoice.status != "confirmed":
        raise ValueError("Only confirmed purchase invoices can be cancelled")

    if not verify_pos_pin(pin):
        raise ValueError("Invalid security PIN")

    if not reason.strip():
        raise ValueError("Cancellation reason is required")

    try:
        for item in invoice.items:
            # Calculate stock currently available for this product.
            movements = (
                db.query(InventoryMovement)
                .filter(
                    InventoryMovement.product_id == item.product_id
                )
                .all()
            )

            stock = 0

            for movement in movements:
                if movement.movement_type in (
                    "PURCHASE_IN", "SALE_CANCEL"
                ):
                    stock += movement.quantity
                elif movement.movement_type in (
                    "SALE_OUT", "PURCHASE_CANCEL"
                ):
                    stock -= movement.quantity

            if stock < item.quantity:
                raise ValueError(
                    f"Cannot cancel invoice: insufficient remaining "
                    f"stock for product {item.product_id}"
                )

        for item in invoice.items:
            db.add(
                InventoryMovement(
                    product_id=item.product_id,
                    purchase_id=invoice.purchase_id,
                    movement_type="PURCHASE_CANCEL",
                    quantity=item.quantity
                )
            )

        invoice.status = "cancelled"
        invoice.cancelled_at = datetime.utcnow()
        invoice.cancellation_reason = reason.strip()

        record_audit(
            db=db,
            action="PURCHASE_INVOICE_CANCELLED",
            entity_type="PURCHASE_INVOICE",
            entity_id=invoice.purchase_id,
            reason=reason.strip(),
            details=f"Cancelled invoice {invoice.invoice_number}"
        )

        db.commit()
        return get_invoice(db, invoice.purchase_id)

    except Exception:
        db.rollback()
        raise
