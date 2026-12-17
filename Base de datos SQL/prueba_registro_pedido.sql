
USE sistema_pedidos_entregas;

-- Registrar un nuevo pedido
CALL sp_registrar_pedido(1, 3, 2);

-- Verificar el nuevo pedido
SELECT * FROM vista_resumen_pedidos
ORDER BY id_pedido DESC;
