# API de Eventos Acadêmicos

API RESTful desenvolvida com **FastAPI**, **SQLAlchemy** e **PostgreSQL** para gestão centralizada de eventos acadêmicos, inscrições e emissão de certificados digitais com autenticação JWT e controle de acesso baseado em perfis (RBAC).

- **Repositório GitHub:** `https://github.com/ItaloGabriel123/gerenciador-eventos-api`
- **API em Produção (Swagger UI):** `https://gerenciador-eventos-api-bs2c.onrender.com/docs`

---

## Tecnologias Utilizadas

- **Linguagem:** Python 3.10+
- **Framework Web:** FastAPI & Uvicorn
- **ORM e Migrações:** SQLAlchemy 2.0 & Alembic
- **Banco de Dados:** PostgreSQL (produção) / SQLite (testes automatizados em memória)
- **Validação de Dados:** Pydantic v2 & Pydantic Settings
- **Segurança:** OAuth2 com JWT (`python-jose`) e hash de senhas com `bcrypt` (`passlib`)
- **Testes Automatizados:** Pytest & HTTPX (`TestClient`)
- **Interface Visual (Opcional):** Streamlit (`app_frontend.py`)

---

## Estrutura do Projeto

```text
gerenciador-eventos-api/
├── alembic/                 # Scripts de migração de banco de dados
├── api/
│   └── v1/
│       ├── endpoints/       # Roteadores REST (auth, usuario, categoria, evento, inscricao, certificado)
│       └── api.py           # Agregador de rotas da versão v1
├── core/
│   ├── configs.py           # Variáveis de ambiente e configurações Pydantic
│   ├── database.py          # Engine SQLAlchemy e fábrica de sessões
│   ├── deps.py              # Injeção de dependências, validação JWT e RBAC
│   └── security.py          # Geração/verificação de hash bcrypt e tokens JWT
├── models/                  # Modelos relacionais SQLAlchemy
├── schemas/                 # Contratos de entrada/saída Pydantic
├── tests/                   # Suíte de testes automatizados com Pytest (22 testes)
├── .env.example             # Modelo de variáveis de ambiente
├── .gitignore               # Arquivos ignorados no controle de versão
├── alembic.ini              # Configuração do Alembic
├── app_frontend.py          # Frontend auxiliar em Streamlit
├── criar_tabelas.py         # Script utilitário de criação de tabelas
├── main.py                  # Ponto de entrada da aplicação FastAPI e handlers globais
├── README.md                # Documentação técnica do projeto
└── requirements.txt         # Dependências Python