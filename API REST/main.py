
from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import text

from database import get_db
import models
import schemas
import crud


app = FastAPI(
    title="Sistema Inteligente de Pedidos y Entregas",
    description="API REST para el control y optimizacion de pedidos y entregas",
    version="1.0.0"
)


# =====================================
# INICIO Y ESTADO DEL SISTEMA
# =====================================

@app.get("/", tags=["Inicio"])
def inicio():
    return {
        "sistema": "Control de Pedidos y Entregas",
        "estado": "API funcionando correctamente",
        "version": "1.0.0"
    }


@app.get("/conexion", tags=["Inicio"])
def verificar_conexion(db: Session = Depends(get_db)):
    resultado = db.execute(
        text("SELECT DATABASE()")
    ).scalar()

    return {
        "conexion": "Exitosa",
        "base_datos": resultado
    }


# =====================================
# CRUD DE CLIENTES
# =====================================

@app.get("/clientes", tags=["Clientes"],
         response_model=list[schemas.ClienteResponse])
def listar_clientes(db: Session = Depends(get_db)):
    return crud.listar(db, models.Cliente)


@app.get("/clientes/{id_cliente}", tags=["Clientes"],
         response_model=schemas.ClienteResponse)
def obtener_cliente(id_cliente: int,
                    db: Session = Depends(get_db)):
    return crud.obtener(db, models.Cliente, id_cliente)


@app.post("/clientes", tags=["Clientes"],
          response_model=schemas.ClienteResponse,
          status_code=201)
def crear_cliente(datos: schemas.ClienteCreate,
                  db: Session = Depends(get_db)):
    return crud.crear(db, models.Cliente, datos)


@app.put("/clientes/{id_cliente}", tags=["Clientes"],
         response_model=schemas.ClienteResponse)
def actualizar_cliente(id_cliente: int,
                       datos: schemas.ClienteCreate,
                       db: Session = Depends(get_db)):
    return crud.actualizar(
        db, models.Cliente, id_cliente, datos
    )


@app.delete("/clientes/{id_cliente}", tags=["Clientes"])
def eliminar_cliente(id_cliente: int,
                     db: Session = Depends(get_db)):
    return crud.eliminar(db, models.Cliente, id_cliente)


# =====================================
# CATEGORIAS
# =====================================

@app.get("/categorias", tags=["Categorias"],
         response_model=list[schemas.CategoriaResponse])
def listar_categorias(db: Session = Depends(get_db)):
    return crud.listar(db, models.Categoria)


@app.post("/categorias", tags=["Categorias"],
          response_model=schemas.CategoriaResponse,
          status_code=201)
def crear_categoria(datos: schemas.CategoriaCreate,
                    db: Session = Depends(get_db)):
    return crud.crear(db, models.Categoria, datos)


# =====================================
# CRUD DE PRODUCTOS
# =====================================

@app.get("/productos", tags=["Productos"],
         response_model=list[schemas.ProductoResponse])
def listar_productos(db: Session = Depends(get_db)):
    return crud.listar(db, models.Producto)


@app.get("/productos/{id_producto}", tags=["Productos"],
         response_model=schemas.ProductoResponse)
def obtener_producto(id_producto: int,
                     db: Session = Depends(get_db)):
    return crud.obtener(db, models.Producto, id_producto)


@app.post("/productos", tags=["Productos"],
          response_model=schemas.ProductoResponse,
          status_code=201)
def crear_producto(datos: schemas.ProductoCreate,
                   db: Session = Depends(get_db)):
    crud.obtener(db, models.Categoria, datos.id_categoria)
    return crud.crear(db, models.Producto, datos)


@app.put("/productos/{id_producto}", tags=["Productos"],
         response_model=schemas.ProductoResponse)
def actualizar_producto(id_producto: int,
                        datos: schemas.ProductoCreate,
                        db: Session = Depends(get_db)):
    crud.obtener(db, models.Categoria, datos.id_categoria)

    return crud.actualizar(
        db, models.Producto, id_producto, datos
    )


@app.delete("/productos/{id_producto}", tags=["Productos"])
def eliminar_producto(id_producto: int,
                      db: Session = Depends(get_db)):
    return crud.eliminar(db, models.Producto, id_producto)


# =====================================
# REPARTIDORES
# =====================================

@app.get("/repartidores", tags=["Repartidores"],
         response_model=list[schemas.RepartidorResponse])
def listar_repartidores(db: Session = Depends(get_db)):
    return crud.listar(db, models.Repartidor)


@app.post("/repartidores", tags=["Repartidores"],
          response_model=schemas.RepartidorResponse,
          status_code=201)
def crear_repartidor(datos: schemas.RepartidorCreate,
                     db: Session = Depends(get_db)):
    return crud.crear(db, models.Repartidor, datos)


# =====================================
# PEDIDOS
# =====================================

@app.get("/pedidos", tags=["Pedidos"],
         response_model=list[schemas.PedidoResponse])
