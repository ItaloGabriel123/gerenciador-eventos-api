from typing import Optional
from pydantic import BaseModel, ConfigDict, Field


class UsuarioBase(BaseModel):
    nome: str = Field(..., description="Nome completo do usuário.", examples=["Anderson Correia"])
    email: str = Field(..., description="E-mail único para login.", examples=["anderson@teste.com"])
    perfil: Optional[str] = Field(
        default="PARTICIPANTE",
        description="Perfil de acesso: PARTICIPANTE, ORGANIZADOR ou ADMINISTRADOR.",
    )


class UsuarioCreate(UsuarioBase):
    senha: str = Field(..., description="Senha de acesso (armazenada com hash bcrypt).")


class UsuarioUpdate(BaseModel):
    nome: Optional[str] = None
    email: Optional[str] = None
    senha: Optional[str] = None
    perfil: Optional[str] = None


class UsuarioResponse(UsuarioBase):
    id: int = Field(..., description="Identificador único do usuário.")
    model_config = ConfigDict(from_attributes=True)