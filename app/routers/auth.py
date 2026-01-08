from app.models.user import UserRole
from app.security.password import hash_password
from app.schemas.user import UserCreate, UserRead, UserRegister
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import select

from app.deps import get_db
from app.models.user import User
from app.schemas.auth import LoginRequest, Token
from app.security.password import verify_password
from app.security.jwt import create_access_token

router = APIRouter(
    prefix="/auth",
    tags=["Auth"]
)


@router.post(
    "/register",
    response_model=UserRead,
    status_code=status.HTTP_201_CREATED
)
def register(
    user_data: UserRegister,
    db: Session = Depends(get_db)
):
    """
    Registro público de customers.
    """

    exists = db.scalar(
        select(User.id).where(User.email == user_data.email)
    )

    if exists:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )

    user = User(
        email=user_data.email,
        password_hash=hash_password(user_data.password),
        role=UserRole.customer,
        active=True
    )

    db.add(user)
    db.commit()
    db.refresh(user)

    return user


@router.post(
    "/login",
    response_model=Token,
    status_code=status.HTTP_200_OK
)
def login(
    credentials: LoginRequest,
    db: Session = Depends(get_db)
):
    """
    Autenticar usuario y emitir JWT.
    """

    # 1. Buscar usuario por email
    user = db.scalar(
        select(User).where(User.email == credentials.email)
    )

    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid credentials"
        )

    # 2. Verificar activo
    if not user.active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="User is inactive"
        )

    # 3. Verificar password
    if not verify_password(credentials.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid credentials"
        )

    # 4. Crear token
    access_token = create_access_token(
        subject=user.id,
        role=user.role.value
    )

    # 5. Respuesta
    return {
        "access_token": access_token,
        "token_type": "bearer"
    }
