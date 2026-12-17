
from sqlalchemy import (
    Column, Integer, String, DateTime,
    Numeric, ForeignKey, Enum, CHAR,
    CheckConstraint, text
)
from database import Base


# 1. Modelo Clientes
class Cliente(Base):
    __tablename__ = "clientes"

    id_cliente = Column(Integer, primary_key=True, autoincrement=True)
    nombre = Column(String(100), nullable=False)
    telefono = Column(String(20))
    correo = Column(String(100))
    direccion = Column(String(255), nullable=False)


# 2. Modelo Categoria
class Categoria(Base):
    __tablename__ = "categoria"

    id_categoria = Column(Integer, primary_key=True, autoincrement=True)
    nombre = Column(String(100), nullable=False, unique=True)
    descripcion = Column(String(255))


# 3. Modelo Productos
class Producto(Base):
    __tablename__ = "productos"
    __table_args__ = (
        CheckConstraint("precio >= 0"),
    )

    id_producto = Column(Integer, primary_key=True, autoincrement=True)
    id_categoria = Column(
        Integer, ForeignKey("categoria.id_categoria"), nullable=False
    )
    nombre = Column(String(100), nullable=False)
    descripcion = Column(String(255))
    precio = Column(Numeric(10, 2), nullable=False)


# 4. Modelo Pedidos
class Pedido(Base):
    __tablename__ = "pedidos"

    id_pedido = Column(Integer, primary_key=True, autoincrement=True)
    id_cliente = Column(
        Integer, ForeignKey("clientes.id_cliente"), nullable=False
    )
    fecha_pedido = Column(
        DateTime, server_default=text("CURRENT_TIMESTAMP")
    )
    estado_pedido = Column(
        Enum(
            "Pendiente", "Preparando", "En reparto",
            "Entregado", "Cancelado"
        ),
        server_default="Pendiente"
    )


# 5. Modelo Detalle del pedido
class DetallePedido(Base):
    __tablename__ = "detalle_pedido"
    __table_args__ = (
        CheckConstraint("cantidad > 0"),
        CheckConstraint("precio_unitario >= 0"),
    )

    id_detalle = Column(Integer, primary_key=True, autoincrement=True)
    id_pedido = Column(
        Integer, ForeignKey("pedidos.id_pedido"), nullable=False
    )
    id_producto = Column(
        Integer, ForeignKey("productos.id_producto"), nullable=False
    )
    cantidad = Column(Integer, nullable=False)
    precio_unitario = Column(Numeric(10, 2), nullable=False)


# 6. Modelo Repartidores
class Repartidor(Base):
    __tablename__ = "repartidores"

    id_repartidor = Column(
        Integer, primary_key=True, autoincrement=True
    )
    nombre = Column(String(100), nullable=False)
    telefono = Column(String(20))
    estado = Column(
        Enum("Activo", "Inactivo"),
        server_default="Activo"
    )


# 7. Modelo Entregas
class Entrega(Base):
    __tablename__ = "entregas"

    id_entrega = Column(Integer, primary_key=True, autoincrement=True)
    id_pedido = Column(
        Integer, ForeignKey("pedidos.id_pedido"), nullable=False
    )
    id_repartidor = Column(
        Integer,
        ForeignKey("repartidores.id_repartidor"),
        nullable=False
    )
    direccion_entrega = Column(String(255), nullable=False)
    fecha_limite = Column(DateTime, nullable=False)
    fecha_entrega = Column(DateTime)
    estado_entrega = Column(
        Enum(
            "Pendiente", "En reparto", "Entregado",
            "Fallido", "Cancelado"
        ),
        server_default="Pendiente"
    )


# 8. Modelo Alertas
class Alerta(Base):
    __tablename__ = "alertas"

    id_alerta = Column(Integer, primary_key=True, autoincrement=True)
    id_entrega = Column(
        Integer, ForeignKey("entregas.id_entrega"), nullable=False
    )
    tipo_alerta = Column(
        Enum("En riesgo", "Retraso"), nullable=False
    )
    mensaje = Column(String(255), nullable=False)
    fecha_alerta = Column(
        DateTime, server_default=text("CURRENT_TIMESTAMP")
    )
    estado_alerta = Column(
        Enum("Pendiente", "Atendida"),
        server_default="Pendiente"
    )


# 9. Modelo Confirmaciones QR
class ConfirmacionQR(Base):
    __tablename__ = "confirmaciones_qr"

    id_qr = Column(Integer, primary_key=True, autoincrement=True)
    id_entrega = Column(
        Integer, ForeignKey("entregas.id_entrega"), nullable=False
    )
    token_hash = Column(CHAR(64), nullable=False, unique=True)
    fecha_expiracion = Column(DateTime, nullable=False)
    fecha_confirmacion = Column(DateTime)


# 10. Modelo Incidencias
class Incidencia(Base):
    __tablename__ = "incidencias"
    __table_args__ = (
        CheckConstraint("monto_perdida >= 0"),
    )

    id_incidencia = Column(
        Integer, primary_key=True, autoincrement=True
    )
    id_pedido = Column(
        Integer, ForeignKey("pedidos.id_pedido"), nullable=False
    )
    tipo_incidencia = Column(
        Enum("Cancelacion", "Devolucion", "Retraso", "Otro"),
        nullable=False
    )
    descripcion = Column(String(255))
    fecha_incidencia = Column(
        DateTime, server_default=text("CURRENT_TIMESTAMP")
    )
    monto_perdida = Column(
        Numeric(10, 2), server_default="0.00"
    )
