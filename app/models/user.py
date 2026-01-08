import enum
from sqlalchemy import Column, Integer, String, Boolean, Enum
from app.database import Base


class UserRole(enum.Enum):
    customer = "customer"
    agent = "agent"


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)

    email = Column(String(255), nullable=False, unique=True, index=True)

    password_hash = Column(String(255), nullable=False)

    role = Column(
        Enum(UserRole, name="user_role_enum"),
        nullable=False
    )

    active = Column(Boolean, nullable=False, default=True)
