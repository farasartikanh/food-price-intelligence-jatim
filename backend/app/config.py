"""
Konfigurasi aplikasi menggunakan Pydantic Settings.
Nilai dibaca dari environment variables atau file .env.
"""
from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    """Pengaturan aplikasi Food Price Intelligence System."""

    # Database
    DATABASE_URL: str = "sqlite:///./food_price.db"

    # JWT
    SECRET_KEY: str = "dev-secret-key-ganti-di-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_HOURS: int = 8

    # CORS
    CORS_ORIGINS: str = "http://localhost:5173,http://127.0.0.1:5173,https://food-price-intelligence-jatim.netlify.app"

    # Admin Demo — Pemerintah Daerah
    ADMIN_USERNAME: str = "pemda"
    ADMIN_EMAIL: str = "pemda@foodprice.local"
    ADMIN_PASSWORD: str = "Pemda123!"

    # User Demo — Pengguna Umum
    USER_USERNAME: str = "masyarakat"
    USER_EMAIL: str = "pengguna@foodprice.local"
    USER_PASSWORD: str = "masyarakat123"

    # Mode
    APP_ENV: str = "development"
    DEBUG: bool = True

    @property
    def cors_origins_list(self) -> list[str]:
        """Konversi string CORS_ORIGINS menjadi list."""
        return [origin.strip() for origin in self.CORS_ORIGINS.split(",")]

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = True


@lru_cache()
def get_settings() -> Settings:
    """Singleton settings — dibaca sekali, di-cache untuk performa."""
    return Settings()


settings = get_settings()
