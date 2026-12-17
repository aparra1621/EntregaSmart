
import secrets
import hashlib
import qrcode
from io import BytesIO
from datetime import datetime, timedelta


# Generar un token unico y seguro
def generar_token():
    return secrets.token_urlsafe(32)


# Proteger el token mediante SHA-256
def generar_hash(token):
    return hashlib.sha256(
        token.encode("utf-8")
    ).hexdigest()


# Establecer el tiempo de expiracion
def generar_expiracion(ahora=None):
    if ahora is None:
        ahora = datetime.now()

    return ahora + timedelta(hours=24)


# Generar imagen del codigo QR
def generar_imagen_qr(contenido):
    qr = qrcode.QRCode(
        version=None,
        error_correction=qrcode.constants.ERROR_CORRECT_M,
        box_size=10,
        border=4
    )

    qr.add_data(contenido)
    qr.make(fit=True)

    imagen = qr.make_image(
        fill_color="black",
        back_color="white"
    )

    buffer = BytesIO()
    imagen.save(buffer, format="PNG")
    buffer.seek(0)

    return buffer


# Prueba de generacion del codigo QR
if __name__ == "__main__":

    token = generar_token()
    token_hash = generar_hash(token)

    imagen = generar_imagen_qr(
        "EntregaSmart - Codigo QR de prueba"
    )

    with open("qr_prueba.png", "wb") as archivo:
        archivo.write(imagen.getvalue())

    print("Codigo QR generado correctamente")
    print("Archivo creado: qr_prueba.png")
    print("Longitud del hash:", len(token_hash))
    print("Tiempo de validez: 24 horas")
