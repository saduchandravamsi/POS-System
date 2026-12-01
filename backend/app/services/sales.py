
from datetime import datetime
from decimal import Decimal, ROUND_HALF_UP

from sqlalchemy.orm import Session, joinedload
from sqlalchemy import func

from app.models.sales import SalesBill, SalesItem, BillPayment
from app.models.product import Product
from app.models.customer import Customer
from app.models.inventory import InventoryMovement
from app.core.security import verify_pos_pin
from app.services.audit import record_audit

CENT = Decimal("0.01")


def money(value):
    return Decimal(str(value)).quantize(
        CENT, rounding=ROUND_HALF_UP
    )


def get_bill(db: Session, bill_id: int):
    return (
        db.query(SalesBill)
        .options(
            joinedload(SalesBill.items),
            joinedload(SalesBill.payments)
        )
        .filter(SalesBill.bill_id == bill_id)
        .first()
    )


def get_available_stock(db: Session, product_id: int) -> int:
    movements = (
        db.query(
            InventoryMovement.movement_type,
            func.sum(InventoryMovement.quantity)
        )
        .filter(InventoryMovement.product_id == product_id)
        .group_by(InventoryMovement.movement_type)
        .all()
    )

    stock = 0

    for movement_type, quantity in movements:
        if movement_type in ("PURCHASE_IN", "SALE_CANCEL"):
            stock += quantity
        elif movement_type in ("SALE_OUT", "PURCHASE_CANCEL"):
            stock -= quantity

    return stock


def create_bill(db: Session, customer_id: int | None = None):
    if customer_id is not None:
        customer = db.query(Customer).filter(
            Customer.customer_id == customer_id
        ).first()

        if not customer:
            raise ValueError("Customer not found")

    bill = SalesBill(
        customer_id=customer_id,
        status="draft"
    )

    db.add(bill)
    db.commit()
    db.refresh(bill)

    return get_bill(db, bill.bill_id)


def calculate_discount(
    base_amount: Decimal,
    discount_type: str,
    discount_value: Decimal
):
    if discount_type == "percentage":
        if discount_value > 100:
            raise ValueError("Discount percentage cannot exceed 100")

        return money(base_amount * discount_value / Decimal("100"))

    if discount_value > base_amount:
        raise ValueError("Discount cannot exceed item amount")

    return money(discount_value)


def recalculate_bill(db: Session, bill: SalesBill):
    items = db.query(SalesItem).filter(
        SalesItem.bill_id == bill.bill_id
    ).all()

    subtotal = Decimal("0.00")
    item_discount = Decimal("0.00")
    item_taxable_values = []

    for item in items:
        base = money(item.unit_selling_price * item.quantity)

        discount = money(item.discount_amount)

        if discount > base:
            raise ValueError("Item discount exceeds item amount")

        taxable_before_bill_discount = money(base - discount)

        subtotal += base
        item_discount += discount

        item_taxable_values.append(
            (item, taxable_before_bill_discount)
        )

    subtotal = money(subtotal)
    item_discount = money(item_discount)

    pre_bill_taxable = money(subtotal - item_discount)

    bill_discount = money(bill.bill_discount or 0)

    if bill_discount > pre_bill_taxable:
        raise ValueError("Bill discount exceeds taxable amount")

    # Allocate bill discount proportionally across items.
    remaining_discount = bill_discount
    taxable_total = Decimal("0.00")
    gst_total = Decimal("0.00")

    for index, (item, taxable_before_discount) in enumerate(
        item_taxable_values
    ):
        if index == len(item_taxable_values) - 1:
            allocated_discount = remaining_discount
        elif pre_bill_taxable > 0:
            allocated_discount = money(
                bill_discount *
                taxable_before_discount /
                pre_bill_taxable
            )
            allocated_discount = min(
                allocated_discount, remaining_discount
            )
        else:
            allocated_discount = Decimal("0.00")

        remaining_discount -= allocated_discount

        taxable = money(
            taxable_before_discount - allocated_discount
        )

        gst = money(
            taxable * item.gst_percent / Decimal("100")
        )

        item.taxable_amount = taxable
        item.gst_amount = gst
        item.line_total = money(taxable + gst)

        taxable_total += taxable
        gst_total += gst

    taxable_total = money(taxable_total)
    gst_total = money(gst_total)

    before_rounding = money(taxable_total + gst_total)
    rounded_total = before_rounding.quantize(
        Decimal("1"), rounding=ROUND_HALF_UP
    )

    bill.subtotal = subtotal
    bill.item_discount = item_discount
    bill.bill_discount = bill_discount
    bill.taxable_amount = taxable_total
    bill.gst_amount = gst_total
    bill.round_off = money(rounded_total - before_rounding)
    bill.total_amount = money(rounded_total)


