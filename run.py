"""
Script para iniciar el servidor de desarrollo local.
Ejecuta: python run.py
"""

import uvicorn

if __name__ == "__main__":
    print("Iniciando DiscretasLab en http://127.0.0.1:8000 ...")
    uvicorn.run("app.main:app", host="127.0.0.1", port=8000, reload=True)
