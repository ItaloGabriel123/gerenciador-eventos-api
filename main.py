from fastapi import FastAPI, HTTPException, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from sqlalchemy.exc import IntegrityError

from api.v1.api import api_router
from core.configs import settings
from core.database import Base, engine

# Garante que todos os modelos sejam registados no metadata do SQLAlchemy
import models._all_models

# Cria todas as tabelas no banco de dados (se ainda não existirem)
Base.metadata.create_all(bind=engine)

tags_metadata = [
    {"name": "Status", "description": "Verificação de disponibilidade e saúde da API."},
    {"name": "Autenticação", "description": "Autenticação via e-mail/senha e emissão de token JWT Bearer."},
    {"name": "Usuários", "description": "Cadastro público, consulta de perfil logado e gestão administrativa de contas."},
    {"name": "Categorias", "description": "Classificação temática dos eventos acadêmicos."},
    {"name": "Eventos", "description": "Criação, consulta e gerenciamento de eventos com controle de capacidade e titularidade."},
    {"name": "Inscrições", "description": "Inscrição de participantes em eventos com validação de vagas e duplicidade."},
    {"name": "Certificados", "description": "Emissão e consulta de certificados com código único de validação."},
]

app = FastAPI(
    title=settings.PROJECT_NAME,
    description=(
        "API RESTful para gestão centralizada de eventos acadêmicos, inscrições e emissão de certificados.\n\n"
        "### Segurança e Controle de Acesso (RBAC)\n"
        "- **Autenticação:** JWT (`Bearer Token`) obtido em `POST /api/v1/auth/login`.\n"
        "- **Perfis:** `ADMINISTRADOR`, `ORGANIZADOR` e `PARTICIPANTE`."
    ),
    version="1.0.0",
    openapi_tags=tags_metadata,
)


@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    return JSONResponse(
        status_code=exc.status_code,
        content={"detail": exc.detail, "status_code": exc.status_code},
        headers=exc.headers,
    )


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={"detail": exc.errors(), "status_code": status.HTTP_422_UNPROCESSABLE_ENTITY},
    )


@app.exception_handler(IntegrityError)
async def integrity_exception_handler(request: Request, exc: IntegrityError):
    return JSONResponse(
        status_code=status.HTTP_409_CONFLICT,
        content={
            "detail": "Conflito de integridade nos dados enviados.",
            "status_code": status.HTTP_409_CONFLICT,
        },
    )


@app.exception_handler(Exception)
async def generic_exception_handler(request: Request, exc: Exception):
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "detail": "Erro interno inesperado no servidor.",
            "status_code": status.HTTP_500_INTERNAL_SERVER_ERROR,
        },
    )


@app.get("/", tags=["Status"], summary="Health Check da API")
def health_check():
    return {"status": "online", "projeto": settings.PROJECT_NAME, "versao": "1.0.0"}


app.include_router(api_router, prefix=settings.API_V1_STR)

if __name__ == "__main__":
    import uvicorn

    uvicorn.run("main:app", host="0.0.0.0", port=8000, log_level="info", reload=True)