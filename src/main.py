
import os
import secrets
import logging

from fastapi import (
    FastAPI,
    UploadFile,
    File,
    Form,
    HTTPException,
    Security
)

from fastapi.security import APIKeyHeader
from sqlalchemy import text

from .database import engine
from .detector import analizar_imagen, MODO_DEMO
from .devoluciones import registrar_devolucion


app = FastAPI(
    title="Sistema de Devoluciones IA",
    description="Análisis de botellas mediante YOLO11n",
    version="1.0.0"
)

logger = logging.getLogger(__name__)

API_KEY = os.getenv("API_KEY")

if not API_KEY:
    raise RuntimeError("API_KEY no configurada.")

api_key_header = APIKeyHeader(
    name="X-API-Key",
    auto_error=False
)

MAX_IMAGE_SIZE = 5 * 1024 * 1024


def verificar_api_key(
    key: str = Security(api_key_header)
):
    if not key or not secrets.compare_digest(
        key, API_KEY
    ):
        raise HTTPException(
            status_code=401,
            detail="API Key inválida"
        )


@app.get("/")
def inicio():
    return {
        "servicio": "Sistema de Devoluciones IA",
        "estado": "online"
    }


@app.get("/health")
def health():

    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))

        return {
            "api": "online",
            "mysql": "online",
            "modelo": "cargado"
        }

    except Exception:
        raise HTTPException(
            status_code=503,
            detail="Base de datos no disponible"
        )


@app.post(
    "/devoluciones",
    status_code=201,
    dependencies=[Security(verificar_api_key)]
)
def crear_devolucion(
    cliente: str = Form(..., max_length=150),
    telegram_chat_id: int = Form(...),
    numero_pedido: str = Form(..., max_length=50),
    foto_producto: UploadFile = File(...)
):

    imagen_bytes = foto_producto.file.read(
        MAX_IMAGE_SIZE + 1
    )

    if len(imagen_bytes) > MAX_IMAGE_SIZE:
        raise HTTPException(
            status_code=413,
            detail="La imagen supera los 5 MB"
        )

    if not imagen_bytes:
        raise HTTPException(
            status_code=400,
            detail="La imagen está vacía"
        )

    if not cliente.strip() or not numero_pedido.strip():
        raise HTTPException(
            status_code=400,
            detail="Cliente y pedido son obligatorios"
        )

    try:
        analisis = analizar_imagen(imagen_bytes)

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except Exception:
        logger.exception("Error durante inferencia")
        raise HTTPException(
            status_code=500,
            detail="Error al analizar la imagen"
        )

    try:
        codigo_caso = registrar_devolucion(
            cliente=cliente.strip(),
            telegram_chat_id=telegram_chat_id,
            numero_pedido=numero_pedido.strip(),
            foto_producto=imagen_bytes,
            analisis=analisis
        )

    except Exception:
        logger.exception("Error de base de datos")
        raise HTTPException(
            status_code=500,
            detail="No se pudo registrar la devolución"
        )

    return {
        "codigo_caso": codigo_caso,
        "cliente": cliente,
        "numero_pedido": numero_pedido,
        "modo_demo": MODO_DEMO,
        **analisis
    }
