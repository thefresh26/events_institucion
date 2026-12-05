"""Envio de correo por SMTP. Las credenciales salen SOLO de variables de entorno (.env), nunca del codigo."""
import smtplib
from email.message import EmailMessage

from app.core.config import settings


class CorreoNoConfigurado(Exception):
    pass


def enviar(destino: str, asunto: str, cuerpo: str, nombre_adjunto: str, adjunto: bytes, tipo: str):
    if not (settings.smtp_host and settings.smtp_usuario and settings.smtp_clave):
        raise CorreoNoConfigurado()
    msg = EmailMessage()
    msg["From"] = settings.smtp_remitente or settings.smtp_usuario
    msg["To"] = destino
    msg["Subject"] = asunto
    msg.set_content(cuerpo)
    principal, sub = tipo.split("/", 1)
    msg.add_attachment(adjunto, maintype=principal, subtype=sub, filename=nombre_adjunto)
    if settings.smtp_ssl:  # puerto 465
        with smtplib.SMTP_SSL(settings.smtp_host, settings.smtp_puerto, timeout=20) as s:
            s.login(settings.smtp_usuario, settings.smtp_clave); s.send_message(msg)
    else:  # puerto 587 con STARTTLS
        with smtplib.SMTP(settings.smtp_host, settings.smtp_puerto, timeout=20) as s:
            s.starttls(); s.login(settings.smtp_usuario, settings.smtp_clave); s.send_message(msg)
