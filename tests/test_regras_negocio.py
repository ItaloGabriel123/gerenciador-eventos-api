from datetime import datetime, timedelta, timezone
from tests.conftest import get_auth_headers


def _futuro_iso(dias: int) -> str:
    return (datetime.now(timezone.utc) + timedelta(days=dias)).isoformat()


def test_impedir_email_duplicado(client, participante_user):
    payload = {
        "nome": "Outro Usuario",
        "email": "user@teste.com",
        "senha": "123",
    }
    response = client.post("/api/v1/usuarios/", json=payload)
    assert response.status_code == 400
    assert response.json()["detail"] == "E-mail já cadastrado."


def test_impedir_categoria_duplicada(client, admin_user):
    headers = get_auth_headers(admin_user.id)
    client.post("/api/v1/categorias/", json={"nome": "I.A."}, headers=headers)
    response = client.post("/api/v1/categorias/", json={"nome": "I.A."}, headers=headers)
    assert response.status_code == 400


def test_impedir_inscricao_duplicada(client, admin_user, participante_user):
    headers = get_auth_headers(admin_user.id)
    cat_id = client.post("/api/v1/categorias/", json={"nome": "Dev"}, headers=headers).json()["id"]

    ev_payload = {
        "titulo": "Workshop Python",
        "descricao": "Aula prática",
        "capacidade": 10,
        "data_inicio": _futuro_iso(1),
        "data_fim": _futuro_iso(2),
        "categoria_id": cat_id,
        "organizador_id": admin_user.id,
    }
    ev_id = client.post("/api/v1/eventos/", json=ev_payload, headers=headers).json()["id"]

    part_headers = get_auth_headers(participante_user.id)
    client.post("/api/v1/inscricoes/", json={"evento_id": ev_id, "usuario_id": participante_user.id}, headers=part_headers)

    res_dup = client.post("/api/v1/inscricoes/", json={"evento_id": ev_id, "usuario_id": participante_user.id}, headers=part_headers)
    assert res_dup.status_code == 400
    assert "já está inscrito" in res_dup.json()["detail"]


def test_respeitar_capacidade_maxima_evento(client, admin_user, participante_user):
    headers = get_auth_headers(admin_user.id)
    cat_id = client.post("/api/v1/categorias/", json={"nome": "Exclusivo"}, headers=headers).json()["id"]

    ev_payload = {
        "titulo": "Palestra VIP",
        "descricao": "Vagas restritas",
        "capacidade": 1,
        "data_inicio": _futuro_iso(1),
        "data_fim": _futuro_iso(2),
        "categoria_id": cat_id,
        "organizador_id": admin_user.id,
    }
    ev_id = client.post("/api/v1/eventos/", json=ev_payload, headers=headers).json()["id"]

    part_headers = get_auth_headers(participante_user.id)
    client.post("/api/v1/inscricoes/", json={"evento_id": ev_id, "usuario_id": participante_user.id}, headers=part_headers)

    res_lotado = client.post("/api/v1/inscricoes/", json={"evento_id": ev_id, "usuario_id": admin_user.id}, headers=headers)
    assert res_lotado.status_code == 400
    assert "Evento lotado" in res_lotado.json()["detail"]


def test_impedir_autorregistro_como_admin(client):
    payload = {
        "nome": "Hacker Tentativa",
        "email": "hacker@teste.com",
        "senha": "123",
        "perfil": "ADMINISTRADOR",
    }
    res = client.post("/api/v1/usuarios/", json=payload)
    assert res.status_code == 201
    assert res.json()["perfil"] == "PARTICIPANTE"


def test_impedir_evento_com_data_no_passado(client, admin_user):
    headers = get_auth_headers(admin_user.id)
    cat_id = client.post("/api/v1/categorias/", json={"nome": "História"}, headers=headers).json()["id"]

    ev_payload = {
        "titulo": "Evento Passado",
        "descricao": "Inválido",
        "capacidade": 50,
        "data_inicio": _futuro_iso(-2),
        "data_fim": _futuro_iso(1),
        "categoria_id": cat_id,
        "organizador_id": admin_user.id,
    }
    res = client.post("/api/v1/eventos/", json=ev_payload, headers=headers)
    assert res.status_code == 400
    assert "no passado" in res.json()["detail"]


def test_emitir_certificado_e_impedir_duplicidade(client, organizador_user, participante_user):
    org_headers = get_auth_headers(organizador_user.id)
    cat_id = client.post("/api/v1/categorias/", json={"nome": "Extensão"}, headers=org_headers).json()["id"]

    ev_payload = {
        "titulo": "Simpósio de Engenharia",
        "descricao": "Apresentação de artigos",
        "capacidade": 30,
        "data_inicio": _futuro_iso(1),
        "data_fim": _futuro_iso(2),
        "categoria_id": cat_id,
    }
    ev_id = client.post("/api/v1/eventos/", json=ev_payload, headers=org_headers).json()["id"]

    part_headers = get_auth_headers(participante_user.id)
    insc_id = client.post(
        "/api/v1/inscricoes/",
        json={"evento_id": ev_id, "usuario_id": participante_user.id},
        headers=part_headers,
    ).json()["id"]

    res_cert = client.post("/api/v1/certificados/", json={"inscricao_id": insc_id}, headers=org_headers)
    assert res_cert.status_code == 201
    assert res_cert.json()["codigo_validacao"].startswith("CERT-")

    res_dup = client.post("/api/v1/certificados/", json={"inscricao_id": insc_id}, headers=org_headers)
    assert res_dup.status_code == 400
    assert "já emitido" in res_dup.json()["detail"]


def test_organizador_nao_altera_evento_de_outro_organizador(client, organizador_user):
    org1_headers = get_auth_headers(organizador_user.id)
    cat_id = client.post("/api/v1/categorias/", json={"nome": "Gestão"}, headers=org1_headers).json()["id"]

    ev_payload = {
        "titulo": "Evento Org 1",
        "descricao": "Restrito ao criador",
        "capacidade": 20,
        "data_inicio": _futuro_iso(1),
        "data_fim": _futuro_iso(2),
        "categoria_id": cat_id,
    }
    ev_id = client.post("/api/v1/eventos/", json=ev_payload, headers=org1_headers).json()["id"]

    org2_res = client.post(
        "/api/v1/usuarios/",
        json={
            "nome": "Segundo Organizador",
            "email": "org2@teste.com",
            "senha": "123",
            "perfil": "ORGANIZADOR",
        },
    ).json()
    org2_headers = get_auth_headers(org2_res["id"])

    res_put = client.put(
        f"/api/v1/eventos/{ev_id}",
        json={"titulo": "Título Invasor"},
        headers=org2_headers,
    )
    assert res_put.status_code == 403