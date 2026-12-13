"""Router metadata: provinsi, komoditas, rentang tanggal, status data."""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func, distinct
from ..database import get_db
from ..models.price import Price
from ..models.prediction import Prediction
from ..auth.dependencies import get_current_user
from ..models.user import User

router = APIRouter(prefix="/api/metadata", tags=["Metadata"])


@router.get("/provinces")
def get_provinces(db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    provinces = (
        db.query(distinct(Price.wilayah))
        .filter(Price.wilayah.isnot(None))
        .order_by(Price.wilayah)
        .all()
    )
    return {"data": [row[0] for row in provinces]}


@router.get("/commodities")
def get_commodities(db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    commodities = (
        db.query(distinct(Price.komoditas))
        .filter(Price.komoditas.isnot(None))
        .order_by(Price.komoditas)
        .all()
    )
    return {"data": [row[0] for row in commodities]}


@router.get("/date-range")
def get_date_range(db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    result = db.query(
        func.min(Price.tanggal).label("tanggal_mulai"),
        func.max(Price.tanggal).label("tanggal_akhir"),
        func.count(Price.id).label("total_observasi"),
    ).first()
    return {
        "tanggal_mulai": result.tanggal_mulai,
        "tanggal_akhir": result.tanggal_akhir,
        "total_observasi": result.total_observasi,
    }


@router.get("/data-status")
def get_data_status(db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    total_prices = db.query(func.count(Price.id)).scalar()
    dummy_prices = db.query(func.count(Price.id)).filter(Price.is_dummy == True).scalar()
    total_predictions = db.query(func.count(Prediction.id)).scalar()
    dummy_predictions = db.query(func.count(Prediction.id)).filter(Prediction.is_dummy == True).scalar()

    has_actual = (total_prices - dummy_prices) > 0
    has_dummy = dummy_prices > 0

    return {
        "has_actual_data": has_actual,
        "has_dummy_data": has_dummy,
        "only_dummy": has_dummy and not has_actual,
        "total_prices": total_prices,
        "dummy_prices": dummy_prices,
        "actual_prices": total_prices - dummy_prices,
        "total_predictions": total_predictions,
        "dummy_predictions": dummy_predictions,
        "has_predictions": total_predictions > 0,
    }
