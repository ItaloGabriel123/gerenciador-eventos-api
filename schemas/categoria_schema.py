from typing import Optional
from pydantic import BaseModel, ConfigDict, Field


class CategoriaBase(BaseModel):
    nome: str = Field(..., description="Nome único da categoria do evento.", examples=["Tecnologia"])


class CategoriaCreate(CategoriaBase):
    pass


class CategoriaUpdate(BaseModel):
    nome: Optional[str] = Field(default=None, description="Novo nome da categoria.")


class CategoriaResponse(CategoriaBase):
    id: int = Field(..., description="Identificador único da categoria.")
    model_config = ConfigDict(from_attributes=True)