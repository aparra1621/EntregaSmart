
USE sistema_pedidos_entregas;

SELECT
    EVENT_NAME AS nombre_evento,
    STATUS AS estado,
    INTERVAL_VALUE AS intervalo,
    INTERVAL_FIELD AS unidad,
    LAST_EXECUTED AS ultima_ejecucion
FROM information_schema.EVENTS
WHERE EVENT_SCHEMA = 'sistema_pedidos_entregas'
AND EVENT_NAME = 'evento_alertas_entregas';
