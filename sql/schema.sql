
CREATE DATABASE IF NOT EXISTS sistema_devoluciones
CHARACTER SET utf8mb4
COLLATE utf8mb4_unicode_ci;

USE sistema_devoluciones;

CREATE TABLE devoluciones (
    id_devolucion INT AUTO_INCREMENT PRIMARY KEY,
    codigo_caso VARCHAR(20) UNIQUE,
    cliente VARCHAR(150) NOT NULL,
    telegram_chat_id BIGINT NOT NULL,
    numero_pedido VARCHAR(50) NOT NULL,
    foto_producto LONGBLOB NOT NULL,
    resultado_analisis VARCHAR(100) NOT NULL,
    confianza DECIMAL(5,4),
    estado_devolucion ENUM(
        'APROBADA',
        'RECHAZADA',
        'PENDIENTE'
    ) NOT NULL,
    fecha_registro DATETIME DEFAULT CURRENT_TIMESTAMP
);
