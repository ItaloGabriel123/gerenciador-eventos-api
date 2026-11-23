from datetime import datetime
from pydantic import BaseModel, ConfigDict, Field


class CertificadoBase(BaseModel):
    inscricao_id: int = Field(..., description="ID da inscrição vinculada ao certificado.")


class CertificadoCreate(CertificadoBase):
    pass


class CertificadoResponse(CertificadoBase):
    id: int = Field(..., description="Identificador único do certificado.")
    codigo_validacao: str = Field(..., description="Código alfanumérico único de autenticidade (ex: CERT-A1B2C3D4E5).")
    data_emissao: datetime = Field(..., description="Data e hora da emissão do certificado.")
    model_config = ConfigDict(from_attributes=True)