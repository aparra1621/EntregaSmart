
USE sistema_pedidos_entregas;

-- Preparar el pedido de prueba
UPDATE pedidos
SET estado_pedido = 'En reparto'
WHERE id_pedido = 9;

-- Asignar un repartidor al pedido
INSERT INTO entregas (
    id_pedido,
    id_repartidor,
    direccion_entrega,
    fecha_limite,
    estado_entrega
)
VALUES (
    9,
    1,
    'La Chorrera',
    NOW() + INTERVAL 24 HOUR,
    'En reparto'
);

-- Obtener el identificador de la entrega
SET @id_entrega_prueba = LAST_INSERT_ID();

-- Confirmar la entrega
CALL sp_confirmar_entrega(@id_entrega_prueba);

-- Verificar el resultado
SELECT *
FROM vista_semaforo_entregas
WHERE id_pedido = 9;

SELECT *
FROM vista_resumen_pedidos
WHERE id_pedido = 9;
