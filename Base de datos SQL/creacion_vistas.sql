
USE sistema_pedidos_entregas;

-- VISTA 1: Semaforo inteligente de entregas

CREATE OR REPLACE VIEW vista_semaforo_entregas AS
SELECT
    e.id_entrega,
    p.id_pedido,
    c.nombre AS cliente,
    r.nombre AS repartidor,
    e.direccion_entrega,
    e.fecha_limite,
    e.fecha_entrega,
    e.estado_entrega,

    TIMESTAMPDIFF(
        MINUTE, NOW(), e.fecha_limite
    ) / 60.0 AS horas_restantes,

    CASE
        WHEN e.estado_entrega = 'Entregado'
            THEN 'ENTREGADO'
        WHEN e.estado_entrega = 'Cancelado'
            THEN 'CANCELADO'
        WHEN e.estado_entrega = 'Fallido'
            THEN 'FALLIDO'
        WHEN NOW() >= e.fecha_limite
            THEN 'ROJO - Retrasado'
        WHEN e.fecha_limite <= NOW() + INTERVAL 12 HOUR
            THEN 'AMARILLO - En riesgo'
        ELSE 'VERDE - A tiempo'
    END AS semaforo

FROM entregas e
JOIN pedidos p
    ON e.id_pedido = p.id_pedido
JOIN clientes c
    ON p.id_cliente = c.id_cliente
JOIN repartidores r
    ON e.id_repartidor = r.id_repartidor;


-- VISTA 2: Analisis de perdidas economicas

CREATE OR REPLACE VIEW vista_perdidas_economicas AS
SELECT
    tipo_incidencia,
    COUNT(*) AS cantidad_incidencias,
    SUM(monto_perdida) AS perdida_total
FROM incidencias
GROUP BY tipo_incidencia;


-- VISTA 3: Resumen general de pedidos

CREATE OR REPLACE VIEW vista_resumen_pedidos AS
SELECT
    p.id_pedido,
    c.nombre AS cliente,
    p.fecha_pedido,
    p.estado_pedido,
    COALESCE(SUM(d.cantidad), 0) AS cantidad_productos,
    COALESCE(SUM(d.cantidad * d.precio_unitario), 0)
        AS total_pedido
FROM pedidos p
JOIN clientes c
    ON p.id_cliente = c.id_cliente
LEFT JOIN detalle_pedido d
    ON p.id_pedido = d.id_pedido
GROUP BY
    p.id_pedido,
    c.nombre,
    p.fecha_pedido,
    p.estado_pedido;


-- Verificacion de las tres vistas

SELECT * FROM vista_semaforo_entregas;

SELECT * FROM vista_perdidas_economicas;

SELECT * FROM vista_resumen_pedidos;
