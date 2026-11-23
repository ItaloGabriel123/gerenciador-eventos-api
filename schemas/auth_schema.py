from pydantic import BaseModel, EmailStr, Field


class TokenSchema(BaseModel):
    access_token: str = Field(..., description="Token JWT assinado para autenticação Bearer.")
    token_type: str = Field(default="bearer", description="Tipo do esquema de autenticação.")


class LoginSchema(BaseModel):
    email: EmailStr = Field(..., description="E-mail cadastrado do usuário.")
    senha: str = Field(..., description="Senha em texto plano para validação.")