def add_bill_item(
    db: Session,
    bill: SalesBill,
    product_id: int,
    quantity: int,
    discount_type: str,
    discount_value: Decimal
):
    if bill.status not in ("draft", "held"):
        raise ValueError("This bill cannot be modified")

    product = db.query(Product).filter(
        Product.product_id == product_id,
        Product.is_active.is_(True)
    ).first()

    if not product:
        raise ValueError("Active product not found")

    existing_item = db.query(SalesItem).filter(
        SalesItem.bill_id == bill.bill_id,
        SalesItem.product_id == product_id
    ).first()

    already_in_bill = existing_item.quantity if existing_item else 0
    required_quantity = already_in_bill + quantity

    available_stock = get_available_stock(db, product_id)

    if required_quantity > available_stock:
        raise ValueError(
            f"Insufficient stock. Available: {available_stock}"
        )

    if product.current_selling_price is None:
        raise ValueError("Product selling price is not configured")

    base = money(product.current_selling_price * quantity)

    discount = calculate_discount(
        base, discount_type, discount_value
    )

    if existing_item:
        existing_item.quantity += quantity
        existing_item.discount_amount += discount
    else:
        item = SalesItem(
            bill_id=bill.bill_id,
            product_id=product.product_id,
            product_name_snapshot=product.product_name,
            product_code_snapshot=product.product_code,
            quantity=quantity,
            unit_selling_price=product.current_selling_price,
            gst_percent=product.gst_percent,
            discount_amount=discount,
            taxable_amount=Decimal("0.00"),
            gst_amount=Decimal("0.00"),
            line_total=Decimal("0.00")
        )
        db.add(item)

    recalculate_bill(db, bill)
    db.commit()

    return get_bill(db, bill.bill_id)


def update_bill_item(
    db: Session,
    bill: SalesBill,
    item: SalesItem,
    quantity: int | None,
    discount_type: str | None,
    discount_value: Decimal | None
):
    if bill.status not in ("draft", "held"):
        raise ValueError("This bill cannot be modified")

    if quantity is not None:
        item.quantity = quantity

    if discount_value is not None:
        base = money(item.unit_selling_price * item.quantity)
        item.discount_amount = calculate_discount(
            base,
            discount_type or "fixed",
            discount_value
        )

    if item.quantity > get_available_stock(db, item.product_id):
        raise ValueError("Insufficient stock")

    recalculate_bill(db, bill)
    db.commit()

    return get_bill(db, bill.bill_id)


def remove_bill_item(
    db: Session,
    bill: SalesBill,
    item: SalesItem
):
    if bill.status not in ("draft", "held"):
        raise ValueError("This bill cannot be modified")

    db.delete(item)
    db.flush()

    recalculate_bill(db, bill)
    db.commit()

    return get_bill(db, bill.bill_id)


def apply_bill_discount(
    db: Session,
    bill: SalesBill,
    discount_type: str,
    discount_value: Decimal
):
    if bill.status not in ("draft", "held"):
        raise ValueError("This bill cannot be modified")

    recalculate_bill(db, bill)

    pre_discount_amount = money(
        bill.subtotal - bill.item_discount
    )

    bill.bill_discount = calculate_discount(
        pre_discount_amount,
        discount_type,
        discount_value
    )

    recalculate_bill(db, bill)
    db.commit()

    return get_bill(db, bill.bill_id)


