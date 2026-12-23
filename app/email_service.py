"""
Servicio de Envío de Correos Electrónicos vía SMTP.

¿Qué hace este archivo?
1. Carga automáticamente las variables desde el archivo `.env` (en la raíz del proyecto)
   si existe, o desde las variables de entorno del sistema.
2. Envía correos HTML/texto plano mediante `smtplib` (soporta STARTTLS en puerto 587
   y SSL directo en puerto 465).
3. Si aún no configuras las credenciales SMTP, muestra el enlace de recuperación en la
   consola del servidor para que puedas probar todo el flujo en desarrollo local.
"""

import os
import smtplib
import ssl
from email.message import EmailMessage
from pathlib import Path
from typing import Dict

PROJECT_ROOT = Path(__file__).resolve().parent.parent


def _load_dotenv_file() -> Dict[str, str]:
    """Lee pares CLAVE=VALOR de `.env` sin requerir librerías externas."""
    env_path = PROJECT_ROOT / ".env"
    values: Dict[str, str] = {}
    if not env_path.exists():
        return values

    for raw_line in env_path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, val = line.split("=", 1)
        key = key.strip()
        val = val.strip().strip('"').strip("'")
        if key:
            values[key] = val
    return values


def get_smtp_config() -> Dict[str, str]:
    """Obtiene la configuración SMTP combinando variables de entorno y `.env`."""
    file_env = _load_dotenv_file()

    def get_val(name: str, default: str = "") -> str:
        return os.environ.get(name) or file_env.get(name) or default

    return {
        "host": get_val("SMTP_HOST"),
        "port": get_val("SMTP_PORT", "587"),
        "user": get_val("SMTP_USER"),
        "password": get_val("SMTP_PASSWORD"),
        "from_email": get_val("SMTP_FROM") or get_val("SMTP_USER"),
        "use_ssl": get_val("SMTP_USE_SSL", "false").lower(),
        "app_base_url": get_val("APP_BASE_URL"),
    }


def is_smtp_configured() -> bool:
    """Retorna True si existen host, usuario y contraseña SMTP configurados."""
    cfg = get_smtp_config()
    return bool(cfg["host"] and cfg["user"] and cfg["password"])


def _send_email(
    to_email: str,
    subject: str,
    text_body: str,
    html_body: str,
    dev_label: str,
    dev_url: str,
) -> bool:
    """
    Helper compartido para enviar correos vía SMTP (STARTTLS/SSL) o mostrar
    el enlace en consola cuando aún no hay credenciales configuradas.
    """
    cfg = get_smtp_config()

    if not (cfg["host"] and cfg["user"] and cfg["password"]):
        print("\n" + "=" * 65)
        print(f"[MODO LOCAL SIN SMTP] {dev_label}:")
        print(f"Para:   {to_email}")
        print(f"Enlace: {dev_url}")
        print("Configura .env (ver .env.example) para enviar correos reales.")
        print("=" * 65 + "\n")
        return False

    msg = EmailMessage()
    msg["Subject"] = subject
    msg["From"] = cfg["from_email"]
    msg["To"] = to_email
    msg.set_content(text_body)
    msg.add_alternative(html_body, subtype="html")

    port = int(cfg["port"])
    use_ssl = cfg["use_ssl"] == "true" or port == 465
    context = ssl.create_default_context()

    smtp_user = cfg["user"].strip()
    smtp_password = cfg["password"]
    if cfg["host"].lower().endswith("gmail.com") and len(smtp_password.replace(" ", "")) == 16:
        smtp_password = smtp_password.replace(" ", "")

    def _authenticate_and_send(server: smtplib.SMTP) -> None:
        try:
            auth_ext = getattr(server, "esmtp_features", {}).get("auth", "").split()
            if "PLAIN" in auth_ext and hasattr(server, "auth"):
                server.user, server.password = smtp_user, smtp_password
                server.auth("PLAIN", server.auth_plain)
            else:
                server.login(smtp_user, smtp_password)
        except smtplib.SMTPAuthenticationError as auth_err:
            raise RuntimeError(
                "Autenticación SMTP rechazada (535). Verifica en tu archivo .env que SMTP_USER "
                "sea exactamente la misma cuenta de Google donde generaste la Contraseña de aplicación de 16 caracteres."
            ) from auth_err
        server.send_message(msg)

    if use_ssl:
        with smtplib.SMTP_SSL(cfg["host"], port, context=context, timeout=15) as server:
            _authenticate_and_send(server)
    else:
        with smtplib.SMTP(cfg["host"], port, timeout=15) as server:
            server.ehlo()
            server.starttls(context=context)
            server.ehlo()
            _authenticate_and_send(server)

    return True


