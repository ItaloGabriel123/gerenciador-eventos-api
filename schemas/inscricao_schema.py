from datetime import datetime
from pydantic import BaseModel, ConfigDict, Field


class InscricaoBase(BaseModel):
    evento_id: int = Field(..., description="ID do evento desejado.")
    usuario_id: int = Field(..., description="ID do usuário participante.")


class InscricaoCreate(InscricaoBase):
    pass


class InscricaoUpdateStatus(BaseModel):
    status: str = Field(..., description="Status da inscrição (ex: CONFIRMADA, CANCELADA).")


class InscricaoResponse(InscricaoBase):
    id: int = Field(..., description="Identificador único da inscrição.")
    status: str = Field(..., description="Situação atual da inscrição.")
    data_inscricao: datetime = Field(..., description="Data e hora em que a inscrição foi realizada.")

    model_config = ConfigDict(from_attributes=True)