def listar_pedidos(db: Session = Depends(get_db)):
    return crud.listar(db, models.Pedido)


@app.get("/pedidos/{id_pedido}", tags=["Pedidos"],
         response_model=schemas.PedidoResponse)
def obtener_pedido(id_pedido: int,
                   db: Session = Depends(get_db)):
    return crud.obtener(db, models.Pedido, id_pedido)


@app.post("/pedidos", tags=["Pedidos"],
          response_model=schemas.PedidoResponse,
          status_code=201)
def crear_pedido(datos: schemas.PedidoCreate,
                 db: Session = Depends(get_db)):
    return crud.crear_pedido(db, datos)


@app.get("/pedidos/{id_pedido}/detalles", tags=["Pedidos"],
         response_model=list[schemas.DetallePedidoResponse])
def consultar_detalles(id_pedido: int,
                       db: Session = Depends(get_db)):
    return crud.detalle_pedido(db, id_pedido)


# =====================================
# ENTREGAS
# =====================================

@app.get("/entregas", tags=["Entregas"],
         response_model=list[schemas.EntregaResponse])
def listar_entregas(db: Session = Depends(get_db)):
    return crud.listar(db, models.Entrega)


@app.post("/entregas", tags=["Entregas"],
          response_model=schemas.EntregaResponse,
          status_code=201)
def registrar_entrega(datos: schemas.EntregaCreate,
                      db: Session = Depends(get_db)):

    pedido = db.query(models.Pedido).filter(
        models.Pedido.id_pedido == datos.id_pedido
    ).with_for_update().first()

    if pedido is None:
        raise HTTPException(404, "Pedido no encontrado")

    repartidor = crud.obtener(
        db, models.Repartidor, datos.id_repartidor
    )

    if repartidor.estado != "Activo":
        raise HTTPException(409, "Repartidor inactivo")

    if pedido.estado_pedido not in (
        "Pendiente", "Preparando", "En reparto"
    ):
        raise HTTPException(
            409, "Pedido no disponible para entrega"
        )

    existente = db.query(models.Entrega).filter(
        models.Entrega.id_pedido == datos.id_pedido,
        models.Entrega.estado_entrega.in_(
            ["Pendiente", "En reparto", "Entregado"]
        )
    ).first()

    if existente:
        raise HTTPException(
            409, "El pedido ya tiene una entrega registrada"
        )

    if datos.fecha_limite.tzinfo is not None:
        raise HTTPException(
            422, "Utilice fecha y hora local sin zona horaria"
        )

    ahora = db.execute(text("SELECT NOW()")).scalar()

    if datos.fecha_limite <= ahora:
        raise HTTPException(
            422, "La fecha limite debe ser futura"
        )

    entrega = models.Entrega(
        **datos.model_dump(),
        estado_entrega="En reparto"
    )

    pedido.estado_pedido = "En reparto"

    db.add(entrega)
    crud.guardar(db)
    db.refresh(entrega)

    return entrega


# =====================================
# ALERTAS PREVENTIVAS
# =====================================

@app.get("/alertas", tags=["Alertas"],
         response_model=list[schemas.AlertaResponse])
def listar_alertas(db: Session = Depends(get_db)):
    return crud.listar(db, models.Alerta)


# =====================================
# INCIDENCIAS
# =====================================

@app.get("/incidencias", tags=["Incidencias"],
         response_model=list[schemas.IncidenciaResponse])
def listar_incidencias(db: Session = Depends(get_db)):
    return crud.listar(db, models.Incidencia)


@app.post("/incidencias", tags=["Incidencias"],
          response_model=schemas.IncidenciaResponse,
          status_code=201)
def registrar_incidencia(datos: schemas.IncidenciaCreate,
                         db: Session = Depends(get_db)):
    return crud.crear_incidencia(db, datos)


# =====================================
# REPORTES E INTELIGENCIA DEL SISTEMA
# =====================================

@app.get("/reportes/semaforo", tags=["Reportes"])
def semaforo_entregas(db: Session = Depends(get_db)):
    return crud.consultar_semaforo(db)


@app.get("/reportes/perdidas", tags=["Reportes"])
def perdidas_economicas(db: Session = Depends(get_db)):
    return crud.consultar_perdidas(db)


@app.get("/reportes/pedidos", tags=["Reportes"])
def resumen_pedidos(db: Session = Depends(get_db)):
    return crud.consultar_resumen(db)

from qr_routes import router as qr_router

app.include_router(qr_router)

# Interfaz web de EntregaSmart

from pathlib import Path
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse

FRONTEND_DIR = Path(__file__).resolve().parent / "frontend"

app.mount(
    "/frontend",
    StaticFiles(directory=str(FRONTEND_DIR)),
    name="frontend"
)


@app.get("/panel", include_in_schema=False)
def panel_entregasmart():
    return FileResponse(
        FRONTEND_DIR / "index.html"
    )