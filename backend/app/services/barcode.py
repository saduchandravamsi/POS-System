
from pathlib import Path
from decimal import Decimal
import re

import barcode
from barcode.writer import ImageWriter
from PIL import Image, ImageDraw, ImageFont
from sqlalchemy.orm import Session

from app.models.product import Product
from app.models.barcode import BarcodeLabelJob


BASE_DIR = Path(__file__).resolve().parents[2]
LABEL_DIR = BASE_DIR / "generated_labels"

# Replace this with the actual shop name before deployment.
SHOP_NAME = "SAREE SHOP"

DPI = 203
LABEL_WIDTH_PX = round(50 / 25.4 * DPI)
LABEL_HEIGHT_PX = round(20 / 25.4 * DPI)


def load_font(size: int):
    try:
        return ImageFont.truetype("arial.ttf", size)
    except OSError:
        return ImageFont.load_default()


def generate_sticker(product: Product, output_path: Path):
    LABEL_DIR.mkdir(parents=True, exist_ok=True)

    barcode_class = barcode.get_barcode_class("code128")
    code = barcode_class(
        product.barcode_value,
        writer=ImageWriter()
    )

    barcode_image = code.render(
        writer_options={
            "module_width": 0.25,
            "module_height": 8,
            "quiet_zone": 1,
            "font_size": 0,
            "text_distance": 0,
            "write_text": False,
            "dpi": DPI,
        }
    ).convert("RGB")

    label = Image.new(
        "RGB",
        (LABEL_WIDTH_PX, LABEL_HEIGHT_PX),
        "white"
    )

    draw = ImageDraw.Draw(label)

    shop_font = load_font(16)
    product_font = load_font(14)
    detail_font = load_font(12)

    draw.text((5, 3), SHOP_NAME, fill="black", font=shop_font)

    product_name = product.product_name[:35]
    draw.text((5, 25), product_name, fill="black", font=product_font)

    code_text = f"Code: {product.product_code}"
    draw.text((5, 47), code_text, fill="black", font=detail_font)

    price = Decimal(str(product.current_selling_price or 0))
    draw.text(
        (LABEL_WIDTH_PX - 125, 47),
        f"SP: Rs.{price:.2f}",
        fill="black",
        font=detail_font
    )

    max_barcode_width = LABEL_WIDTH_PX - 20
    max_barcode_height = 75

    barcode_image.thumbnail(
        (max_barcode_width, max_barcode_height)
    )

    barcode_x = (LABEL_WIDTH_PX - barcode_image.width) // 2
    barcode_y = 68

    label.paste(barcode_image, (barcode_x, barcode_y))

    label.save(output_path, format="PNG", dpi=(DPI, DPI))


def create_label_job(
    db: Session,
    product_id: int,
    print_quantity: int
):
    product = db.query(Product).filter(
        Product.product_id == product_id,
        Product.is_active.is_(True)
    ).first()

    if not product:
        raise ValueError("Active product not found")

    if not product.barcode_value:
        raise ValueError("Product barcode is not configured")

    job = BarcodeLabelJob(
        product_id=product.product_id,
        barcode_value=product.barcode_value,
        print_quantity=print_quantity,
        label_width_mm=50,
        label_height_mm=20,
        status="generated"
    )

    db.add(job)
    db.commit()
    db.refresh(job)

    filename = f"label_job_{job.label_job_id}.png"
    output_path = LABEL_DIR / filename

    try:
        generate_sticker(product, output_path)
    except Exception:
        db.delete(job)
        db.commit()
        raise

    return job, output_path


def get_label_job(db: Session, job_id: int):
    return db.query(BarcodeLabelJob).filter(
        BarcodeLabelJob.label_job_id == job_id
    ).first()


def get_label_file(job_id: int):
    filename = f"label_job_{job_id}.png"
    output_path = LABEL_DIR / filename

    if not output_path.is_file():
        return None

    return output_path


def list_label_jobs(db: Session):
    return (
        db.query(BarcodeLabelJob)
        .order_by(BarcodeLabelJob.label_job_id.desc())
        .all()
    )
