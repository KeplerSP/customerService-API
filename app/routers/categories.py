from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import select

# Database Conexion
from app.deps import get_db, require_agent

# Models
from app.models.category import TicketCategory
from app.models.user import User

# Schemas
from app.schemas.category import CategoryCreate, CategoryRead

router = APIRouter()


@router.post("/", response_model=CategoryRead, status_code=status.HTTP_201_CREATED)
def create_category(
    category_in: CategoryCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_agent)
):
    """
    Crea una nueva categoría.
    """
    exists = db.scalar(
        select(TicketCategory).where(TicketCategory.name == category_in.name)
    )

    if exists:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Category already exists"
        )

    category = TicketCategory(name=category_in.name)
    db.add(category)
    db.commit()
    db.refresh(category)

    return category


@router.get("/", response_model=list[CategoryRead])
def list_categories(db: Session = Depends(get_db)):
    """
    Devuelve todas las categorías disponibles.
    """
    query = select(TicketCategory).order_by(TicketCategory.name)
    categories = db.scalars(query).all()
    return categories


@router.get("/{category_id}", response_model=CategoryRead)
def get_category(category_id: int, db: Session = Depends(get_db)):
    """
    Devuelve una categoría específica por ID.
    """
    category = db.get(TicketCategory, category_id)

    if not category:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Category not found"
        )

    return category
