# DiscretasLab 🎓

Plataforma web educativa para estudiantes de Ingeniería en Sistemas enfocada en **Matemáticas Discretas** y **Álgebra Booleana**, desarrollada con **Python (FastAPI)**, **SQLite**, **Jinja2**, **Tailwind CSS** y **KaTeX**.

---

## 🚀 Arquitectura y Características Actuales

### 1. Diseño Visual Claro y Centralizado (`app/static/css/theme.css`)
* **Paleta clara configurable con variables CSS (`:root`):** Fondo principal blanco (`#ffffff`), barra superior, menús y recuadros en azules claros (`#e0f2fe`, `#eff6ff`), y tarjetas/elementos de módulos en gris claro (`#f1f5f9`).
* **Tipografía global:** `Verdana, Geneva, Tahoma, sans-serif` aplicada en toda la plataforma.
* **Menú desplegable de Módulos a la izquierda (`partials/navbar.html`):** Botón grande y visible que despliega en una sola columna los **14 temas del curso**.

### 2. Los 14 Módulos Independientes (`/modulos/{slug}`)
Cada tema cuenta con su propio archivo HTML editable en `app/templates/modulos/` siguiendo una estructura vertical uniforme de 4 secciones:
1. **Recuadro superior para video** (`<iframe>` de YouTube o `<video>` local).
2. **Texto central explicativo** (párrafos y subtítulos editables debajo del video).
3. **Sección de imágenes de ejercicios** (conectada a `/static/images/`).
4. **Apartado de links y referencias complementarias.**

| # | Módulo | Ruta | Archivo HTML |
| :-: | :--- | :--- | :--- |
| 1 | Nivelación matemática y lógica. Conceptos, definiciones. | `/modulos/nivelacion-matematica` | `app/templates/modulos/01_nivelacion_matematica.html` |
| 2 | Lógica proposicional. | `/modulos/logica-proposicional` | `app/templates/modulos/02_logica_proposicional.html` |
| 3 | Tablas de verdad. | `/modulos/tablas-verdad` | `app/templates/modulos/03_tablas_verdad.html` |
| 4 | Teoría de conjuntos. | `/modulos/teoria-conjuntos` | `app/templates/modulos/04_teoria_conjuntos.html` |
| 5 | Diagramas de Venn. | `/modulos/diagramas-venn` | `app/templates/modulos/05_diagramas_venn.html` |
| 6 | Principios de conteo, inclusión-exclusión. | `/modulos/principios-conteo` | `app/templates/modulos/06_principios_conteo.html` |
| 7 | Principio de palomar. | `/modulos/principio-palomar` | `app/templates/modulos/07_principio_palomar.html` |
| 8 | Álgebra booleana. | `/modulos/algebra-booleana` | `app/templates/modulos/08_algebra_booleana.html` |
| 9 | Mapas de Karnaugh. | `/modulos/mapas-karnaugh` | `app/templates/modulos/09_mapas_karnaugh.html` |
| 10 | Sistema binario. | `/modulos/sistema-binario` | `app/templates/modulos/10_sistema_binario.html` |
| 11 | Operaciones aritméticas con números binarios. | `/modulos/operaciones-binarias` | `app/templates/modulos/11_operaciones_binarias.html` |
| 12 | Puertas lógicas. | `/modulos/puertas-logicas` | `app/templates/modulos/12_puertas_logicas.html` |
| 13 | Grafos. | `/modulos/grafos` | `app/templates/modulos/13_grafos.html` |
| 14 | Árboles. | `/modulos/arboles` | `app/templates/modulos/14_arboles.html` |

### 3. Motor Lógico y Calculadora de Tablas de Verdad (`/tablas-verdad`)
* **Lexer (`app/core/lexer.py`) y Parser de Descenso Recursivo (`app/core/parser.py`):** Construye un Árbol de Sintaxis Abstracta (`app/core/ast_nodes.py`) respetando la precedencia de operadores (`()`, `NOT`, `AND`, `OR`, `->`, `<->`).
* **Evaluación y Clasificación (`app/core/truth_table.py`):** Genera las $2^n$ filas canónicas, clasifica automáticamente en **Tautología**, **Contradicción** o **Contingencia**, y renderiza las fórmulas en $\LaTeX$ mediante **KaTeX**.

### 4. Autenticación, Base de Datos SQLite y Recuperación SMTP
* **Persistencia local (`app/database.py` -> `discretas.db`):** Tablas `users`, `sessions`, `user_progress`, `password_resets` y `email_verifications`.
* **Registro y Login (`/login`):**
  * **Nombre de usuario:** Máximo 25 caracteres, sin caracteres especiales (`#`, `$`, `@`, `!`, etc.).
  * **Correo electrónico:** Validación de formato estricto + verificación real del dominio en DNS (registros MX / A) + correo de confirmación vía SMTP (`/verificar-correo?token=...`).
  * **Contraseña segura:** Mínimo 6 caracteres, al menos 1 mayúscula, al menos 1 carácter especial y coincidencia exacta con el campo de confirmación. Cifrado con **PBKDF2-HMAC-SHA256** (100,000 iteraciones + *salt* aleatorio) y sesiones con cookies `HttpOnly`.
