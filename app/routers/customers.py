from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import select

# Database Conexion
from app.deps import get_db

# Models
from app.models.customer import Customer

# Schemas
from app.schemas.customer import (
    CustomerCreate,
    CustomerRead,
)

router = APIRouter()


@router.post("/", response_model=CustomerRead, status_code=status.HTTP_201_CREATED)
def create_customer(customer_data: CustomerCreate, db: Session = Depends(get_db)):
    """
    Crea un nuevo cliente.
    """

    if not customer_data.name.strip():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Customer name cannot be empty"
        )

    try:
        customer = Customer(
            name=customer_data.name.strip(),
            segment=customer_data.segment,
            channel=customer_data.channel
        )
        
        db.add(customer)
        db.commit()
        db.refresh(customer)
        
        return customer
        
    except Exception as e:
        db.rollback()  # Revierte cambios si algo falla
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error al crear cliente: {str(e)}"
        )


@router.get("/", response_model=list[CustomerRead])
def list_customers(db: Session = Depends(get_db)):
    """
    Lista todos los clientes.
    """
    query = select(Customer).order_by(Customer.name)
    customers = db.scalars(query).all()
    return customers


@router.get("/{customer_id}", response_model=CustomerRead)
def get_customer(customer_id: int, db: Session = Depends(get_db)):
    """
    Obtiene un cliente por ID.
    """
    customer = db.get(Customer, customer_id)

    if not customer:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Customer not found"
        )

    return customer
