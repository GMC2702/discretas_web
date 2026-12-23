"""
Punto de Entrada de la Aplicación FastAPI con Autenticación y Progreso.

¿Qué hace este archivo?
1. Inicializa la base de datos SQLite al arrancar.
2. Sirve la Landing Page principal ('/') y el módulo de Tablas de Verdad ('/tablas-verdad').
3. Gestiona el registro y login de estudiantes mediante cookies de sesión.
4. Muestra el Perfil de Estudiante ('/perfil') con seguimiento de módulos completados.
5. Expone los endpoints de la API REST para evaluar expresiones y alternar progreso.
"""

from pathlib import Path
from typing import Optional
from fastapi import FastAPI, Request, Response, HTTPException
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel

# Importaciones de nuestro motor matemático
from app.core.truth_table import generate_truth_table_data

# Importaciones de la base de datos y control de usuarios
from app.database import (
    init_db,
    register_user,
    authenticate_user,
    create_session,
    get_user_from_session,
    delete_session,
    get_user_progress,
    set_module_status,
    get_module_by_slug,
    get_module_neighbors,
    get_name_change_status,
    update_user_profile,
    change_user_password,
    change_password_by_email,
    create_password_reset_token,
    verify_password_reset_token,
    reset_password_with_token,
    create_email_verification_token,
    verify_email_token,
    MODULES
)
from app.email_service import get_smtp_config, send_password_reset_email, send_verification_email


def _get_base_url(request: Optional[Request] = None) -> str:
    """Obtiene la URL base configurada en `.env` o desde la petición HTTP."""
    cfg = get_smtp_config()
    raw_base = cfg.get("app_base_url") or (str(request.base_url) if request else "")
    base_url = raw_base.rstrip("/")
    if base_url in ("", "http:", "https:"):
        return "http://127.0.0.1:8000"
    return base_url

# Inicialización de la aplicación FastAPI
app = FastAPI(
    title="DiscretasLab",
    description="Plataforma de Matemáticas Discretas & Álgebra Booleana",
    version="1.2.0"
)

# Configuración de archivos estáticos (imágenes de ejercicios, videos locales, etc.)
BASE_DIR = Path(__file__).resolve().parent
STATIC_DIR = BASE_DIR / "static"
STATIC_DIR.mkdir(parents=True, exist_ok=True)
app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")

# Configuración del motor de plantillas HTML (Jinja2)
templates = Jinja2Templates(directory=str(BASE_DIR / "templates"))
templates.env.globals["nav_modules"] = MODULES


@app.on_event("startup")
def startup_event():
    """Crea las tablas SQLite al iniciar el servidor si aún no existen."""
    init_db()


def get_current_user(request: Request) -> Optional[dict]:
    """Helper para obtener el estudiante autenticado a partir de la cookie de sesión."""
    session_token = request.cookies.get("session_token")
    if not session_token:
        return None
    return get_user_from_session(session_token)


# -------------------------------------------------------------
# MODELOS PYDANTIC PARA PETICIONES JSON
# -------------------------------------------------------------

class ExpressionRequest(BaseModel):
    expression: str

class RegisterRequest(BaseModel):
    name: str
    email: str
    password: str
    confirm_password: str

class LoginRequest(BaseModel):
    email: str
    password: str

class ToggleProgressRequest(BaseModel):
    module_id: str

class UpdateProfileRequest(BaseModel):
    name: str
    university: str
    email: str

class ChangePasswordRequest(BaseModel):
    email: Optional[str] = None
    current_password: str
    new_password: str
    confirm_password: str

class ForgotPasswordRequest(BaseModel):
    email: str

class ResetPasswordRequest(BaseModel):
    token: str
    new_password: str
    confirm_password: str


# -------------------------------------------------------------
# RUTAS HTML (Vistas de la Plataforma)
# -------------------------------------------------------------

@app.get("/", response_class=HTMLResponse)
async def landing_page(request: Request):
    """Landing Page principal con presentación de la plataforma y módulos."""
    user = get_current_user(request)
    return templates.TemplateResponse(
        request=request, 
        name="landing.html", 
        context={"user": user, "modules": MODULES}
    )


@app.get("/tablas-verdad", response_class=HTMLResponse)
async def truth_table_page(request: Request):
    """Herramienta Interactiva: Generador y Analizador de Tablas de Verdad."""
    user = get_current_user(request)
    # Si el estudiante está autenticado, nos aseguramos de que el módulo esté marcado al menos 'en progreso'
    if user:
        progress = get_user_progress(user["id"])
        current_status = next((m["user_status"] for m in progress["modules"] if m["id"] == "tablas-verdad"), "pending")
        if current_status == "pending":
            set_module_status(user["id"], "tablas-verdad", "in_progress")

    return templates.TemplateResponse(
        request=request, 
        name="truth_table.html", 
        context={"user": user}
    )


