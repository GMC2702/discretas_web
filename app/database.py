"""
Módulo de Base de Datos y Autenticación con SQLite.

¿Qué hace este archivo?
1. Crea y gestiona una base de datos local SQLite ('discretas.db').
2. Maneja usuarios (registro, autenticación segura con PBKDF2 y salt).
3. Gestiona sesiones mediante cookies/tokens seguros con 'secrets'.
4. Controla el progreso de módulos de cada estudiante (pendientes, en progreso, completados).
"""

import sqlite3
import hashlib
import math
import random
import re
import secrets
import socket
import struct
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Optional, Dict, Any, List

# Ruta a la base de datos en la raíz del proyecto
DB_PATH = Path(__file__).resolve().parent.parent / "discretas.db"

# Catálogo centralizado de módulos educativos de la plataforma (14 temas)
MODULES = [
    {
        "number": 1,
        "id": "nivelacion-matematica",
        "slug": "nivelacion-matematica",
        "title": "Nivelación matemática y lógica. Conceptos, definiciones.",
        "category": "Fundamentos",
        "desc": "Bases conceptuales, lenguaje matemático y definiciones iniciales para la asignatura.",
        "url": "/modulos/nivelacion-matematica",
        "template": "modulos/01_nivelacion_matematica.html",
        "status": "available",
        "icon": "01"
    },
    {
        "number": 2,
        "id": "logica-proposicional",
        "slug": "logica-proposicional",
        "title": "Lógica proposicional.",
        "category": "Lógica Matemática",
        "desc": "Proposiciones, conectivos lógicos, formalización y equivalencias.",
        "url": "/modulos/logica-proposicional",
        "template": "modulos/02_logica_proposicional.html",
        "status": "available",
        "icon": "02"
    },
    {
        "number": 3,
        "id": "tablas-verdad",
        "slug": "tablas-verdad",
        "title": "Tablas de verdad.",
        "category": "Lógica Matemática",
        "desc": "Evaluación de proposiciones compuestas, tautologías, contradicciones y contingencias.",
        "url": "/modulos/tablas-verdad",
        "template": "modulos/03_tablas_verdad.html",
        "status": "available",
        "icon": "03"
    },
    {
        "number": 4,
        "id": "teoria-conjuntos",
        "slug": "teoria-conjuntos",
        "title": "Teoría de conjuntos.",
        "category": "Conjuntos y Conteo",
        "desc": "Pertenencia, subconjuntos, operaciones fundamentales y leyes de conjuntos.",
        "url": "/modulos/teoria-conjuntos",
        "template": "modulos/04_teoria_conjuntos.html",
        "status": "available",
        "icon": "04"
    },
    {
        "number": 5,
        "id": "diagramas-venn",
        "slug": "diagramas-venn",
        "title": "Diagramas de Venn.",
        "category": "Conjuntos y Conteo",
        "desc": "Representación gráfica de conjuntos, regiones y verificación visual de identidades.",
        "url": "/modulos/diagramas-venn",
        "template": "modulos/05_diagramas_venn.html",
        "status": "available",
        "icon": "05"
    },
    {
        "number": 6,
        "id": "principios-conteo",
        "slug": "principios-conteo",
        "title": "Principios de conteo, inclusión-exclusión.",
        "category": "Conjuntos y Conteo",
        "desc": "Regla de la suma, del producto y principio de inclusión-exclusión.",
        "url": "/modulos/principios-conteo",
        "template": "modulos/06_principios_conteo.html",
        "status": "available",
        "icon": "06"
    },
    {
        "number": 7,
        "id": "principio-palomar",
        "slug": "principio-palomar",
        "title": "Principio de palomar.",
        "category": "Conjuntos y Conteo",
        "desc": "Principio de Dirichlet (palomar) simple y generalizado aplicado a problemas discretos.",
        "url": "/modulos/principio-palomar",
        "template": "modulos/07_principio_palomar.html",
        "status": "available",
        "icon": "07"
    },
    {
        "number": 8,
        "id": "algebra-booleana",
        "slug": "algebra-booleana",
        "title": "Álgebra booleana.",
        "category": "Álgebra Booleana",
        "desc": "Postulados, teoremas fundamentales, dualidad y simplificación algebraica.",
        "url": "/modulos/algebra-booleana",
        "template": "modulos/08_algebra_booleana.html",
        "status": "available",
        "icon": "08"
    },
    {
        "number": 9,
        "id": "mapas-karnaugh",
        "slug": "mapas-karnaugh",
        "title": "Mapas de Karnaugh.",
        "category": "Álgebra Booleana",
        "desc": "Minimización visual de funciones booleanas mediante agrupamiento y código Gray.",
        "url": "/modulos/mapas-karnaugh",
        "template": "modulos/09_mapas_karnaugh.html",
        "status": "available",
        "icon": "09"
    },
    {
        "number": 10,
        "id": "sistema-binario",
        "slug": "sistema-binario",
        "title": "Sistema binario.",
        "category": "Sistemas Digitales",
        "desc": "Representación en base 2, conversiones decimal-binario, octal y hexadecimal.",
        "url": "/modulos/sistema-binario",
        "template": "modulos/10_sistema_binario.html",
        "status": "available",
        "icon": "10"
    },
    {
        "number": 11,
        "id": "operaciones-binarias",
        "slug": "operaciones-binarias",
        "title": "Operaciones aritméticas con números binarios.",
        "category": "Sistemas Digitales",
        "desc": "Suma, resta, complemento a 1 y complemento a 2, multiplicación y división binaria.",
        "url": "/modulos/operaciones-binarias",
        "template": "modulos/11_operaciones_binarias.html",
        "status": "available",
        "icon": "11"
    },
    {
        "number": 12,
        "id": "puertas-logicas",
        "slug": "puertas-logicas",
        "title": "Puertas lógicas.",
        "category": "Sistemas Digitales",
        "desc": "Compuertas AND, OR, NOT, NAND, NOR, XOR, XNOR y circuitos combinacionales.",
        "url": "/modulos/puertas-logicas",
        "template": "modulos/12_puertas_logicas.html",
        "status": "available",
        "icon": "12"
    },
    {
        "number": 13,
        "id": "grafos",
        "slug": "grafos",
        "title": "Grafos.",
        "category": "Estructuras Discretas",
        "desc": "Vértices, aristas, matrices de adyacencia, grafos dirigidos, caminos y recorridos.",
        "url": "/modulos/grafos",
        "template": "modulos/13_grafos.html",
        "status": "available",
        "icon": "13"
    },
    {
        "number": 14,
        "id": "arboles",
        "slug": "arboles",
        "title": "Árboles.",
        "category": "Estructuras Discretas",
        "desc": "Propiedades de árboles, árboles enraizados, binarios y árboles de expansión.",
        "url": "/modulos/arboles",
        "template": "modulos/14_arboles.html",
        "status": "available",
        "icon": "14"
    }
]


