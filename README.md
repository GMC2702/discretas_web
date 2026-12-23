# DiscretasLab 🎓

Plataforma educativa para estudiantes de Ingeniería en Sistemas enfocada en **Matemáticas Discretas** y **Álgebra Booleana**.

## 🚀 Características Actuales (MVP)
* **Analizador Léxico y Sintáctico (Lexer & Parser):** Analiza expresiones booleanas respetando jerarquía de operadores mediante descenso recursivo.
* **Generador de Tablas de Verdad:** Evalúa todas las $2^n$ combinaciones posibles.
* **Clasificación Lógica Automática:** Identifica si una proposición es una **Tautología**, **Contradicción** o **Contingencia**.
* **Visualización Matemática:** Renderizado en tiempo real con tipografía tipo $\LaTeX$ gracias a **KaTeX**.
* **Interfaz Moderna:** Diseñada con **Tailwind CSS**, soporte para modo oscuro e inserción rápida de operadores lógicos ($\neg, \land, \lor, \to, \leftrightarrow$).

---

## 📂 Estructura del Proyecto

```text
discretas_web/
├── app/
│   ├── core/
│   │   ├── lexer.py          # Analizador Léxico (Tokenizador)
│   │   ├── ast_nodes.py      # Nodos del Árbol de Sintaxis Abstracta (AST)
│   │   ├── parser.py         # Analizador Sintáctico (Descenso Recursivo)
│   │   └── truth_table.py    # Generador y clasificador de tablas de verdad
│   ├── templates/
│   │   └── index.html        # Interfaz web con Tailwind CSS y KaTeX
│   └── main.py               # Aplicación FastAPI y rutas REST
├── tests/
│   └── test_parser.py        # Pruebas unitarias
├── run.py                    # Script de inicio rápido del servidor
└── requirements.txt          # Dependencias (FastAPI, Uvicorn, Jinja2)
```

---

## 🛠️ Cómo Ejecutar el Proyecto

1. **Activar el entorno virtual:**
   * En Windows (PowerShell):
     ```powershell
     .\venv\Scripts\Activate.ps1
     ```

2. **Iniciar el servidor:**
   ```bash
   python run.py
   ```

3. **Abrir en tu navegador:**
   Visita `http://127.0.0.1:8000`
