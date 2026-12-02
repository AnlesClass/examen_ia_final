import os
import cv2
import numpy as np

from pathlib import Path
from threading import Lock
from ultralytics import YOLO
from dotenv import load_dotenv

load_dotenv()

ROOT_DIR = Path(__file__).resolve().parent.parent

MODEL_PATH = ROOT_DIR / os.getenv(
    "MODEL_PATH",
    "models/best.pt"
)

CONFIDENCE = float(
    os.getenv("MODEL_CONFIDENCE", "0.50")
)

MODO_DEMO = os.getenv(
    "MODO_DEMO", "false"
).lower() == "true"

model = YOLO(str(MODEL_PATH))
model_lock = Lock()


def analizar_imagen(imagen_bytes: bytes):

    # Convertir imagen binaria a matriz OpenCV
    array = np.frombuffer(
        imagen_bytes,
        dtype=np.uint8
    )

    imagen = cv2.imdecode(
        array,
        cv2.IMREAD_COLOR
    )

    if imagen is None:
        raise ValueError("La imagen no es válida.")

    # Ejecutar inferencia mediante CPU
    with model_lock:
        results = model.predict(
            source=imagen,
            conf=CONFIDENCE,
            imgsz=512,
            device="cpu",
            verbose=False
        )

    result = results[0]

    # No se detectaron botellas
    if len(result.boxes) == 0:
        return {
            "resultado_analisis": "sin_deteccion",
            "confianza": None,
            "apto_devolucion": None,
            "estado_devolucion": "PENDIENTE"
        }

    # Evitar decisiones ambiguas con varias detecciones
    if len(result.boxes) > 1:
        return {
            "resultado_analisis": "multiples_detecciones",
            "confianza": None,
            "apto_devolucion": None,
            "estado_devolucion": "PENDIENTE"
        }

    box = result.boxes[0]

    class_id = int(box.cls.item())
    confidence = float(box.conf.item())

    class_name = model.names[class_id]

    # Reglas de negocio
    if not MODO_DEMO:
        apto = None
        estado = "PENDIENTE"

    elif class_name == "botella_mala":
        apto = True
        estado = "APROBADA"

    elif class_name == "botella_buena":
        apto = False
        estado = "RECHAZADA"

    else:
        apto = None
        estado = "PENDIENTE"

    return {
        "resultado_analisis": class_name,
        "confianza": round(confidence, 4),
        "apto_devolucion": apto,
        "estado_devolucion": estado
    }
