from pydantic import BaseModel, EmailStr
from enum import Enum


class UserRole(str, Enum):
    customer = "customer"
    agent = "agent"


class UserCreate(BaseModel):
    email: EmailStr
    password: str 
    role: UserRole


class UserRead(BaseModel):
    id: int
    email: EmailStr
    role: UserRole
    active: bool

    class Config:
        from_attributes = True


class UserRegister(BaseModel):
    email: EmailStr
    password: str


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"
