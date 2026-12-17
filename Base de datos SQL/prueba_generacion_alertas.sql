
USE sistema_pedidos_entregas;

-- Simular una entrega proxima a vencer
UPDATE entregas
SET fecha_limite = NOW() + INTERVAL 6 HOUR
WHERE id_entrega = 3;

-- Verificar el semaforo de la entrega
SELECT *
FROM vista_semaforo_entregas
WHERE id_entrega = 3;

-- Generar alertas preventivas
CALL sp_generar_alertas();

-- Consultar las alertas registradas
SELECT * FROM alertas;

-- Verificar que no se generen duplicados
CALL sp_generar_alertas();
