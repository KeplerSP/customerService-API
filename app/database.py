"""
Configurar la conexión a la BD y preparar SQLAlchemy para usarlo dentro del proyecto
"""
from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

from app.config import settings

engine = create_engine(settings.DATABASE_URL)  # interfaz entre python y mi BD

# sessionmaker crea una conexion temporal a la BD
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()   # Permite definir modelos