def send_password_reset_email(
    to_email: str,
    user_name: str,
    reset_url: str,
    expires_minutes: int = 15,
) -> bool:
    """Envía el correo de recuperación de contraseña."""
    subject = "Restablecer tu contraseña - DiscretasLab"
    text_body = (
        f"Hola {user_name},\n\n"
        "Recibimos una solicitud para restablecer la contraseña de tu cuenta en DiscretasLab.\n"
        f"Abre el siguiente enlace (válido por {expires_minutes} minutos):\n\n"
        f"{reset_url}\n\n"
        "Si tú no solicitaste este cambio, puedes ignorar este correo de forma segura.\n"
    )
    html_body = f"""
    <html>
      <body style="font-family: Verdana, Geneva, sans-serif; background-color: #ffffff; color: #0f172a; padding: 24px;">
        <div style="max-width: 520px; margin: 0 auto; background-color: #eff6ff; border: 1px solid #bfdbfe; border-radius: 16px; padding: 24px;">
          <h2 style="margin-top: 0; color: #1e40af;">Restablecer Contraseña - DiscretasLab</h2>
          <p style="font-size: 14px; color: #334155;">Hola <strong>{user_name}</strong>,</p>
          <p style="font-size: 14px; color: #334155;">
            Recibimos una solicitud para restablecer la contraseña de tu cuenta. Haz clic en el botón de abajo (válido durante <strong>{expires_minutes} minutos</strong>):
          </p>
          <p style="text-align: center; margin: 24px 0;">
            <a href="{reset_url}" style="display: inline-block; background-color: #2563eb; color: #ffffff; text-decoration: none; font-weight: bold; padding: 12px 22px; border-radius: 10px; font-size: 14px;">
              Restablecer Contraseña
            </a>
          </p>
          <p style="font-size: 12px; color: #64748b;">
            Si el botón no funciona, copia y pega esta dirección en tu navegador:<br>
            <a href="{reset_url}" style="color: #2563eb; word-break: break-all;">{reset_url}</a>
          </p>
          <hr style="border: none; border-top: 1px solid #bfdbfe; margin: 20px 0;">
          <p style="font-size: 11px; color: #64748b; margin-bottom: 0;">
            Si tú no realizaste esta solicitud, ignora este mensaje. Tu contraseña actual seguirá intacta.
          </p>
        </div>
      </body>
    </html>
    """
    return _send_email(
        to_email=to_email,
        subject=subject,
        text_body=text_body,
        html_body=html_body,
        dev_label="Enlace de recuperación generado",
        dev_url=reset_url,
    )


def send_verification_email(
    to_email: str,
    user_name: str,
    verify_url: str,
    expires_minutes: int = 60,
) -> bool:
    """Envía el correo de verificación de cuenta al registrarse o cambiar de correo."""
    subject = "Verifica tu correo electrónico - DiscretasLab"
    text_body = (
        f"Hola {user_name},\n\n"
        "Gracias por registrarte en DiscretasLab. Para confirmar que tu correo electrónico es verídico,\n"
        f"abre el siguiente enlace (válido por {expires_minutes} minutos):\n\n"
        f"{verify_url}\n\n"
        "Si no creaste esta cuenta, puedes ignorar este correo.\n"
    )
    html_body = f"""
    <html>
      <body style="font-family: Verdana, Geneva, sans-serif; background-color: #ffffff; color: #0f172a; padding: 24px;">
        <div style="max-width: 520px; margin: 0 auto; background-color: #eff6ff; border: 1px solid #bfdbfe; border-radius: 16px; padding: 24px;">
          <h2 style="margin-top: 0; color: #1e40af;">Confirma tu Correo - DiscretasLab</h2>
          <p style="font-size: 14px; color: #334155;">Hola <strong>{user_name}</strong>,</p>
          <p style="font-size: 14px; color: #334155;">
            Para confirmar que tu correo electrónico es real y activar la verificación en tu perfil, haz clic en el botón (válido por <strong>{expires_minutes} minutos</strong>):
          </p>
          <p style="text-align: center; margin: 24px 0;">
            <a href="{verify_url}" style="display: inline-block; background-color: #2563eb; color: #ffffff; text-decoration: none; font-weight: bold; padding: 12px 22px; border-radius: 10px; font-size: 14px;">
              Verificar Correo Electrónico
            </a>
          </p>
          <p style="font-size: 12px; color: #64748b;">
            Si el botón no funciona, copia y pega esta dirección en tu navegador:<br>
            <a href="{verify_url}" style="color: #2563eb; word-break: break-all;">{verify_url}</a>
          </p>
        </div>
      </body>
    </html>
    """
    return _send_email(
        to_email=to_email,
        subject=subject,
        text_body=text_body,
        html_body=html_body,
        dev_label="Enlace de verificación de correo generado",
        dev_url=verify_url,
    )
