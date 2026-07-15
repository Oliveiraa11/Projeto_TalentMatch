import pytest
from sqlalchemy import select
from app.core.constants import PerfilUsuario, StatusUsuario, StatusVaga
from app.core.security import hash_password
from app.models import Usuario, Vaga
from app.services.recruitment import apply_to_job

def test_user_job_and_duplicate_application(database):
    admin=Usuario(nome="Admin",email="a@a.com",senha_hash=hash_password("Admin@123"),perfil=PerfilUsuario.ADMIN,status=StatusUsuario.ATIVO)
    user=Usuario(nome="User",email="u@a.com",senha_hash=hash_password("User@1234"),perfil=PerfilUsuario.FUNCIONARIO,status=StatusUsuario.ATIVO)
    database.add_all([admin,user]); database.flush()
    from datetime import date,timedelta
    job=Vaga(codigo="T1",titulo="Teste",departamento="TI",local="SP",modalidade="Híbrida",contrato="CLT",quantidade=1,experiencia_anos=1,descricao="D",responsabilidades="R",requisitos_obrigatorios="R",requisitos_desejaveis="D",beneficios="B",abertura=date.today(),limite=date.today()+timedelta(days=30),responsavel_id=admin.id,status=StatusVaga.ABERTA)
    database.add(job); database.commit()
    assert apply_to_job(database,user.id,job).id
    with pytest.raises(ValueError): apply_to_job(database,user.id,job)
    assert database.scalar(select(Vaga).where(Vaga.codigo=="T1"))

