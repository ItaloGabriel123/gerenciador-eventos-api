from datetime import datetime
from typing import Optional
from pydantic import BaseModel, ConfigDict, Field


class EventoBase(BaseModel):
    titulo: str = Field(..., description="Título do evento acadêmico.", examples=["Semana de Computação"])
    descricao: Optional[str] = Field(default=None, description="Descrição detalhada da programação.")
    data_inicio: datetime = Field(..., description="Data e hora de início do evento (deve ser futura).")
    data_fim: Optional[datetime] = Field(default=None, description="Data e hora de encerramento do evento.")
    capacidade: int = Field(..., gt=0, description="Capacidade máxima de inscritos (maior que zero).")
    organizador_id: Optional[int] = Field(default=None, description="ID do usuário organizador responsável.")
    categoria_id: Optional[int] = Field(default=None, description="ID da categoria temática do evento.")


class EventoCreate(EventoBase):
    pass


class EventoUpdate(BaseModel):
    titulo: Optional[str] = None
    descricao: Optional[str] = None
    data_inicio: Optional[datetime] = None
    data_fim: Optional[datetime] = None
    capacidade: Optional[int] = Field(default=None, gt=0)
    organizador_id: Optional[int] = None
    categoria_id: Optional[int] = None


class EventoResponse(EventoBase):
    id: int = Field(..., description="Identificador único do evento.")
    model_config = ConfigDict(from_attributes=True)