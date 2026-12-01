
from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas.barcode import (
    BarcodeLabelCreate,
    BarcodeLabelResponse,
)
from app.services import barcode as barcode_service


router = APIRouter(
    prefix="/api/barcodes",
    tags=["Barcode Labels"]
)


@router.post(
    "/generate",
    response_model=BarcodeLabelResponse,
    status_code=201
)
def generate_barcode_label(
    data: BarcodeLabelCreate,
    db: Session = Depends(get_db)
):
    try:
        job, _ = barcode_service.create_label_job(
            db,
            data.product_id,
            data.print_quantity
        )
        return job

    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Barcode generation failed: {str(e)}"
        )


@router.get(
    "/jobs",
    response_model=list[BarcodeLabelResponse]
)
def list_barcode_jobs(db: Session = Depends(get_db)):
    return barcode_service.list_label_jobs(db)


@router.get("/jobs/{job_id}")
def get_barcode_job(
    job_id: int,
    db: Session = Depends(get_db)
):
    job = barcode_service.get_label_job(db, job_id)

    if not job:
        raise HTTPException(
            status_code=404,
            detail="Barcode label job not found"
        )

    return job


@router.get("/jobs/{job_id}/download")
def download_barcode_label(
    job_id: int,
    db: Session = Depends(get_db)
):
    job = barcode_service.get_label_job(db, job_id)

    if not job:
        raise HTTPException(
            status_code=404,
            detail="Barcode label job not found"
        )

    image_path = barcode_service.get_label_file(job_id)

    if not image_path:
        raise HTTPException(
            status_code=404,
            detail="Generated label image not found"
        )

    return FileResponse(
        path=image_path,
        media_type="image/png",
        filename=f"barcode_label_{job_id}.png"
    )