* **Perfil de Estudiante (`/perfil`):**
  * Seguimiento de avance porcentual sobre los 14 módulos.
  * Edición de datos del perfil con **bloqueo de cambio de nombre de usuario de 1 vez cada 30 días**, badge de verificación de correo y reenvío de enlace.
* **Gestión y Recuperación de Contraseña por SMTP (`app/email_service.py`):**
  * **Cambiar contraseña (`/cambiar-contrasena`):** Accesible desde Login y Perfil validando correo y contraseña actual.
  * **Olvidé mi contraseña (`/olvide-contrasena` y `/restablecer-contrasena`):** Genera un token temporal de un solo uso (hash SHA-256, válido 15 minutos) y envía el enlace mediante servidor SMTP (`STARTTLS` puerto 587 o `SSL` puerto 465). Si no hay `.env` configurado, imprime el enlace en consola para pruebas locales.

---

## 📂 Estructura del Proyecto

```text
discretas_web/
├── app/
│   ├── core/
│   │   ├── __init__.py
│   │   ├── lexer.py                  # Analizador Léxico (Tokenizador)
│   │   ├── ast_nodes.py              # Nodos del Árbol de Sintaxis Abstracta (AST)
│   │   ├── parser.py                 # Analizador Sintáctico (Descenso Recursivo)
│   │   └── truth_table.py            # Generador de tablas de verdad y LaTeX
│   ├── static/
│   │   ├── css/
│   │   │   └── theme.css             # Paleta de colores centralizada y tipografía Verdana
│   │   └── images/                   # Imágenes de ejercicios para los módulos
│   ├── templates/
│   │   ├── modulos/                  # 14 páginas HTML independientes (01..14)
│   │   ├── partials/                 # navbar.html, footer.html, banners y navegación
│   │   ├── landing.html              # Página de inicio (/)
│   │   ├── login.html                # Acceso y registro (/login)
│   │   ├── profile.html              # Panel y progreso del estudiante (/perfil)
│   │   ├── truth_table.html          # Calculadora de tablas (/tablas-verdad)
│   │   ├── change_password.html      # Cambio de contraseña (/cambiar-contrasena)
│   │   ├── forgot_password.html      # Solicitud por correo (/olvide-contrasena)
│   │   ├── reset_password.html       # Restablecimiento con token (/restablecer-contrasena)
│   │   └── verify_email.html         # Confirmación de correo (/verificar-correo)
│   ├── database.py                   # SQLite, auth, reglas de perfil, tokens y catálogo
│   ├── email_service.py              # Envío SMTP (STARTTLS/SSL) y lectura de .env
│   └── main.py                       # Servidor FastAPI, vistas HTML y API REST
├── tests/
│   └── test_parser.py                # Pruebas unitarias del parser y tablas
├── .env.example                      # Plantilla de configuración SMTP
├── .gitignore                        # Ignora .env, discretas.db, venv/ y __pycache__/
├── requirements.txt                  # Dependencias Python
└── run.py                            # Script de arranque local (Uvicorn)
```

---

## 🛠️ Instalación y Ejecución (Windows / PowerShell)

1. **Clonar el repositorio (si estás en una computadora nueva):**
   ```powershell
   git clone https://github.com/GMC2702/discretas_web.git
   cd discretas_web
   ```

2. **Crear entorno virtual e instalar dependencias:**
   ```powershell
   python -m venv venv
   .\venv\Scripts\python.exe -m pip install -r requirements.txt
   ```

3. **Configurar variables SMTP (opcional para correos reales):**
   ```powershell
   Copy-Item .env.example .env
   ```
   Edita `.env` con tu `SMTP_HOST`, `SMTP_PORT`, `SMTP_USER` y `SMTP_PASSWORD` (por ejemplo, una *Contraseña de aplicación* de 16 caracteres de Gmail).

4. **Ejecutar pruebas del parser:**
   ```powershell
   .\venv\Scripts\python.exe -m tests.test_parser
   ```

5. **Iniciar el servidor de desarrollo:**
   ```powershell
   .\venv\Scripts\python.exe run.py
   ```
   Abre en tu navegador: `http://127.0.0.1:8000`

---

## 🗺️ Próximos Pasos (Hoja de Ruta)

1. **Módulo Interactivo de Mapas de Karnaugh (K-Maps):**
   * Cuadrícula interactiva de 2 a 5 variables ordenada en código Gray (`00, 01, 11, 10`).
   * Algoritmo de minimización (Quine-McCluskey / detección visual de lazos) con extracción automática de Suma de Productos (SOP) y Producto de Sumas (POS).
2. **Carga de contenido en los 14 módulos HTML:**
   * Insertar videos explicativos, párrafos teóricos, imágenes de ejercicios en `app/static/images/` y referencias en cada archivo de `app/templates/modulos/`.
3. **Nuevas herramientas interactivas:**
   * Calculadoras/visualizadores para Teoría de Conjuntos (Diagramas de Venn), Conversión/Aritmética Binaria y Grafos/Árboles.
4. **Despliegue en producción:**
   * Migrar de SQLite a PostgreSQL para hostings con disco efímero, activar `secure=True` en cookies bajo HTTPS y configurar `APP_BASE_URL` con el dominio final.
