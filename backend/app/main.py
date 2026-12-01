
from fastapi import FastAPI
from app.api.routes.product import router as product_router
from app.core.config import settings
from app.database import engine
from app.api.routes.vendor import router as vendor_router
from app.api.routes.purchase import router as purchase_router
from app.api.routes.customer import router as customer_router
from app.api.routes.sales import router as sales_router
from app.api.routes.inventory import router as inventory_router
from app.api.routes.barcode import router as barcode_router
from app.api.routes.audit import router as audit_router

app = FastAPI(
    title=settings.APP_NAME,
    description="Backend API for the POS application",
    version=settings.APP_VERSION
)

app.include_router(audit_router)

# Register API routers
app.include_router(vendor_router)
app.include_router(vendor_router)
app.include_router(product_router)
app.include_router(purchase_router)
app.include_router(customer_router)
app.include_router(sales_router)
app.include_router(vendor_router)
app.include_router(product_router)
app.include_router(vendor_router)
app.include_router(product_router)
app.include_router(purchase_router)
app.include_router(vendor_router)
app.include_router(product_router)
app.include_router(purchase_router)
app.include_router(customer_router)
app.include_router(inventory_router)
app.include_router(barcode_router)

@app.get("/")
def root():
    return {"message": "POS System API is running"}


@app.get("/health")
def health_check():
    return {"status": "healthy"}


@app.get("/db-check")
def database_check():
    try:
        with engine.connect():
            return {"database": "connected"}
    except Exception as e:
        return {
            "database": "error",
            "detail": str(e)
        }
