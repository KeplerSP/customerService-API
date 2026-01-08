"""
Código para gestionar sesiones a mi BD
"""
from app.database import SessionLocal

def get_db():
    db = SessionLocal()
    try:
        yield db
        # Si llegamos aquí sin excepciones, todo salió bien
        # NO hacemos commit aquí, lo hace cada endpoint explícitamente
    except Exception:
        # Si hubo cualquier error, hacemos rollback
        db.rollback()
        raise
    finally:
        db.close()
