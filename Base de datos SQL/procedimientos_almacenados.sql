
USE sistema_pedidos_entregas;

DELIMITER //

-- PROCEDIMIENTO 1: Registrar un pedido

CREATE OR REPLACE PROCEDURE sp_registrar_pedido(
    IN p_cliente INT,
    IN p_producto INT,
    IN p_cantidad INT
)
BEGIN
    DECLARE v_pedido INT;
    DECLARE v_precio DECIMAL(10,2);

    DECLARE EXIT HANDLER FOR SQLEXCEPTION
    BEGIN
        ROLLBACK;
        RESIGNAL;
    END;

    START TRANSACTION;

    IF p_cantidad IS NULL OR p_cantidad <= 0 THEN
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = 'Cantidad no valida';
    END IF;

    SELECT precio INTO v_precio
    FROM productos
    WHERE id_producto = p_producto;

    IF v_precio IS NULL THEN
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = 'Producto no encontrado';
    END IF;

    INSERT INTO pedidos (id_cliente, estado_pedido)
    VALUES (p_cliente, 'Pendiente');

    SET v_pedido = LAST_INSERT_ID();

    INSERT INTO detalle_pedido
    (id_pedido, id_producto, cantidad, precio_unitario)
    VALUES
    (v_pedido, p_producto, p_cantidad, v_precio);

    COMMIT;

    SELECT v_pedido AS pedido_registrado;
END //


-- PROCEDIMIENTO 2: Confirmar una entrega

CREATE OR REPLACE PROCEDURE sp_confirmar_entrega(
    IN p_entrega INT
)
BEGIN
    DECLARE v_pedido INT DEFAULT NULL;
    DECLARE v_estado VARCHAR(30);

    DECLARE EXIT HANDLER FOR SQLEXCEPTION
    BEGIN
        ROLLBACK;
        RESIGNAL;
    END;

    START TRANSACTION;

    SELECT id_pedido, estado_entrega
    INTO v_pedido, v_estado
    FROM entregas
    WHERE id_entrega = p_entrega
    FOR UPDATE;

    IF v_pedido IS NULL THEN
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = 'Entrega no encontrada';
    END IF;

    IF v_estado <> 'En reparto' OR v_estado IS NULL THEN
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = 'Entrega no disponible para confirmar';
    END IF;

    UPDATE pedidos
    SET estado_pedido = 'Entregado'
    WHERE id_pedido = v_pedido
      AND estado_pedido = 'En reparto';

    IF ROW_COUNT() = 0 THEN
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = 'Pedido no disponible para confirmar';
    END IF;

    UPDATE entregas
    SET estado_entrega = 'Entregado',
        fecha_entrega = NOW()
    WHERE id_entrega = p_entrega;

    UPDATE alertas
    SET estado_alerta = 'Atendida'
    WHERE id_entrega = p_entrega;

    COMMIT;

    SELECT 'Entrega confirmada correctamente' AS resultado;
END //


-- PROCEDIMIENTO 3: Generar alertas preventivas

CREATE OR REPLACE PROCEDURE sp_generar_alertas()
BEGIN

    INSERT INTO alertas
    (id_entrega, tipo_alerta, mensaje, estado_alerta)

    SELECT
        e.id_entrega,
        CASE
            WHEN NOW() >= e.fecha_limite
                THEN 'Retraso'
            ELSE 'En riesgo'
        END,

        CASE
            WHEN NOW() >= e.fecha_limite
                THEN 'Entrega fuera del plazo establecido'
            ELSE 'Entrega proxima a vencer'
        END,

        'Pendiente'

    FROM entregas e

    WHERE e.estado_entrega IN ('Pendiente', 'En reparto')

    AND e.fecha_limite <= NOW() + INTERVAL 12 HOUR

    AND NOT EXISTS (
        SELECT 1
        FROM alertas a
        WHERE a.id_entrega = e.id_entrega
        AND a.tipo_alerta = CASE
            WHEN NOW() >= e.fecha_limite
                THEN 'Retraso'
            ELSE 'En riesgo'
        END
    );

    SELECT ROW_COUNT() AS alertas_generadas;

END //

DELIMITER ;

-- Verificar los procedimientos creados

SHOW PROCEDURE STATUS
WHERE Db = 'sistema_pedidos_entregas';

-- Ejecutar el procedimiento de alertas

CALL sp_generar_alertas();

-- Consultar las alertas

SELECT * FROM alertas;
