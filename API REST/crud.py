
from sqlalchemy.orm import Session
from sqlalchemy import text
from sqlalchemy.exc import IntegrityError
from fastapi import HTTPException
import models
import schemas


# =====================================
# OPERACIONES CRUD GENERALES
# =====================================

def listar(db: Session, modelo, skip=0, limit=100):
    return db.query(modelo).offset(skip).limit(limit).all()


def obtener(db: Session, modelo, identificador):
    registro = db.get(modelo, identificador)

    if registro is None:
        raise HTTPException(
            status_code=404,
            detail="Registro no encontrado"
        )

    return registro


def guardar(db: Session):
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Conflicto con las restricciones de la base de datos"
        )


def crear(db: Session, modelo, datos):
    registro = modelo(**datos.model_dump())
    db.add(registro)
    guardar(db)
    db.refresh(registro)
    return registro


def actualizar(db: Session, modelo, identificador, datos):
    registro = obtener(db, modelo, identificador)

    for campo, valor in datos.model_dump().items():
        setattr(registro, campo, valor)

    guardar(db)
    db.refresh(registro)
    return registro


def eliminar(db: Session, modelo, identificador):
    registro = obtener(db, modelo, identificador)
    db.delete(registro)
    guardar(db)

    return {"mensaje": "Registro eliminado correctamente"}


# =====================================
# REGISTRO DE PEDIDOS
# =====================================

def crear_pedido(db: Session, datos: schemas.PedidoCreate):

    obtener(db, models.Cliente, datos.id_cliente)

    productos = []

    for detalle in datos.productos:
        producto = obtener(
            db, models.Producto, detalle.id_producto
        )

        productos.append((
            producto.id_producto,
            detalle.cantidad,
            producto.precio
        ))

    try:
        pedido = models.Pedido(
            id_cliente=datos.id_cliente,
            estado_pedido="Pendiente"
        )

        db.add(pedido)
        db.flush()

        for id_producto, cantidad, precio in productos:

            nuevo_detalle = models.DetallePedido(
                id_pedido=pedido.id_pedido,
                id_producto=id_producto,
                cantidad=cantidad,
                precio_unitario=precio
            )

            db.add(nuevo_detalle)

        guardar(db)
        db.refresh(pedido)

        return pedido

    except Exception:
        db.rollback()
        raise


# =====================================
# CONSULTAR DETALLES DE UN PEDIDO
# =====================================

def detalle_pedido(db: Session, id_pedido: int):

    obtener(db, models.Pedido, id_pedido)

    return db.query(models.DetallePedido).filter(
        models.DetallePedido.id_pedido == id_pedido
    ).all()


# =====================================
# REGISTRO DE INCIDENCIAS
# =====================================

def crear_incidencia(
    db: Session,
    datos: schemas.IncidenciaCreate
):

    obtener(db, models.Pedido, datos.id_pedido)

    return crear(db, models.Incidencia, datos)


# =====================================
# CONSULTAS SQL CRUDAS
# =====================================

def consultar_semaforo(db: Session):

    resultado = db.execute(
        text("SELECT * FROM vista_semaforo_entregas")
    )

    return [dict(fila) for fila in resultado.mappings()]


def consultar_perdidas(db: Session):

    resultado = db.execute(
        text("SELECT * FROM vista_perdidas_economicas")
    )

    return [dict(fila) for fila in resultado.mappings()]


def consultar_resumen(db: Session):

    resultado = db.execute(
        text("SELECT * FROM vista_resumen_pedidos")
    )

    return [dict(fila) for fila in resultado.mappings()]