@app.get("/modulos/{slug}", response_class=HTMLResponse)
async def module_page(request: Request, slug: str):
    """Sirve la página HTML independiente de cada uno de los 14 módulos."""
    mod = get_module_by_slug(slug)
    if not mod:
        raise HTTPException(status_code=404, detail="Módulo no encontrado.")

    user = get_current_user(request)
    module_status = "pending"
    if user:
        progress = get_user_progress(user["id"])
        module_status = next(
            (m["user_status"] for m in progress["modules"] if m["id"] == mod["id"]),
            "pending"
        )
        if module_status == "pending":
            set_module_status(user["id"], mod["id"], "in_progress")
            module_status = "in_progress"

    prev_mod, next_mod = get_module_neighbors(slug)
    return templates.TemplateResponse(
        request=request,
        name=mod["template"],
        context={
            "user": user,
            "module": mod,
            "current_module_id": mod["id"],
            "module_status": module_status,
            "prev_module": prev_mod,
            "next_module": next_mod,
        }
    )


@app.get("/login", response_class=HTMLResponse)
async def login_page(request: Request):
    """Página de inicio de sesión y registro."""
    user = get_current_user(request)
    if user:
        return RedirectResponse(url="/perfil")
    return templates.TemplateResponse(request=request, name="login.html")


@app.get("/cambiar-contrasena", response_class=HTMLResponse)
async def change_password_page(request: Request):
    """Página independiente para cambiar la contraseña (accesible desde Login)."""
    user = get_current_user(request)
    return templates.TemplateResponse(
        request=request,
        name="change_password.html",
        context={"user": user},
    )


@app.get("/olvide-contrasena", response_class=HTMLResponse)
async def forgot_password_page(request: Request):
    """Página para solicitar enlace de recuperación de contraseña por correo."""
    user = get_current_user(request)
    return templates.TemplateResponse(
        request=request,
        name="forgot_password.html",
        context={"user": user},
    )


@app.get("/restablecer-contrasena", response_class=HTMLResponse)
async def reset_password_page(request: Request, token: str = ""):
    """Página donde el usuario define su nueva contraseña usando el token del correo."""
    user = get_current_user(request)
    token_info = verify_password_reset_token(token)
    return templates.TemplateResponse(
        request=request,
        name="reset_password.html",
        context={
            "user": user,
            "token": token,
            "token_valid": token_info is not None,
            "user_email": token_info["email"] if token_info else "",
        },
    )


@app.get("/verificar-correo", response_class=HTMLResponse)
async def verify_email_page(request: Request, token: str = ""):
    """Página de confirmación del correo electrónico mediante enlace enviado por SMTP."""
    user = get_current_user(request)
    verified_info = verify_email_token(token)
    return templates.TemplateResponse(
        request=request,
        name="verify_email.html",
        context={
            "user": user,
            "verified": verified_info is not None,
            "verified_email": verified_info["email"] if verified_info else "",
        },
    )


@app.get("/perfil", response_class=HTMLResponse)
async def profile_page(request: Request):
    """Panel de perfil del estudiante y seguimiento de la asignatura."""
    user = get_current_user(request)
    if not user:
        return RedirectResponse(url="/login")

    progress = get_user_progress(user["id"])
    name_change_status = get_name_change_status(user.get("last_name_change"))
    return templates.TemplateResponse(
        request=request,
        name="profile.html",
        context={
            "user": user,
            "progress": progress,
            "name_change_status": name_change_status,
        }
    )


# -------------------------------------------------------------
# ENDPOINTS REST DE AUTENTICACIÓN
# -------------------------------------------------------------

@app.post("/api/auth/register")
async def register_endpoint(payload: RegisterRequest, response: Response, request: Request = None):
    """Registra a un estudiante, inicia sesión y envía correo de verificación."""
    try:
        user = register_user(
            name=payload.name,
            email=payload.email,
            password=payload.password,
            confirm_password=payload.confirm_password,
        )
        token = create_session(user["id"])
        response.set_cookie(key="session_token", value=token, httponly=True, max_age=86400 * 30)

        # Enviar correo de verificación sin bloquear el registro si el servidor SMTP falla
        try:
            ver_data = create_email_verification_token(user["id"], ttl_minutes=60)
            verify_url = f"{_get_base_url(request)}/verificar-correo?token={ver_data['token']}"
            send_verification_email(
                to_email=user["email"],
                user_name=user["name"],
                verify_url=verify_url,
                expires_minutes=ver_data["expires_minutes"],
            )
        except Exception as mail_err:
            print(f"[WARN] No se pudo enviar el correo de verificación inicial: {mail_err}")

        return {"success": True, "user": user}
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.post("/api/auth/login")
async def login_endpoint(payload: LoginRequest, response: Response):
    """Verifica credenciales y crea una nueva sesión."""
    user = authenticate_user(payload.email, payload.password)
    if not user:
        raise HTTPException(status_code=401, detail="Correo o contraseña incorrectos.")
    
    token = create_session(user["id"])
    response.set_cookie(key="session_token", value=token, httponly=True, max_age=86400 * 30)
    return {"success": True, "user": user}


