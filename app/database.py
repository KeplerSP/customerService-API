"""
Configurar la conexión a la BD y preparar SQLAlchemy para usarlo dentro del proyecto
"""
import os
from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker
from dotenv import load_dotenv

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")

engine = create_engine(DATABASE_URL)    # interfaz entre python y mi BD

# sessionmaker crea una conexion temporal a la BD
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()   # Permite definir modelos
