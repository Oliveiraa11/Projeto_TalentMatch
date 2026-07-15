# TalentMatch — Metroform

Plataforma de recrutamento e seleção com áreas protegidas de RH e funcionário, construída em Python/NiceGUI sobre FastAPI, SQLAlchemy 2 e PostgreSQL.

## Arquitetura

- `app/core`: configuração, enums e segurança Argon2.
- `app/database`: engine, sessão e seed idempotente.
- `app/models`: domínio relacional completo.
- `app/services`: autenticação, candidatura e matching.
- `app/components`: shell responsivo e componentes compartilhados.
- `app/pages`: rotas NiceGUI administrativas e do funcionário.
- `alembic`: migrations.
- `tests`: segurança, matching, domínio e seed.

O visual foi derivado do projeto Stitch `TalentMatch Metroform Interface`; consulte `docs/stitch_screen_map.md` e `docs/layout_gap_analysis.md`.

## Execução local

Requer Python 3.12+ e PostgreSQL. Para avaliação rápida, o valor padrão de `DATABASE_URL` usa SQLite; produção e Docker usam PostgreSQL.

```bash
cd talentmatch
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
alembic upgrade head
python -m app.database.seed
python main.py
```

Acesse `http://localhost:8080`.

## Docker

```bash
copy .env.example .env
docker compose up --build
```

O container aguarda o healthcheck do PostgreSQL, executa migration, seed e inicia a aplicação. Há volumes persistentes para banco e uploads.

## Testes e qualidade

```bash
ruff check .
pytest -q
```

## Credenciais exclusivamente de demonstração

- ADMIN: `admin@metroform.com` / `Admin@123`
- FUNCIONÁRIO: `funcionario@metroform.com` / `Funcionario@123`

As senhas são armazenadas exclusivamente como hashes Argon2. O login possui bloqueio temporário após cinco falhas.

## Matching

Pesos padrão: técnico 35%, comportamental 25%, experiência 15%, formação 10% e competências 15%. Notas são validadas entre 0 e 100, pesos devem somar 100%, e o resultado traz composição explicável. Trata-se de recomendação; a decisão final pertence ao RH.

## Segurança e LGPD

Rotas verificam sessão e perfil; candidaturas possuem constraint de unicidade; registros são sempre filtrados pelo usuário; uploads previstos aceitam apenas PDF com nome seguro e limite; secrets ficam no ambiente. O modelo contempla consentimento, finalidade, exportação/exclusão, retenção e logs de acesso. Cookies seguros devem ser habilitados por `COOKIE_SECURE=true` sob HTTPS.

## Rotas

Foram registradas todas as rotas administrativas e de funcionário especificadas no escopo, inclusive detalhes e formulários dinâmicos. Não existem páginas principais “em construção”.

## Limitações conhecidas

- Recuperação de senha e envio de e-mail são simulados, pois não há provedor SMTP configurado.
- Uploads usam placeholder no seed; armazenamento externo não foi configurado.
- Links de videoconferência dependem do provedor escolhido pela Metroform.
- Para produção, substitua todos os secrets e ative HTTPS/cookies seguros.