def hold_bill(db: Session, bill: SalesBill):
    if bill.status not in ("draft", "held"):
        raise ValueError("This bill cannot be held")

    held_count = db.query(SalesBill).filter(
        SalesBill.status == "held",
        SalesBill.bill_id != bill.bill_id
    ).count()

    if bill.status != "held" and held_count >= 2:
        raise ValueError("Maximum two held bills are allowed")

    if not bill.items:
        raise ValueError("Cannot hold an empty bill")

    bill.status = "held"
    db.commit()

    return get_bill(db, bill.bill_id)


def resume_bill(db: Session, bill: SalesBill):
    if bill.status != "held":
        raise ValueError("Bill is not held")

    bill.status = "draft"
    db.commit()

    return get_bill(db, bill.bill_id)


def finalize_bill(
    db: Session,
    bill: SalesBill,
    payments: list
):
    if bill.status not in ("draft", "held"):
        raise ValueError("Bill cannot be finalized")

    if not bill.items:
        raise ValueError("Cannot finalize an empty bill")

    recalculate_bill(db, bill)

    # Recheck stock immediately before finalization.
    for item in bill.items:
        available = get_available_stock(db, item.product_id)

        if item.quantity > available:
            raise ValueError(
                f"Insufficient stock for {item.product_name_snapshot}. "
                f"Available: {available}"
            )

    payment_total = money(
        sum((entry.amount for entry in payments), Decimal("0.00"))
    )

    if payment_total != money(bill.total_amount):
        raise ValueError(
            f"Payment total must equal bill total ₹{bill.total_amount}"
        )

    for entry in payments:
        db.add(
            BillPayment(
                bill_id=bill.bill_id,
                payment_method=entry.payment_method,
                amount=entry.amount
            )
        )

    for item in bill.items:
        db.add(
            InventoryMovement(
                product_id=item.product_id,
                bill_id=bill.bill_id,
                movement_type="SALE_OUT",
                quantity=item.quantity
            )
        )

    bill.bill_number = f"BILL{bill.bill_id:06d}"
    bill.status = "finalized"

    db.commit()

    return get_bill(db, bill.bill_id)



def cancel_bill(
    db: Session,
    bill: SalesBill,
    reason: str,
    explanation: str | None,
    pin: str
):
    if bill.status != "finalized":
        raise ValueError("Only finalized bills can be cancelled")

    if not verify_pos_pin(pin):
        raise ValueError("Invalid security PIN")

    if reason == "other" and not explanation:
        raise ValueError("Please provide an explanation")

    cancellation_reason = (
        f"Other: {explanation}"
        if reason == "other"
        else reason
    )

    try:
        bill.cancellation_reason = cancellation_reason
        bill.status = "cancelled"
        bill.cancelled_at = datetime.utcnow()

        for item in bill.items:
            db.add(
                InventoryMovement(
                    product_id=item.product_id,
                    bill_id=bill.bill_id,
                    movement_type="SALE_CANCEL",
                    quantity=item.quantity
                )
            )

        record_audit(
            db=db,
            action="BILL_CANCELLED",
            entity_type="SALES_BILL",
            entity_id=bill.bill_id,
            reason=cancellation_reason,
            details=f"Cancelled bill {bill.bill_number}"
        )

        db.commit()
        return get_bill(db, bill.bill_id)

    except Exception:
        db.rollback()
        raise



def list_bills(db: Session, status: str | None = None):
    query = db.query(SalesBill).options(
        joinedload(SalesBill.items),
        joinedload(SalesBill.payments)
    )

    if status:
        query = query.filter(SalesBill.status == status)

    return query.order_by(SalesBill.bill_id.desc()).all()