def get_module_by_slug(slug: str) -> Optional[Dict[str, Any]]:
    """Busca un módulo por su slug en el catálogo."""
    return next((m for m in MODULES if m["slug"] == slug), None)


def get_module_neighbors(slug: str) -> tuple[Optional[Dict[str, Any]], Optional[Dict[str, Any]]]:
    """Retorna los módulos anterior y siguiente para navegación secuencial."""
    for idx, mod in enumerate(MODULES):
        if mod["slug"] == slug:
            prev_mod = MODULES[idx - 1] if idx > 0 else None
            next_mod = MODULES[idx + 1] if idx < len(MODULES) - 1 else None
            return prev_mod, next_mod
    return None, None


def get_db_connection():
    """Retorna una conexión a la base de datos con acceso por nombre de columna (sqlite3.Row)."""
    conn = sqlite3.connect(str(DB_PATH))
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    """Inicializa las tablas necesarias si no existen."""
    conn = get_db_connection()
    cursor = conn.cursor()

    # Tabla de Usuarios
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            email TEXT UNIQUE NOT NULL,
            name TEXT NOT NULL,
            university TEXT NOT NULL,
            password_hash TEXT NOT NULL,
            salt TEXT NOT NULL,
            last_name_change TEXT DEFAULT NULL,
            is_verified INTEGER NOT NULL DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
    """)

    # Migración segura para bases de datos ya creadas sin las columnas nuevas
    cursor.execute("PRAGMA table_info(users)")
    existing_cols = {row["name"] for row in cursor.fetchall()}
    if "last_name_change" not in existing_cols:
        cursor.execute("ALTER TABLE users ADD COLUMN last_name_change TEXT DEFAULT NULL")
    if "is_verified" not in existing_cols:
        cursor.execute("ALTER TABLE users ADD COLUMN is_verified INTEGER NOT NULL DEFAULT 1")

    # Tabla de Sesiones (para autenticación con cookies)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS sessions (
            token TEXT PRIMARY KEY,
            user_id INTEGER NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE
        );
    """)

    # Tabla de Progreso de Módulos por Estudiante
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS user_progress (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            module_id TEXT NOT NULL,
            status TEXT NOT NULL CHECK(status IN ('in_progress', 'completed')),
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            UNIQUE(user_id, module_id),
            FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE
        );
    """)

    # Tabla de Tokens Temporales para Recuperación de Contraseña
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS password_resets (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            token_hash TEXT UNIQUE NOT NULL,
            expires_at TEXT NOT NULL,
            used INTEGER NOT NULL DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE
        );
    """)

    # Tabla de Tokens de Verificación de Correo Electrónico
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS email_verifications (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            token_hash TEXT UNIQUE NOT NULL,
            expires_at TEXT NOT NULL,
            used INTEGER NOT NULL DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE
        );
    """)

    conn.commit()
    conn.close()


# -------------------------------------------------------------
# SEGURIDAD Y HASHING (Estándar PBKDF2 de Python)
# -------------------------------------------------------------

def hash_password(password: str, salt: Optional[str] = None) -> tuple[str, str]:
    """Genera un hash seguro usando PBKDF2-HMAC-SHA256 con salt aleatorio."""
    if not salt:
        salt = secrets.token_hex(16)
    pw_hash = hashlib.pbkdf2_hmac(
        'sha256',
        password.encode('utf-8'),
        salt.encode('utf-8'),
        iterations=100_000
    ).hex()
    return pw_hash, salt


def verify_password(password: str, stored_hash: str, salt: str) -> bool:
    """Verifica si la contraseña coincide con el hash almacenado."""
    calc_hash, _ = hash_password(password, salt)
    return secrets.compare_digest(calc_hash, stored_hash)


# -------------------------------------------------------------
# OPERACIONES DE USUARIO Y SESIÓN
# -------------------------------------------------------------

MAX_USERNAME_LENGTH = 25
USERNAME_REGEX = re.compile(r"^[A-Za-zÁÉÍÓÚÜÑáéíóúüñ0-9 _-]+$")
EMAIL_REGEX = re.compile(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$")


def validate_username(name: str) -> str:
    """
    Valida el nombre de usuario:
    - No vacío.
    - Máximo 25 caracteres.
    - Sin caracteres especiales (#, $, @, !, etc.); solo letras, números, espacios, '-' y '_'.
    """
    name_clean = name.strip()
    if not name_clean:
        raise ValueError("El nombre de usuario no puede estar vacío.")
    if len(name_clean) > MAX_USERNAME_LENGTH:
        raise ValueError(f"El nombre de usuario no puede superar los {MAX_USERNAME_LENGTH} caracteres.")
    if not USERNAME_REGEX.match(name_clean):
        raise ValueError(
            "El nombre de usuario no puede contener caracteres especiales (#, $, @, !, etc.). "
            "Solo se permiten letras, números, espacios, guion (-) y guion bajo (_)."
        )
    return name_clean


def _domain_has_mx_record(domain: str, dns_server: str, timeout: float = 2.0) -> Optional[bool]:
    """Consulta registros DNS MX (QTYPE=15) por UDP. Retorna None si hay error de red/timeout."""
    try:
        ascii_domain = domain.encode("idna").decode("ascii")
        tx_id = random.randint(0, 65535)
        header = struct.pack("!HHHHHH", tx_id, 0x0100, 1, 0, 0, 0)
        qname = b"".join(bytes([len(p)]) + p.encode("ascii") for p in ascii_domain.split(".")) + b"\x00"
        packet = header + qname + struct.pack("!HH", 15, 1)

        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
            sock.settimeout(timeout)
            sock.sendto(packet, (dns_server, 53))
            data, _ = sock.recvfrom(512)

        if len(data) < 12:
            return None
        _, flags, _, ancount, _, _ = struct.unpack("!HHHHHH", data[:12])
        rcode = flags & 0x0F
        if rcode == 0 and ancount > 0:
            return True
        if rcode in (0, 3):  # NOERROR sin MX o NXDOMAIN
            return False
        return None
    except OSError:
        return None


def _domain_can_receive_email(domain: str) -> bool:
    """
    Verifica si el dominio existe en DNS y posee registros MX (o A/AAAA como respaldo RFC 5321).
    Si no hay conexión a internet para consultar DNS, permite continuar sin bloquear.
    """
    saw_network_response = False
    for dns_ip in ("8.8.8.8", "1.1.1.1"):
        res = _domain_has_mx_record(domain, dns_ip)
        if res is True:
            return True
        if res is False:
            saw_network_response = True
            break

    try:
        socket.getaddrinfo(domain.encode("idna").decode("ascii"), None)
        return True
    except socket.gaierror:
        # Si DNS respondió explícitamente que no existe (o getaddrinfo falló tras respuesta DNS)
        return not saw_network_response


def validate_email_address(email: str, check_dns: bool = True) -> str:
    """
    Valida formato estricto del correo electrónico y verifica que su dominio sea real en DNS.
    """
    email_clean = email.strip().lower()
    if not email_clean or ".." in email_clean or not EMAIL_REGEX.match(email_clean):
        raise ValueError("Ingresa un correo electrónico con formato válido (ej: usuario@gmail.com).")

    domain = email_clean.split("@", 1)[1]
    if domain.startswith(".") or domain.startswith("-") or domain.endswith("-"):
        raise ValueError("El dominio del correo electrónico no es válido.")

    if check_dns and not _domain_can_receive_email(domain):
        raise ValueError(
            f"El dominio '{domain}' no existe o no puede recibir correos electrónicos. "
            "Por favor ingresa un correo verídico."
        )
    return email_clean


def validate_password_strength(password: str, confirm_password: str) -> None:
    """
    Valida que la contraseña cumpla con los requisitos de seguridad:
    - Al menos 6 caracteres.
    - Al menos una letra mayúscula.
    - Al menos un carácter especial (ej. $, #, @, !).
    - Coincidencia exacta con la confirmación.
    """
    if len(password) < 6:
        raise ValueError("La contraseña debe tener al menos 6 caracteres.")
    if not any(ch.isupper() for ch in password):
        raise ValueError("La contraseña debe incluir al menos una letra mayúscula.")
    if not any(not ch.isalnum() and not ch.isspace() for ch in password):
        raise ValueError("La contraseña debe incluir al menos un carácter especial (por ejemplo: $, #, @, !).")
    if password != confirm_password:
        raise ValueError("Las contraseñas no coinciden. Ambas deben ser exactamente iguales.")


def register_user(name: str, email: str, password: str, confirm_password: str, university: str = "") -> Dict[str, Any]:
    """Registra a un nuevo estudiante en la base de datos."""
    name_clean = validate_username(name)
    email_clean = validate_email_address(email, check_dns=True)
    univ_clean = university.strip()

    validate_password_strength(password, confirm_password)

    pw_hash, salt = hash_password(password)

    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("""
            INSERT INTO users (name, email, university, password_hash, salt, is_verified)
            VALUES (?, ?, ?, ?, ?, 0)
        """, (name_clean, email_clean, univ_clean, pw_hash, salt))
        user_id = cursor.lastrowid

        # Por defecto, marcar 'tablas-verdad' como en progreso
        cursor.execute("""
            INSERT INTO user_progress (user_id, module_id, status)
            VALUES (?, 'tablas-verdad', 'in_progress')
        """, (user_id,))

        conn.commit()
        return {
            "id": user_id,
            "name": name_clean,
            "email": email_clean,
            "university": univ_clean,
            "is_verified": 0,
        }
    except sqlite3.IntegrityError:
        raise ValueError("Este correo electrónico ya está registrado.")
    finally:
        conn.close()


def authenticate_user(email: str, password: str) -> Optional[Dict[str, Any]]:
    """Verifica credenciales y retorna los datos del usuario si son correctos."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM users WHERE email = ?", (email.strip().lower(),))
    user = cursor.fetchone()
    conn.close()

    if not user:
        return None

    if verify_password(password, user["password_hash"], user["salt"]):
        return {
            "id": user["id"],
            "name": user["name"],
            "email": user["email"],
            "university": user["university"]
        }
    return None


def create_session(user_id: int) -> str:
    """Genera un token de sesión seguro y lo guarda en la base de datos."""
    token = secrets.token_urlsafe(32)
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("INSERT INTO sessions (token, user_id) VALUES (?, ?)", (token, user_id))
    conn.commit()
    conn.close()
    return token


def get_user_from_session(token: Optional[str]) -> Optional[Dict[str, Any]]:
    """Recupera la información del usuario autenticado a partir de su token de cookie."""
    if not token:
        return None

    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT u.id, u.name, u.email, u.university, u.last_name_change, u.is_verified, u.created_at
        FROM sessions s
        JOIN users u ON s.user_id = u.id
        WHERE s.token = ?
    """, (token,))
    user = cursor.fetchone()
    conn.close()

    if user:
        return dict(user)
    return None


NAME_CHANGE_COOLDOWN_DAYS = 30


def _parse_iso_datetime(value: str) -> datetime:
    """Convierte un timestamp ISO o SQLite a datetime UTC con zona horaria."""
    dt = datetime.fromisoformat(value)
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt


def get_name_change_status(last_name_change: Optional[str]) -> Dict[str, Any]:
    """Calcula si el usuario puede cambiar su nombre o cuántos días faltan (regla de 30 días)."""
    if not last_name_change:
        return {
            "can_change_name": True,
            "days_remaining": 0,
            "next_available_date": None,
            "last_changed_date": None,
        }

    last_dt = _parse_iso_datetime(last_name_change)
    next_dt = last_dt + timedelta(days=NAME_CHANGE_COOLDOWN_DAYS)
    now_dt = datetime.now(timezone.utc)

    if now_dt >= next_dt:
        return {
            "can_change_name": True,
            "days_remaining": 0,
            "next_available_date": None,
            "last_changed_date": last_dt.strftime("%d/%m/%Y"),
        }

    remaining_seconds = (next_dt - now_dt).total_seconds()
    days_remaining = max(1, math.ceil(remaining_seconds / 86400))
    return {
        "can_change_name": False,
        "days_remaining": days_remaining,
        "next_available_date": next_dt.strftime("%d/%m/%Y"),
        "last_changed_date": last_dt.strftime("%d/%m/%Y"),
    }


def update_user_profile(user_id: int, name: str, university: str, email: str) -> Dict[str, Any]:
    """
    Actualiza los datos del usuario.
    - 'university' y 'email' se pueden editar en cualquier momento.
    - 'name' solo puede modificarse una vez cada 30 días (máx 25 caracteres, sin especiales).
    """
    name_clean = validate_username(name)
    univ_clean = university.strip()
    email_clean = validate_email_address(email, check_dns=True)

    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT id, name, email, university, last_name_change, is_verified FROM users WHERE id = ?", (user_id,))
    current = cursor.fetchone()
    if not current:
        conn.close()
        raise ValueError("Usuario no encontrado.")

    new_last_name_change = current["last_name_change"]
    name_changed = name_clean != current["name"]
    email_changed = email_clean != current["email"]
    new_is_verified = 0 if email_changed else current["is_verified"]

    if name_changed:
        status = get_name_change_status(current["last_name_change"])
        if not status["can_change_name"]:
            conn.close()
            raise ValueError(
                f"Solo puedes cambiar tu nombre de usuario una vez cada {NAME_CHANGE_COOLDOWN_DAYS} días. "
                f"Podrás cambiarlo nuevamente en {status['days_remaining']} día(s) "
                f"(a partir del {status['next_available_date']})."
            )
        new_last_name_change = datetime.now(timezone.utc).isoformat()

    try:
        cursor.execute(
            """
            UPDATE users
            SET name = ?, university = ?, email = ?, last_name_change = ?, is_verified = ?
            WHERE id = ?
            """,
            (name_clean, univ_clean, email_clean, new_last_name_change, new_is_verified, user_id),
        )
        conn.commit()
    except sqlite3.IntegrityError:
        raise ValueError("Ese correo electrónico ya está en uso por otra cuenta.")
    finally:
        conn.close()

    return {
        "id": user_id,
        "name": name_clean,
        "university": univ_clean,
        "email": email_clean,
        "is_verified": new_is_verified,
        "email_changed": email_changed,
        "last_name_change": new_last_name_change,
        "name_changed": name_changed,
        "name_change_status": get_name_change_status(new_last_name_change),
    }


def change_user_password(user_id: int, current_password: str, new_password: str, confirm_password: str) -> None:
    """Verifica la contraseña actual y actualiza a una nueva contraseña con un nuevo salt."""
    if not current_password:
        raise ValueError("Debes ingresar tu contraseña actual.")
    validate_password_strength(new_password, confirm_password)
    if new_password == current_password:
        raise ValueError("La nueva contraseña debe ser diferente a la actual.")

    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT password_hash, salt FROM users WHERE id = ?", (user_id,))
    user = cursor.fetchone()
    if not user:
        conn.close()
        raise ValueError("Usuario no encontrado.")

    if not verify_password(current_password, user["password_hash"], user["salt"]):
        conn.close()
        raise ValueError("La contraseña actual es incorrecta.")

    new_hash, new_salt = hash_password(new_password)
    cursor.execute(
        "UPDATE users SET password_hash = ?, salt = ? WHERE id = ?",
        (new_hash, new_salt, user_id),
    )
    conn.commit()
    conn.close()


def change_password_by_email(email: str, current_password: str, new_password: str, confirm_password: str) -> None:
    """Cambia la contraseña autenticando mediante correo electrónico y contraseña actual."""
    email_clean = email.strip().lower()
    if not email_clean or "@" not in email_clean:
        raise ValueError("Ingresa un correo electrónico válido.")

    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT id FROM users WHERE email = ?", (email_clean,))
    row = cursor.fetchone()
    conn.close()

    if not row:
        raise ValueError("Correo o contraseña actual incorrectos.")

    change_user_password(row["id"], current_password, new_password, confirm_password)


# -------------------------------------------------------------
# RECUPERACIÓN DE CONTRASEÑA POR CORREO (TOKENS TEMPORALES)
# -------------------------------------------------------------

def _hash_reset_token(raw_token: str) -> str:
    """Calcula el hash SHA-256 del token para no guardar tokens en texto plano."""
    return hashlib.sha256(raw_token.encode("utf-8")).hexdigest()


def create_password_reset_token(email: str, ttl_minutes: int = 15) -> Optional[Dict[str, Any]]:
    """
    Genera un token de recuperación de un solo uso válido por `ttl_minutes` minutos.
    Retorna None si el correo no está registrado.
    """
    email_clean = email.strip().lower()
    if not email_clean or "@" not in email_clean:
        raise ValueError("Ingresa un correo electrónico válido.")

    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT id, name, email FROM users WHERE email = ?", (email_clean,))
    user = cursor.fetchone()
    if not user:
        conn.close()
        return None

    # Invalidar tokens previos no usados de este usuario
    cursor.execute("UPDATE password_resets SET used = 1 WHERE user_id = ? AND used = 0", (user["id"],))

    raw_token = secrets.token_urlsafe(32)
    token_hash = _hash_reset_token(raw_token)
    expires_at = (datetime.now(timezone.utc) + timedelta(minutes=ttl_minutes)).isoformat()

    cursor.execute(
        """
        INSERT INTO password_resets (user_id, token_hash, expires_at)
        VALUES (?, ?, ?)
        """,
        (user["id"], token_hash, expires_at),
    )
    conn.commit()
    conn.close()

    return {
        "user": dict(user),
        "token": raw_token,
        "expires_minutes": ttl_minutes,
    }


def verify_password_reset_token(raw_token: str) -> Optional[Dict[str, Any]]:
    """Verifica que el token exista, no haya sido usado y no haya expirado."""
    token_clean = (raw_token or "").strip()
    if not token_clean:
        return None

    token_hash = _hash_reset_token(token_clean)
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute(
        """
        SELECT pr.id AS reset_id, pr.user_id, pr.expires_at, pr.used, u.email, u.name
        FROM password_resets pr
        JOIN users u ON pr.user_id = u.id
        WHERE pr.token_hash = ?
        """,
        (token_hash,),
    )
    row = cursor.fetchone()
    conn.close()

    if not row or row["used"] != 0:
        return None

    expires_dt = _parse_iso_datetime(row["expires_at"])
    if datetime.now(timezone.utc) > expires_dt:
        return None

    return {
        "reset_id": row["reset_id"],
        "user_id": row["user_id"],
        "email": row["email"],
        "name": row["name"],
    }


def reset_password_with_token(raw_token: str, new_password: str, confirm_password: str) -> None:
    """Valida el token temporal, actualiza la contraseña, marca el token como usado e invalida sesiones."""
    token_info = verify_password_reset_token(raw_token)
    if not token_info:
        raise ValueError("El enlace de recuperación es inválido o ha expirado. Solicita uno nuevo.")

    validate_password_strength(new_password, confirm_password)
    new_hash, new_salt = hash_password(new_password)

    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute(
        "UPDATE users SET password_hash = ?, salt = ? WHERE id = ?",
        (new_hash, new_salt, token_info["user_id"]),
    )
    cursor.execute("UPDATE password_resets SET used = 1 WHERE id = ?", (token_info["reset_id"],))
    # Cerrar sesiones anteriores por seguridad tras un restablecimiento
    cursor.execute("DELETE FROM sessions WHERE user_id = ?", (token_info["user_id"],))
    conn.commit()
    conn.close()


# -------------------------------------------------------------
# VERIFICACIÓN DE CORREO ELECTRÓNICO (PROPIEDAD DEL BUZÓN)
# -------------------------------------------------------------

def create_email_verification_token(user_id: int, ttl_minutes: int = 60) -> Dict[str, Any]:
    """Genera un token temporal de un solo uso para verificar la propiedad del correo."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT id, name, email FROM users WHERE id = ?", (user_id,))
    user = cursor.fetchone()
    if not user:
        conn.close()
        raise ValueError("Usuario no encontrado.")

    cursor.execute("UPDATE email_verifications SET used = 1 WHERE user_id = ? AND used = 0", (user_id,))

    raw_token = secrets.token_urlsafe(32)
    token_hash = _hash_reset_token(raw_token)
    expires_at = (datetime.now(timezone.utc) + timedelta(minutes=ttl_minutes)).isoformat()

    cursor.execute(
        "INSERT INTO email_verifications (user_id, token_hash, expires_at) VALUES (?, ?, ?)",
        (user_id, token_hash, expires_at),
    )
    conn.commit()
    conn.close()

    return {
        "user": dict(user),
        "token": raw_token,
        "expires_minutes": ttl_minutes,
    }


