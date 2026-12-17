
import os
from pathlib import Path
from dotenv import load_dotenv
from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL
from sqlalchemy.orm import sessionmaker, declarative_base

# Cargar las variables de entorno
load_dotenv(Path(__file__).with_name(".env"))

# Configuracion de la conexion
DATABASE_URL = URL.create(
    drivername="mysql+pymysql",
    username=os.getenv("DB_USER"),
    password=os.getenv("DB_PASSWORD"),
    host=os.getenv("DB_HOST"),
    port=int(os.getenv("DB_PORT", "3306")),
    database=os.getenv("DB_NAME")
)

# Crear el motor de conexion
engine = create_engine(
    DATABASE_URL,
    pool_pre_ping=True
)

SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

Base = declarative_base()

# Administrar las sesiones
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# Prueba de conexion
if __name__ == "__main__":
    with engine.connect() as conexion:
        resultado = conexion.execute(
            text("SELECT DATABASE()")
        ).scalar()

        print("Conexion exitosa con MariaDB")
        print("Base de datos:", resultado)
