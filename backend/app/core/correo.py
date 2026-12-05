"""Envio de correo. Prefiere la API web de Brevo (funciona en Render gratis, que bloquea SMTP); si no hay BREVO_API_KEY usa SMTP.
Las credenciales salen SOLO de variables de entorno (.env), nunca del codigo."""
import base64
import json
import smtplib
import urllib.request
from email.message import EmailMessage

from app.core.config import settings


class CorreoNoConfigurado(Exception):
    pass


def _enviar_brevo(destino, asunto, cuerpo, nombre_adjunto, adjunto):
    remitente = settings.smtp_remitente or settings.smtp_usuario
    if not remitente:
        raise CorreoNoConfigurado()
    datos = {
        "sender": {"name": "Conexión Escolar", "email": remitente},
        "to": [{"email": destino}],
        "subject": asunto,
        "textContent": cuerpo,
        "attachment": [{"name": nombre_adjunto, "content": base64.b64encode(adjunto).decode()}],
    }
    req = urllib.request.Request(
        "https://api.brevo.com/v3/smtp/email", data=json.dumps(datos).encode(), method="POST",
        headers={"api-key": settings.brevo_api_key, "content-type": "application/json", "accept": "application/json"})
    urllib.request.urlopen(req, timeout=20).close()  # lanza HTTPError si Brevo rechaza


def enviar(destino: str, asunto: str, cuerpo: str, nombre_adjunto: str, adjunto: bytes, tipo: str):
    if settings.brevo_api_key:
        return _enviar_brevo(destino, asunto, cuerpo, nombre_adjunto, adjunto)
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
