
from sqlalchemy import text
from .database import engine


def registrar_devolucion(
    cliente: str,
    telegram_chat_id: int,
    numero_pedido: str,
    foto_producto: bytes,
    analisis: dict
):

    with engine.begin() as connection:

        result = connection.execute(
            text("""
                INSERT INTO devoluciones (
                    cliente,
                    telegram_chat_id,
                    numero_pedido,
                    foto_producto,
                    resultado_analisis,
                    confianza,
                    estado_devolucion
                )
                VALUES (
                    :cliente,
                    :telegram_chat_id,
                    :numero_pedido,
                    :foto_producto,
                    :resultado_analisis,
                    :confianza,
                    :estado_devolucion
                )
            """),
            {
                "cliente": cliente,
                "telegram_chat_id": telegram_chat_id,
                "numero_pedido": numero_pedido,
                "foto_producto": foto_producto,
                "resultado_analisis":
                    analisis["resultado_analisis"],
                "confianza":
                    analisis["confianza"],
                "estado_devolucion":
                    analisis["estado_devolucion"]
            }
        )

        id_devolucion = result.lastrowid

        codigo_caso = f"DEV-{id_devolucion:05d}"

        connection.execute(
            text("""
                UPDATE devoluciones
                SET codigo_caso = :codigo
                WHERE id_devolucion = :id
            """),
            {
                "codigo": codigo_caso,
                "id": id_devolucion
            }
        )

    return codigo_caso
