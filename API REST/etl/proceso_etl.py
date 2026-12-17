
# ==========================================
# ENTREGA SMART - PROCESO ETL
# Extraccion, Transformacion y Carga
# ==========================================

import sys
from pathlib import Path
from datetime import datetime

import pandas as pd
from sqlalchemy import text

# Localizar la carpeta principal del proyecto
BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))

from database import engine

# Carpeta de destino
OUTPUT_DIR = Path(__file__).resolve().parent / "datos_procesados"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


# ==========================================
# 1. EXTRACCION DE DATOS
# ==========================================

def extraer_datos():

    print("\n[1/3] EXTRACCION DE DATOS")
    print("-" * 45)

    consultas = {
        "clientes": "SELECT id_cliente, nombre FROM clientes",
        "categorias": "SELECT * FROM categoria",
        "productos": "SELECT * FROM productos",
        "pedidos": "SELECT * FROM pedidos",
        "detalle_pedido": "SELECT * FROM detalle_pedido",
        "repartidores": "SELECT id_repartidor, nombre, estado FROM repartidores",
        "entregas": "SELECT * FROM entregas",
        "alertas": "SELECT * FROM alertas",
        "incidencias": "SELECT * FROM incidencias",
        "semaforo_entregas": "SELECT * FROM vista_semaforo_entregas",
        "perdidas_economicas": "SELECT * FROM vista_perdidas_economicas",
        "resumen_pedidos": "SELECT * FROM vista_resumen_pedidos"
    }

    datos = {}

    with engine.connect() as conexion:

        for nombre, consulta in consultas.items():

            df = pd.read_sql(text(consulta), conexion)

            datos[nombre] = df

            print(f"{nombre}: {len(df)} registros extraidos")

    return datos


# ==========================================
# 2. TRANSFORMACION DE DATOS
# ==========================================

def transformar_datos(datos):

    print("\n[2/3] TRANSFORMACION DE DATOS")
    print("-" * 45)

    for nombre, df in datos.items():

        # Eliminar registros duplicados
        df = df.drop_duplicates().copy()

        # Limpiar espacios en campos de texto
        for columna in df.select_dtypes(
            include=["object", "string"]
        ).columns:

            df[columna] = df[columna].map(
                lambda valor: valor.strip()
                if isinstance(valor, str)
                else valor
            )

        # Convertir columnas de fechas
        for columna in df.columns:

            if columna.startswith("fecha"):

                df[columna] = pd.to_datetime(
                    df[columna],
                    errors="coerce"
                )

        datos[nombre] = df

        print(f"{nombre}: datos procesados correctamente")

    # Transformacion de pedidos
    pedidos = datos["pedidos"]

    pedidos["anio"] = pedidos["fecha_pedido"].dt.year
    pedidos["mes"] = pedidos["fecha_pedido"].dt.month
    pedidos["dia"] = pedidos["fecha_pedido"].dt.day

    # Transformacion de entregas
    entregas = datos["entregas"]

    entregas["retraso_horas"] = (
        entregas["fecha_entrega"] -
        entregas["fecha_limite"]
    ).dt.total_seconds() / 3600

    entregas["retraso_horas"] = (
        entregas["retraso_horas"].clip(lower=0).round(2)
    )

    entregas["cumplimiento"] = "Sin completar"

    completadas = (
        (entregas["estado_entrega"] == "Entregado") &
        entregas["fecha_entrega"].notna() &
        entregas["fecha_limite"].notna()
    )

    entregas.loc[
        completadas &
        (entregas["fecha_entrega"] <= entregas["fecha_limite"]),
        "cumplimiento"
    ] = "A tiempo"

    entregas.loc[
        completadas &
        (entregas["fecha_entrega"] > entregas["fecha_limite"]),
        "cumplimiento"
    ] = "Con retraso"

    entregas.loc[
        entregas["estado_entrega"] == "Cancelado",
        "cumplimiento"
    ] = "Cancelado"

    # Transformacion de incidencias
    incidencias = datos["incidencias"]

    incidencias["monto_perdida"] = pd.to_numeric(
        incidencias["monto_perdida"],
        errors="coerce"
    )

    # Generar resumen de indicadores
    indicadores = pd.DataFrame([{

        "total_pedidos": len(pedidos),

        "entregas_completadas": int(
            (entregas["estado_entrega"] == "Entregado").sum()
        ),

        "entregas_a_tiempo": int(
            (entregas["cumplimiento"] == "A tiempo").sum()
        ),

        "entregas_con_retraso": int(
            (entregas["cumplimiento"] == "Con retraso").sum()
        ),

        "alertas_pendientes": int(
            (datos["alertas"]["estado_alerta"] == "Pendiente").sum()
        ),

        "total_incidencias": len(incidencias),

        "perdidas_economicas": round(
            incidencias["monto_perdida"].sum(), 2
        ),

        "fecha_actualizacion": datetime.now().strftime(
            "%Y-%m-%d %H:%M:%S"
        )
    }])

    datos["indicadores_generales"] = indicadores

    return datos


# ==========================================
# 3. CARGA DE DATOS EN ARCHIVOS CSV
# ==========================================

def cargar_datos(datos):

    print("\n[3/3] CARGA DE DATOS")
    print("-" * 45)

    for nombre, df in datos.items():

        archivo = OUTPUT_DIR / f"{nombre}.csv"

        df.to_csv(
            archivo,
            index=False,
            encoding="utf-8-sig",
            date_format="%Y-%m-%d %H:%M:%S"
        )

        print(f"Archivo generado: {archivo.name}")

    print("\nTotal de archivos generados:", len(datos))

# ==========================================
# CARGA DE DATOS PROCESADOS EN MARIADB
# ==========================================

def cargar_en_mariadb(datos):

    print("\nCARGA DE DATOS EN MARIADB")
    print("-" * 45)

    tablas = {
        "pedidos": "etl_pedidos",
        "entregas": "etl_entregas",
        "incidencias": "etl_incidencias",
        "indicadores_generales": "etl_indicadores_generales"
    }

    for nombre, tabla in tablas.items():

        datos[nombre].head(0).to_sql(
            name=tabla,
            con=engine,
            if_exists="append",
            index=False
        )

    with engine.begin() as conexion:

        for nombre, tabla in tablas.items():

            conexion.execute(text(f"DELETE FROM `{tabla}`"))

            datos[nombre].to_sql(
                name=tabla,
                con=conexion,
                if_exists="append",
                index=False
            )

            print(f"{tabla}: {len(datos[nombre])} registros cargados")

    print("\nCarga en MariaDB finalizada correctamente")

# ==========================================
# EJECUCION DEL PROCESO ETL
# ==========================================

def ejecutar_etl():

    inicio = datetime.now()

    print("=" * 50)
    print("ENTREGASMART - PROCESO ETL")
    print("Inicio:", inicio)
    print("=" * 50)

    try:

        datos = extraer_datos()

        datos = transformar_datos(datos)

        cargar_datos(datos)
        
        cargar_en_mariadb(datos)

        print("\nINDICADORES GENERALES")
        print("-" * 45)

        print(
            datos["indicadores_generales"].to_string(index=False)
        )

        print("\n" + "=" * 50)
        print("PROCESO ETL FINALIZADO CORRECTAMENTE")
        print("Duracion:", datetime.now() - inicio)
        print("Destino:", OUTPUT_DIR)
        print("=" * 50)

    except Exception as error:

        print("\nERROR DURANTE EL PROCESO ETL")
        print(str(error))
        raise


if __name__ == "__main__":
    ejecutar_etl()
