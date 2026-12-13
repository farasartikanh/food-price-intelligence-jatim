"""Model ORM untuk tabel hasil prediksi harga."""
from datetime import datetime
from sqlalchemy import (
    Boolean, Column, Date, DateTime, Integer,
    Numeric, String, UniqueConstraint, Index
)
from ..database import Base


class Prediction(Base):
    """Tabel hasil prediksi harga pangan (t+1)."""

    __tablename__ = "predictions"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    tanggal_target = Column(Date, nullable=False)
    wilayah = Column(String(100), nullable=False)
    komoditas = Column(String(100), nullable=False)
    model = Column(String(40), nullable=False)
    horizon = Column(Integer, nullable=False, default=7)
    harga_prediksi = Column(Numeric(15, 2), nullable=False)
    tanggal_dibuat = Column(DateTime, nullable=False)
    tanggal_acuan = Column(Date, nullable=True)
    is_dummy = Column(Boolean, nullable=False, default=False)
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)

    __table_args__ = (
        UniqueConstraint(
            "tanggal_target", "wilayah", "komoditas", "model", "horizon",
            name="uq_prediction_target_wilayah_komoditas_model_horizon"
        ),
        Index("ix_pred_target_wilayah_komoditas", "tanggal_target", "wilayah", "komoditas"),
        Index("ix_pred_model", "model"),
    )

    def __repr__(self):
        return f"<Prediction {self.tanggal_target} | {self.wilayah} | {self.komoditas} | {self.model}>"
