
from pydantic import BaseModel, Field, ConfigDict
from datetime import datetime
from decimal import Decimal
from typing import Optional, Literal


# Esquemas de clientes

class ClienteBase(BaseModel):
    nombre: str = Field(min_length=1, max_length=100)
    telefono: Optional[str] = Field(default=None, max_length=20)
    correo: Optional[str] = Field(default=None, max_length=100)
    direccion: str = Field(min_length=1, max_length=255)


class ClienteCreate(ClienteBase):
    pass


class ClienteResponse(ClienteBase):
    id_cliente: int
    model_config = ConfigDict(from_attributes=True)


# Esquemas de categorias

class CategoriaBase(BaseModel):
    nombre: str = Field(min_length=1, max_length=100)
    descripcion: Optional[str] = Field(default=None, max_length=255)


class CategoriaCreate(CategoriaBase):
    pass


class CategoriaResponse(CategoriaBase):
    id_categoria: int
    model_config = ConfigDict(from_attributes=True)


# Esquemas de productos

class ProductoBase(BaseModel):
    id_categoria: int = Field(gt=0)
    nombre: str = Field(min_length=1, max_length=100)
    descripcion: Optional[str] = Field(default=None, max_length=255)
    precio: Decimal = Field(ge=0, max_digits=10, decimal_places=2)


class ProductoCreate(ProductoBase):
    pass


class ProductoResponse(ProductoBase):
    id_producto: int
    model_config = ConfigDict(from_attributes=True)


# Esquemas de repartidores

class RepartidorBase(BaseModel):
    nombre: str = Field(min_length=1, max_length=100)
    telefono: Optional[str] = Field(default=None, max_length=20)
    estado: Literal["Activo", "Inactivo"] = "Activo"


class RepartidorCreate(RepartidorBase):
    pass


class RepartidorResponse(RepartidorBase):
    id_repartidor: int
    model_config = ConfigDict(from_attributes=True)


# Esquemas de detalles de pedidos

class DetallePedidoCreate(BaseModel):
    id_producto: int = Field(gt=0)
    cantidad: int = Field(gt=0)


class DetallePedidoResponse(DetallePedidoCreate):
    id_detalle: int
    id_pedido: int
    precio_unitario: Decimal
    model_config = ConfigDict(from_attributes=True)


# Esquemas de pedidos

class PedidoCreate(BaseModel):
    id_cliente: int = Field(gt=0)
    productos: list[DetallePedidoCreate] = Field(min_length=1)


class PedidoResponse(BaseModel):
    id_pedido: int
    id_cliente: int
    fecha_pedido: Optional[datetime]
    estado_pedido: Optional[str]
    model_config = ConfigDict(from_attributes=True)


class PedidoEstado(BaseModel):
    estado_pedido: Literal[
        "Pendiente", "Preparando", "En reparto",
        "Entregado", "Cancelado"
    ]


# Esquemas de entregas

class EntregaCreate(BaseModel):
    id_pedido: int = Field(gt=0)
    id_repartidor: int = Field(gt=0)
    direccion_entrega: str = Field(min_length=1, max_length=255)
    fecha_limite: datetime


class EntregaResponse(EntregaCreate):
    id_entrega: int
    fecha_entrega: Optional[datetime]
    estado_entrega: Optional[str]
    model_config = ConfigDict(from_attributes=True)


# Esquemas de alertas

class AlertaResponse(BaseModel):
    id_alerta: int
    id_entrega: int
    tipo_alerta: str
    mensaje: str
    fecha_alerta: Optional[datetime]
    estado_alerta: Optional[str]
    model_config = ConfigDict(from_attributes=True)


# Esquemas de confirmaciones QR

class ConfirmacionQRCreate(BaseModel):
    id_entrega: int = Field(gt=0)


class ConfirmacionQRResponse(BaseModel):
    id_qr: int
    id_entrega: int
    fecha_expiracion: datetime
    fecha_confirmacion: Optional[datetime]
    model_config = ConfigDict(from_attributes=True)


# Esquemas de incidencias

class IncidenciaCreate(BaseModel):
    id_pedido: int = Field(gt=0)
    tipo_incidencia: Literal[
        "Cancelacion", "Devolucion", "Retraso", "Otro"
    ]
    descripcion: Optional[str] = Field(default=None, max_length=255)
    monto_perdida: Decimal = Field(
        default=0, ge=0, max_digits=10, decimal_places=2
    )


class IncidenciaResponse(IncidenciaCreate):
    id_incidencia: int
    fecha_incidencia: Optional[datetime]
    model_config = ConfigDict(from_attributes=True)
