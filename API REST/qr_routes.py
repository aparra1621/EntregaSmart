
from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import HTMLResponse, StreamingResponse
from sqlalchemy.orm import Session
from sqlalchemy import text
from html import escape

from database import get_db
import models
import qr_utils

router = APIRouter(tags=["Codigos QR"])


# Generar QR para una entrega
@router.post("/qr/generar/{id_entrega}")
def generar_qr(
    id_entrega: int,
    request: Request,
    db: Session = Depends(get_db)
):
    entrega = db.query(models.Entrega).filter(
        models.Entrega.id_entrega == id_entrega
    ).with_for_update().first()

    if entrega is None:
        raise HTTPException(404, "Entrega no encontrada")

    if entrega.estado_entrega != "En reparto":
        raise HTTPException(
            409, "La entrega debe estar en reparto"
        )

    ahora = db.execute(text("SELECT NOW()")).scalar()

    # Invalidar codigos anteriores sin utilizar
    db.query(models.ConfirmacionQR).filter(
        models.ConfirmacionQR.id_entrega == id_entrega,
        models.ConfirmacionQR.fecha_confirmacion.is_(None)
    ).update({"fecha_expiracion": ahora})

    token = qr_utils.generar_token()

    confirmacion = models.ConfirmacionQR(
        id_entrega=id_entrega,
        token_hash=qr_utils.generar_hash(token),
        fecha_expiracion=qr_utils.generar_expiracion(ahora)
    )

    enlace = str(request.url_for(
        "pagina_confirmacion", token=token
    ))

    imagen = qr_utils.generar_imagen_qr(enlace)

    db.add(confirmacion)
    db.commit()

    return StreamingResponse(
        imagen,
        media_type="image/png",
        headers={"Cache-Control": "no-store"}
    )


# Pagina de confirmacion para el cliente
@router.get("/qr/confirmar/{token}",
            response_class=HTMLResponse)
def pagina_confirmacion(
    token: str,
    db: Session = Depends(get_db)
):
    registro = db.query(models.ConfirmacionQR).filter(
        models.ConfirmacionQR.token_hash ==
        qr_utils.generar_hash(token)
    ).first()

    if registro is None:
        raise HTTPException(404, "Codigo QR invalido")

    if registro.fecha_confirmacion is not None:
        raise HTTPException(409, "Codigo QR ya utilizado")

    ahora = db.execute(text("SELECT NOW()")).scalar()

    if registro.fecha_expiracion <= ahora:
        raise HTTPException(410, "Codigo QR expirado")

    token_seguro = escape(token, quote=True)

    return HTMLResponse(f"""
    <!DOCTYPE html>
    <html lang="es">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport"
              content="width=device-width, initial-scale=1">
        <meta name="referrer" content="no-referrer">
        <title>EntregaSmart</title>
        <style>
            body {{
                font-family: Arial, sans-serif;
                background: #f1f5f9;
                padding: 30px;
                text-align: center;
                color: #14243d;
            }}
            .tarjeta {{
                background: white;
                max-width: 420px;
                margin: 50px auto;
                padding: 30px;
                border-radius: 15px;
                box-shadow: 0 5px 20px #00000015;
            }}
            button {{
                background: #2563eb;
                color: white;
                border: none;
                padding: 16px;
                border-radius: 8px;
                font-size: 16px;
                cursor: pointer;
                width: 100%;
            }}
        </style>
    </head>
    <body>
        <div class="tarjeta">
            <h1>EntregaSmart</h1>
            <h2>Confirmacion de entrega</h2>
            <p>Entrega N. {registro.id_entrega}</p>
            <p>Confirma que has recibido tu pedido.</p>
            <form method="post"
                  action="/qr/confirmar/{token_seguro}">
                <button type="submit">
                    Confirmar recepcion
                </button>
            </form>
        </div>
    </body>
    </html>
    """, headers={"Cache-Control": "no-store"})


# Confirmar la recepcion del pedido
@router.post("/qr/confirmar/{token}",
             response_class=HTMLResponse)
def confirmar_recepcion(
    token: str,
    db: Session = Depends(get_db)
):
    token_hash = qr_utils.generar_hash(token)

    inicial = db.query(models.ConfirmacionQR).filter(
        models.ConfirmacionQR.token_hash == token_hash
    ).first()

    if inicial is None:
        raise HTTPException(404, "Codigo QR invalido")

    entrega = db.query(models.Entrega).filter(
        models.Entrega.id_entrega == inicial.id_entrega
    ).with_for_update().first()

    registro = db.query(models.ConfirmacionQR).filter(
        models.ConfirmacionQR.token_hash == token_hash
    ).populate_existing().with_for_update().first()

    ahora = db.execute(text("SELECT NOW()")).scalar()

    if registro.fecha_confirmacion is not None:
        raise HTTPException(409, "Codigo QR ya utilizado")

    if registro.fecha_expiracion <= ahora:
        raise HTTPException(410, "Codigo QR expirado")

    if entrega is None or entrega.estado_entrega != "En reparto":
        raise HTTPException(409, "Entrega no disponible")

    pedido = db.get(models.Pedido, entrega.id_pedido)

    if pedido is None or pedido.estado_pedido != "En reparto":
        raise HTTPException(409, "Pedido no disponible")

    try:
        entrega.estado_entrega = "Entregado"
        entrega.fecha_entrega = ahora

        pedido.estado_pedido = "Entregado"

        registro.fecha_confirmacion = ahora

        db.commit()

    except Exception:
        db.rollback()
        raise

    return HTMLResponse("""
    <html>
    <head>
        <meta name="viewport"
              content="width=device-width, initial-scale=1">
        <title>EntregaSmart</title>
    </head>
    <body style="font-family:Arial;text-align:center;
                 background:#f1f5f9;padding:40px;">
        <h1 style="color:#14243d;">EntregaSmart</h1>
        <h2 style="color:green;">Entrega confirmada</h2>
        <p>Tu pedido fue recibido correctamente.</p>
        <p>Gracias por utilizar EntregaSmart.</p>
    </body>
    </html>
    """, headers={"Cache-Control": "no-store"})
