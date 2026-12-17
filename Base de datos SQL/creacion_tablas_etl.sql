USE sistema_pedidos_entregas;

-- Crear tablas para el proceso ETL

CREATE TABLE IF NOT EXISTS etl_pedidos LIKE pedidos;

ALTER TABLE etl_pedidos
ADD COLUMN IF NOT EXISTS anio INT,
ADD COLUMN IF NOT EXISTS mes INT,
ADD COLUMN IF NOT EXISTS dia INT;


CREATE TABLE IF NOT EXISTS etl_entregas LIKE entregas;

ALTER TABLE etl_entregas
ADD COLUMN IF NOT EXISTS retraso_horas DECIMAL(12,2),
ADD COLUMN IF NOT EXISTS cumplimiento VARCHAR(30);


CREATE TABLE IF NOT EXISTS etl_incidencias LIKE incidencias;


CREATE TABLE IF NOT EXISTS etl_indicadores_generales (
    total_pedidos INT,
    entregas_completadas INT,
    entregas_a_tiempo INT,
    entregas_con_retraso INT,
    alertas_pendientes INT,
    total_incidencias INT,
    perdidas_economicas DECIMAL(12,2),
    fecha_actualizacion DATETIME
) ENGINE=InnoDB;


-- Asignar permisos limitados al usuario de la API

GRANT SELECT, INSERT, DELETE
ON sistema_pedidos_entregas.etl_pedidos
TO 'api_pedidos'@'localhost';

GRANT SELECT, INSERT, DELETE
ON sistema_pedidos_entregas.etl_entregas
TO 'api_pedidos'@'localhost';

GRANT SELECT, INSERT, DELETE
ON sistema_pedidos_entregas.etl_incidencias
TO 'api_pedidos'@'localhost';

GRANT SELECT, INSERT, DELETE
ON sistema_pedidos_entregas.etl_indicadores_generales
TO 'api_pedidos'@'localhost';


-- Verificar las tablas creadas

SHOW TABLES LIKE 'etl_%';