def verify_email_token(raw_token: str) -> Optional[Dict[str, Any]]:
    """Valida el token de verificación y marca la cuenta como verificada (`is_verified = 1`)."""
    token_clean = (raw_token or "").strip()
    if not token_clean:
        return None

    token_hash = _hash_reset_token(token_clean)
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute(
        """
        SELECT ev.id AS ev_id, ev.user_id, ev.expires_at, ev.used, u.email, u.name
        FROM email_verifications ev
        JOIN users u ON ev.user_id = u.id
        WHERE ev.token_hash = ?
        """,
        (token_hash,),
    )
    row = cursor.fetchone()
    if not row or row["used"] != 0:
        conn.close()
        return None

    if datetime.now(timezone.utc) > _parse_iso_datetime(row["expires_at"]):
        conn.close()
        return None

    cursor.execute("UPDATE users SET is_verified = 1 WHERE id = ?", (row["user_id"],))
    cursor.execute("UPDATE email_verifications SET used = 1 WHERE id = ?", (row["ev_id"],))
    conn.commit()
    conn.close()

    return {"user_id": row["user_id"], "email": row["email"], "name": row["name"]}


def delete_session(token: str):
    """Cierra la sesión eliminando el token de la base de datos."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM sessions WHERE token = ?", (token,))
    conn.commit()
    conn.close()


# -------------------------------------------------------------
# CONTROL DE PROGRESO DE MÓDULOS
# -------------------------------------------------------------

def get_user_progress(user_id: int) -> Dict[str, Any]:
    """
    Obtiene el estado de avance del estudiante en todos los módulos de la plataforma.
    Calcula porcentaje general, módulos completados y módulos pendientes.
    """
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT module_id, status FROM user_progress WHERE user_id = ?", (user_id,))
    progress_rows = {row["module_id"]: row["status"] for row in cursor.fetchall()}
    conn.close()

    modules_state = []
    completed_count = 0

    for m in MODULES:
        mod_status = progress_rows.get(m["id"], "pending")
        if mod_status == "completed":
            completed_count += 1

        modules_state.append({
            **m,
            "user_status": mod_status,  # 'completed', 'in_progress', 'pending'
        })

    total_modules = len(MODULES)
    percentage = int((completed_count / total_modules) * 100) if total_modules > 0 else 0

    return {
        "modules": modules_state,
        "completed_count": completed_count,
        "total_modules": total_modules,
        "percentage": percentage
    }


def set_module_status(user_id: int, module_id: str, status: str):
    """Actualiza el progreso de un módulo ('in_progress' o 'completed')."""
    if status not in ("in_progress", "completed", "pending"):
        raise ValueError("Estado no válido")

    conn = get_db_connection()
    cursor = conn.cursor()
    if status == "pending":
        cursor.execute("DELETE FROM user_progress WHERE user_id = ? AND module_id = ?", (user_id, module_id))
    else:
        cursor.execute("""
            INSERT INTO user_progress (user_id, module_id, status, updated_at)
            VALUES (?, ?, ?, CURRENT_TIMESTAMP)
            ON CONFLICT(user_id, module_id) DO UPDATE SET status = excluded.status, updated_at = CURRENT_TIMESTAMP
        """, (user_id, module_id, status))
    conn.commit()
    conn.close()
