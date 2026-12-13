"""Model ORM untuk tabel metrik evaluasi model prediksi."""
from datetime import datetime
from sqlalchemy import (
    Boolean, Column, DateTime, Float, Integer,
    String, UniqueConstraint, Index
)
from ..database import Base


class ModelMetric(Base):
    """Tabel metrik evaluasi performa model prediksi."""

    __tablename__ = "model_metrics"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    model = Column(String(20), nullable=False)
    komoditas = Column(String(100), nullable=False)
    wilayah = Column(String(100), nullable=True)
    mae = Column(Float, nullable=True)
    rmse = Column(Float, nullable=True)
    mape = Column(Float, nullable=True)
    r2 = Column(Float, nullable=True)
    akurasi_arah = Column(Float, nullable=True)
    periode_evaluasi = Column(String(100), nullable=True)
    jumlah_observasi = Column(Integer, nullable=True)
    tanggal_dibuat = Column(DateTime, nullable=False, default=datetime.utcnow)
    is_dummy = Column(Boolean, nullable=False, default=False)
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)

    __table_args__ = (
        UniqueConstraint(
            "model", "komoditas", "wilayah", "periode_evaluasi",
            name="uq_metric_model_komoditas_wilayah_periode"
        ),
        Index("ix_metric_model_komoditas", "model", "komoditas"),
    )

    def __repr__(self):
        return f"<ModelMetric model={self.model} komoditas={self.komoditas} MAPE={self.mape}>"
