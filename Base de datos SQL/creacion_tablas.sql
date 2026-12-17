
USE sistema_pedidos_entregas;

-- 1. Tabla Clientes
CREATE TABLE clientes (
    id_cliente INT AUTO_INCREMENT PRIMARY KEY,
    nombre VARCHAR(100) NOT NULL,
    telefono VARCHAR(20),
    correo VARCHAR(100),
    direccion VARCHAR(255) NOT NULL
);

-- 2. Tabla Categoria
CREATE TABLE categoria (
    id_categoria INT AUTO_INCREMENT PRIMARY KEY,
    nombre VARCHAR(100) NOT NULL UNIQUE,
    descripcion VARCHAR(255)
);

-- 3. Tabla Productos
CREATE TABLE productos (
    id_producto INT AUTO_INCREMENT PRIMARY KEY,
    id_categoria INT NOT NULL,
    nombre VARCHAR(100) NOT NULL,
    descripcion VARCHAR(255),
    precio DECIMAL(10,2) NOT NULL CHECK (precio >= 0),
    FOREIGN KEY (id_categoria)
        REFERENCES categoria(id_categoria)
);

-- 4. Tabla Pedidos
CREATE TABLE pedidos (
    id_pedido INT AUTO_INCREMENT PRIMARY KEY,
    id_cliente INT NOT NULL,
    fecha_pedido DATETIME DEFAULT CURRENT_TIMESTAMP,
    estado_pedido ENUM(
        'Pendiente', 'Preparando', 'En reparto',
        'Entregado', 'Cancelado'
    ) DEFAULT 'Pendiente',
    FOREIGN KEY (id_cliente)
        REFERENCES clientes(id_cliente)
);

-- 5. Tabla Detalle_pedido
CREATE TABLE detalle_pedido (
    id_detalle INT AUTO_INCREMENT PRIMARY KEY,
    id_pedido INT NOT NULL,
    id_producto INT NOT NULL,
    cantidad INT NOT NULL CHECK (cantidad > 0),
    precio_unitario DECIMAL(10,2) NOT NULL
        CHECK (precio_unitario >= 0),
    FOREIGN KEY (id_pedido)
        REFERENCES pedidos(id_pedido),
    FOREIGN KEY (id_producto)
        REFERENCES productos(id_producto)
);

-- 6. Tabla Repartidores
CREATE TABLE repartidores (
    id_repartidor INT AUTO_INCREMENT PRIMARY KEY,
    nombre VARCHAR(100) NOT NULL,
    telefono VARCHAR(20),
    estado ENUM('Activo', 'Inactivo')
        DEFAULT 'Activo'
);

-- 7. Tabla Entregas
CREATE TABLE entregas (
    id_entrega INT AUTO_INCREMENT PRIMARY KEY,
    id_pedido INT NOT NULL,
    id_repartidor INT NOT NULL,
    direccion_entrega VARCHAR(255) NOT NULL,
    fecha_limite DATETIME NOT NULL,
    fecha_entrega DATETIME NULL,
    estado_entrega ENUM(
        'Pendiente', 'En reparto', 'Entregado',
        'Fallido', 'Cancelado'
    ) DEFAULT 'Pendiente',
    FOREIGN KEY (id_pedido)
        REFERENCES pedidos(id_pedido),
    FOREIGN KEY (id_repartidor)
        REFERENCES repartidores(id_repartidor)
);

-- 8. Tabla Alertas
CREATE TABLE alertas (
    id_alerta INT AUTO_INCREMENT PRIMARY KEY,
    id_entrega INT NOT NULL,
    tipo_alerta ENUM('En riesgo', 'Retraso') NOT NULL,
    mensaje VARCHAR(255) NOT NULL,
    fecha_alerta DATETIME DEFAULT CURRENT_TIMESTAMP,
    estado_alerta ENUM('Pendiente', 'Atendida')
        DEFAULT 'Pendiente',
    FOREIGN KEY (id_entrega)
        REFERENCES entregas(id_entrega)
);

-- 9. Tabla Confirmaciones_QR
CREATE TABLE confirmaciones_qr (
    id_qr INT AUTO_INCREMENT PRIMARY KEY,
    id_entrega INT NOT NULL,
    token_hash CHAR(64) NOT NULL UNIQUE,
    fecha_expiracion DATETIME NOT NULL,
    fecha_confirmacion DATETIME NULL,
    FOREIGN KEY (id_entrega)
        REFERENCES entregas(id_entrega)
);

-- 10. Tabla Incidencias
CREATE TABLE incidencias (
    id_incidencia INT AUTO_INCREMENT PRIMARY KEY,
    id_pedido INT NOT NULL,
    tipo_incidencia ENUM(
        'Cancelacion', 'Devolucion', 'Retraso', 'Otro'
    ) NOT NULL,
    descripcion VARCHAR(255),
    fecha_incidencia DATETIME DEFAULT CURRENT_TIMESTAMP,
    monto_perdida DECIMAL(10,2) DEFAULT 0.00
        CHECK (monto_perdida >= 0),
    FOREIGN KEY (id_pedido)
        REFERENCES pedidos(id_pedido)
);

-- Verificar las tablas creadas
SHOW TABLES;
