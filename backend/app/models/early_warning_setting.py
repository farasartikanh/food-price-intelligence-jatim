"""Model ORM untuk pengaturan ambang batas early warning."""
from datetime import datetime
from sqlalchemy import Column, DateTime, Float, ForeignKey, Integer
from ..database import Base


class EarlyWarningSetting(Base):
    """Pengaturan threshold early warning sistem."""

    __tablename__ = "early_warning_settings"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    threshold_waspada = Column(Float, nullable=False, default=5.0)
    threshold_tinggi = Column(Float, nullable=False, default=10.0)
    window_hari = Column(Integer, nullable=False, default=30)
    updated_by = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    updated_at = Column(DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)

    def __repr__(self):
        return f"<EWSettings waspada={self.threshold_waspada}% tinggi={self.threshold_tinggi}%>"
