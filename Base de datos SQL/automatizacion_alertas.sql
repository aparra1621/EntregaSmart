
USE sistema_pedidos_entregas;

-- Activar el programador de eventos
SET GLOBAL event_scheduler = ON;

-- Crear evento automatico de alertas
CREATE EVENT IF NOT EXISTS evento_alertas_entregas
ON SCHEDULE EVERY 1 MINUTE
STARTS CURRENT_TIMESTAMP
ENABLE
DO
    CALL sp_generar_alertas();

-- Verificar que el programador este activo
SHOW VARIABLES LIKE 'event_scheduler';

-- Verificar el evento creado
SHOW EVENTS FROM sistema_pedidos_entregas;
