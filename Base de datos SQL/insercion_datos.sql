
USE sistema_pedidos_entregas;

-- 1. Registro de clientes
INSERT INTO clientes (nombre, telefono, correo, direccion)
VALUES
('Carlos Mendoza', '6000-0001', 'carlos@example.com', 'La Chorrera'),
('Maria Gonzalez', '6000-0002', 'maria@example.com', 'Arraijan'),
('Luis Rodriguez', '6000-0003', 'luis@example.com', 'Panama Centro'),
('Ana Martinez', '6000-0004', 'ana@example.com', 'San Miguelito'),
('Jose Herrera', '6000-0005', 'jose@example.com', 'Vista Alegre');

-- 2. Registro de categorias
INSERT INTO categoria (nombre, descripcion)
VALUES
('Computadoras', 'Equipos de computacion'),
('Accesorios', 'Accesorios tecnologicos'),
('Impresoras', 'Equipos de impresion'),
('Redes', 'Equipos de conectividad');

-- 3. Registro de productos
INSERT INTO productos
(id_categoria, nombre, descripcion, precio)
VALUES
(1, 'Laptop Lenovo', 'Computadora portatil', 550.00),
(1, 'Laptop HP', 'Computadora portatil', 650.00),
(2, 'Mouse inalambrico', 'Accesorio USB', 15.00),
(2, 'Teclado mecanico', 'Teclado para computadora', 45.00),
(2, 'Audifonos', 'Audifonos Bluetooth', 30.00),
(3, 'Impresora Epson', 'Impresora multifuncional', 180.00),
(4, 'Router WiFi', 'Equipo de conectividad', 60.00),
(4, 'Cable de red', 'Cable Ethernet', 10.00);

-- 4. Registro de repartidores
INSERT INTO repartidores (nombre, telefono, estado)
VALUES
('Pedro Castillo', '6000-0011', 'Activo'),
('Miguel Perez', '6000-0012', 'Activo'),
('Daniel Lopez', '6000-0013', 'Activo');

-- 5. Registro de pedidos
INSERT INTO pedidos
(id_cliente, fecha_pedido, estado_pedido)
VALUES
(1, NOW() - INTERVAL 3 DAY, 'Entregado'),
(2, NOW() - INTERVAL 2 DAY, 'En reparto'),
(3, NOW() - INTERVAL 1 DAY, 'Pendiente'),
(4, NOW() - INTERVAL 4 DAY, 'En reparto'),
(5, NOW() - INTERVAL 5 DAY, 'Cancelado'),
(1, NOW() - INTERVAL 1 DAY, 'Preparando'),
(3, NOW() - INTERVAL 6 DAY, 'Entregado'),
(2, NOW() - INTERVAL 2 DAY, 'Entregado');

-- 6. Detalles de los pedidos
INSERT INTO detalle_pedido
(id_pedido, id_producto, cantidad, precio_unitario)
VALUES
(1, 1, 1, 550.00),
(1, 3, 2, 15.00),
(2, 2, 1, 650.00),
(3, 4, 2, 45.00),
(4, 6, 1, 180.00),
(5, 5, 3, 30.00),
(6, 7, 2, 60.00),
(7, 8, 5, 10.00),
(8, 3, 4, 15.00),
(8, 5, 1, 30.00);

-- 7. Registro de entregas
INSERT INTO entregas
(id_pedido, id_repartidor, direccion_entrega,
fecha_limite, fecha_entrega, estado_entrega)
VALUES
(1, 1, 'La Chorrera',
NOW() - INTERVAL 1 DAY,
NOW() - INTERVAL 2 DAY, 'Entregado'),

(2, 2, 'Arraijan',
NOW() + INTERVAL 4 HOUR,
NULL, 'En reparto'),

(3, 3, 'Panama Centro',
NOW() + INTERVAL 2 DAY,
NULL, 'Pendiente'),

(4, 1, 'San Miguelito',
NOW() - INTERVAL 6 HOUR,
NULL, 'En reparto'),

(5, 2, 'Vista Alegre',
NOW() - INTERVAL 2 DAY,
NULL, 'Cancelado'),

(6, 3, 'La Chorrera',
NOW() + INTERVAL 3 DAY,
NULL, 'Pendiente'),

(7, 2, 'Panama Centro',
NOW() - INTERVAL 3 DAY,
NOW() - INTERVAL 4 DAY, 'Entregado'),

(8, 1, 'Arraijan',
NOW() - INTERVAL 1 DAY,
NOW() - INTERVAL 12 HOUR, 'Entregado');

-- 8. Registro de alertas de prueba
INSERT INTO alertas
(id_entrega, tipo_alerta, mensaje, estado_alerta)
VALUES
(2, 'En riesgo',
'Pedido proximo a vencer su plazo de entrega',
'Pendiente'),

(4, 'Retraso',
'Pedido ha superado el plazo establecido',
'Pendiente');

-- 9. Registro de incidencias
INSERT INTO incidencias
(id_pedido, tipo_incidencia, descripcion, monto_perdida)
VALUES
(5, 'Cancelacion', 'Pedido cancelado por el cliente', 20.00),
(8, 'Retraso', 'Compensacion por entrega tardia', 15.00),
(7, 'Devolucion', 'Devolucion parcial de productos', 10.00);

-- 10. Verificacion de los registros
SELECT * FROM clientes;
SELECT * FROM productos;
SELECT * FROM pedidos;
SELECT * FROM entregas;
SELECT * FROM alertas;
SELECT * FROM incidencias;
