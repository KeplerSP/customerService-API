from pydantic import BaseModel


class CategoryBase(BaseModel):
    name: str


class CategoryCreate(CategoryBase):
    # Podemos extender sus atributos en un futuro
    pass


class CategoryRead(CategoryBase):
    # Podemos extender sus atributos en un futuro
    id: int

    class Config:
        from_attributes = True
