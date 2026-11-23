from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from core.deps import get_db, get_usuario_logado, verificar_perfis
from core.security import gerar_hash_senha
from models.usuario_model import Usuario
from schemas.usuario_schema import UsuarioCreate, UsuarioResponse, UsuarioUpdate

router = APIRouter()


def _verificar_acesso_proprio_ou_admin(usuario_atual: Usuario, usuario_id: int) -> None:
    if usuario_atual.perfil != "ADMINISTRADOR" and usuario_atual.id != usuario_id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Acesso negado.")


@router.post(
    "/",
    response_model=UsuarioResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Cadastrar novo usuário",
    description="Cria uma conta de usuário com hash seguro. Bloqueia autorregistro como ADMINISTRADOR.",
)
def criar_usuario(usuario: UsuarioCreate, db: Session = Depends(get_db)):
    usuario_existente = db.query(Usuario).filter(Usuario.email == usuario.email).first()
    if usuario_existente:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="E-mail já cadastrado.")

    perfil_definido = usuario.perfil.upper() if usuario.perfil else "PARTICIPANTE"
    if perfil_definido == "ADMINISTRADOR":
        perfil_definido = "PARTICIPANTE"

    db_usuario = Usuario(
        nome=usuario.nome,
        email=usuario.email,
        senha_hash=gerar_hash_senha(usuario.senha),
        perfil=perfil_definido,
    )
    db.add(db_usuario)
    db.commit()
    db.refresh(db_usuario)
    return db_usuario


@router.get(
    "/me",
    response_model=UsuarioResponse,
    summary="Consultar dados do usuário autenticado",
    description="Retorna os dados cadastrais e o perfil do usuário vinculado ao token JWT.",
)
def obter_usuario_logado(usuario_atual: Usuario = Depends(get_usuario_logado)):
    return usuario_atual


@router.get(
    "/",
    response_model=List[UsuarioResponse],
    summary="Listar usuários cadastrados",
    description="Lista todos os usuários. Restrito aos perfis ADMINISTRADOR e ORGANIZADOR.",
)
def listar_usuarios(
    db: Session = Depends(get_db),
    _: Usuario = Depends(verificar_perfis(["ADMINISTRADOR", "ORGANIZADOR"])),
):
    return db.query(Usuario).all()


@router.get(
    "/{usuario_id}",
    response_model=UsuarioResponse,
    summary="Obter usuário por ID",
    description="Permite consultar os dados do próprio usuário ou de qualquer usuário se for ADMINISTRADOR.",
)
def obter_usuario(
    usuario_id: int,
    db: Session = Depends(get_db),
    usuario_atual: Usuario = Depends(get_usuario_logado),
):
    _verificar_acesso_proprio_ou_admin(usuario_atual, usuario_id)

    usuario = db.query(Usuario).filter(Usuario.id == usuario_id).first()
    if not usuario:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Usuário não encontrado.")
    return usuario


@router.put(
    "/{usuario_id}",
    response_model=UsuarioResponse,
    summary="Atualizar dados do usuário",
    description="Atualiza nome, e-mail ou senha. Apenas ADMINISTRADOR pode alterar o perfil de acesso.",
)
def atualizar_usuario(
    usuario_id: int,
    usuario_data: UsuarioUpdate,
    db: Session = Depends(get_db),
    usuario_atual: Usuario = Depends(get_usuario_logado),
):
    _verificar_acesso_proprio_ou_admin(usuario_atual, usuario_id)

    db_usuario = db.query(Usuario).filter(Usuario.id == usuario_id).first()
    if not db_usuario:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Usuário não encontrado.")

    if usuario_data.email is not None and usuario_data.email != db_usuario.email:
        email_em_uso = db.query(Usuario).filter(Usuario.email == usuario_data.email).first()
        if email_em_uso:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="E-mail já cadastrado por outro usuário.")
        db_usuario.email = usuario_data.email

    if usuario_data.nome is not None:
        db_usuario.nome = usuario_data.nome
    if usuario_data.senha is not None:
        db_usuario.senha_hash = gerar_hash_senha(usuario_data.senha)
    if usuario_data.perfil is not None and usuario_atual.perfil == "ADMINISTRADOR":
        db_usuario.perfil = usuario_data.perfil

    db.commit()
    db.refresh(db_usuario)
    return db_usuario


@router.delete(
    "/{usuario_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Excluir usuário",
    description="Remove uma conta de usuário. Operação exclusiva para o perfil ADMINISTRADOR.",
)
def deletar_usuario(
    usuario_id: int,
    db: Session = Depends(get_db),
    _: Usuario = Depends(verificar_perfis(["ADMINISTRADOR"])),
):
    db_usuario = db.query(Usuario).filter(Usuario.id == usuario_id).first()
    if not db_usuario:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Usuário não encontrado.")

    db.delete(db_usuario)
    db.commit()
    return None