@app.get("/api/auth/logout")
async def logout_endpoint(request: Request):
    """Cierra la sesión y elimina la cookie."""
    token = request.cookies.get("session_token")
    if token:
        delete_session(token)
    response = RedirectResponse(url="/", status_code=303)
    response.delete_cookie("session_token")
    return response


@app.post("/api/profile/update")
async def update_profile_endpoint(payload: UpdateProfileRequest, request: Request):
    """Actualiza los datos del perfil (nombre solo cada 30 días, universidad y correo siempre)."""
    user = get_current_user(request)
    if not user:
        raise HTTPException(status_code=401, detail="Debes iniciar sesión para editar tu perfil.")

    try:
        updated = update_user_profile(
            user_id=user["id"],
            name=payload.name,
            university=payload.university,
            email=payload.email,
        )
        return {"success": True, **updated}
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.post("/api/auth/change-password")
async def change_password_endpoint(payload: ChangePasswordRequest, request: Request):
    """Cambia la contraseña verificando correo y contraseña actual (o sesión activa)."""
    user = get_current_user(request)
    target_email = (payload.email or "").strip()

    try:
        if target_email:
            change_password_by_email(
                email=target_email,
                current_password=payload.current_password,
                new_password=payload.new_password,
                confirm_password=payload.confirm_password,
            )
        elif user:
            change_user_password(
                user_id=user["id"],
                current_password=payload.current_password,
                new_password=payload.new_password,
                confirm_password=payload.confirm_password,
            )
        else:
            raise HTTPException(status_code=400, detail="Debes ingresar tu correo electrónico.")
        return {"success": True, "message": "Contraseña actualizada correctamente."}
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.post("/api/auth/forgot-password")
async def forgot_password_endpoint(payload: ForgotPasswordRequest, request: Request):
    """Genera un enlace temporal de recuperación y lo envía por SMTP si el correo existe."""
    try:
        token_data = create_password_reset_token(payload.email, ttl_minutes=15)
        if token_data:
            reset_url = f"{_get_base_url(request)}/restablecer-contrasena?token={token_data['token']}"
            send_password_reset_email(
                to_email=token_data["user"]["email"],
                user_name=token_data["user"]["name"],
                reset_url=reset_url,
                expires_minutes=token_data["expires_minutes"],
            )
        return {
            "success": True,
            "message": "Si el correo está registrado, recibirás un enlace para restablecer tu contraseña en unos instantes.",
        }
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al enviar el correo de recuperación: {str(e)}")


@app.post("/api/auth/resend-verification")
async def resend_verification_endpoint(request: Request):
    """Reenvía el enlace de verificación al correo del estudiante autenticado."""
    user = get_current_user(request)
    if not user:
        raise HTTPException(status_code=401, detail="Debes iniciar sesión para verificar tu correo.")
    if user.get("is_verified"):
        return {"success": True, "message": "Tu correo ya se encuentra verificado."}

    try:
        ver_data = create_email_verification_token(user["id"], ttl_minutes=60)
        verify_url = f"{_get_base_url(request)}/verificar-correo?token={ver_data['token']}"
        send_verification_email(
            to_email=user["email"],
            user_name=user["name"],
            verify_url=verify_url,
            expires_minutes=ver_data["expires_minutes"],
        )
        return {
            "success": True,
            "message": f"Enviamos un enlace de verificación a {user['email']}. Revisa tu bandeja o spam.",
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al enviar el correo de verificación: {str(e)}")


@app.post("/api/auth/reset-password")
async def reset_password_endpoint(payload: ResetPasswordRequest):
    """Valida el token temporal y actualiza la contraseña del estudiante."""
    try:
        reset_password_with_token(
            raw_token=payload.token,
            new_password=payload.new_password,
            confirm_password=payload.confirm_password,
        )
        return {"success": True, "message": "Tu contraseña ha sido restablecida correctamente."}
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


# -------------------------------------------------------------
# ENDPOINTS REST DE PROGRESO Y EVALUACIÓN
# -------------------------------------------------------------

@app.post("/api/progress/toggle")
async def toggle_progress_endpoint(payload: ToggleProgressRequest, request: Request):
    """Alterna el estado de un módulo entre 'completed' e 'in_progress'."""
    user = get_current_user(request)
    if not user:
        raise HTTPException(status_code=401, detail="Debes iniciar sesión para guardar tu progreso.")

    progress = get_user_progress(user["id"])
    current_status = next((m["user_status"] for m in progress["modules"] if m["id"] == payload.module_id), "pending")

    new_status = "in_progress" if current_status == "completed" else "completed"
    set_module_status(user["id"], payload.module_id, new_status)

    updated_progress = get_user_progress(user["id"])
    return {
        "success": True,
        "module_id": payload.module_id,
        "new_status": new_status,
        "percentage": updated_progress["percentage"],
        "completed_count": updated_progress["completed_count"]
    }


@app.post("/api/evaluate")
async def evaluate_expression_endpoint(payload: ExpressionRequest):
    """Evalúa la expresión lógica y retorna la tabla de verdad y clasificación."""
    try:
        data = generate_truth_table_data(payload.expression)
        return data
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error interno del servidor: {str(e)}")
