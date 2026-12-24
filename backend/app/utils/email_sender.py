"""Utilitas pengiriman email kode reset via SMTP Gmail (smtp.gmail.com:465 SSL)."""
import os
import smtplib
import ssl
from email.message import EmailMessage


def send_reset_code_email(to_email: str, code: str) -> bool:
    """
    Kirim kode verifikasi 6 digit ke email pengguna melalui SMTP Gmail SSL (port 465).
    Tidak mencatat email atau kode ke stdout/log demi keamanan.
    """
    smtp_user = os.getenv("SMTP_USER", "").strip()
    smtp_password = os.getenv("SMTP_PASSWORD", "").strip()
    if not smtp_user or not smtp_password:
        return False

    msg = EmailMessage()
    msg["Subject"] = "Kode Pemulihan Kata Sandi — Food Price Intelligence"
    msg["From"] = smtp_user
    msg["To"] = to_email
    msg.set_content(
        "Anda meminta pemulihan kata sandi pada Food Price Intelligence Jawa Timur.\n\n"
        f"Kode verifikasi Anda: {code}\n\n"
        "Kode ini berlaku selama 10 menit dan hanya dapat digunakan satu kali.\n"
        "Jika Anda tidak merasa meminta reset kata sandi, abaikan email ini."
    )

    context = ssl.create_default_context()
    try:
        with smtplib.SMTP_SSL("smtp.gmail.com", 465, context=context, timeout=15) as server:
            server.login(smtp_user, smtp_password)
            server.send_message(msg)
        return True
    except Exception:
        return False
