from datetime import UTC, date, datetime, timedelta

from sqlalchemy import select

from app.core.constants import PerfilUsuario, StatusCandidatura, StatusEntrevista, StatusTarefa, StatusUsuario, StatusVaga, TipoQuestionario
from app.core.security import hash_password
from app.database.session import SessionLocal
from app.models import (Candidatura, Competencia, ConfiguracaoSistema, ConsentimentoLGPD, Conversa, Entrevista, ExperienciaProfissional, FormacaoAcademica, HistoricoEtapa, Mensagem, Notificacao, PerfilFuncionario, Questionario, ResultadoQuestionario, Tarefa, Usuario, Vaga, VagaFavorita)

JOBS = [
    ("TM-ENG-001", "Estagiário de Engenharia", "Engenharia", "Guarulhos, SP", "Presencial", "Estágio", 2, 0, StatusVaga.ABERTA),
    ("TM-PRO-002", "Operador de Produção", "Produção", "Guarulhos, SP", "Presencial", "CLT", 5, 1, StatusVaga.ABERTA),
    ("TM-MAN-003", "Técnico de Manutenção", "Manutenção", "Guarulhos, SP", "Presencial", "CLT", 2, 2, StatusVaga.ABERTA),
    ("TM-QUA-004", "Analista de Qualidade", "Qualidade", "Guarulhos, SP", "Híbrida", "CLT", 1, 2, StatusVaga.ABERTA),
    ("TM-ADM-005", "Assistente Administrativo", "Administrativo", "São Paulo, SP", "Híbrida", "CLT", 1, 1, StatusVaga.ABERTA),
    ("TM-TI-006", "Desenvolvedor de Sistemas Júnior", "Tecnologia da Informação", "São Paulo, SP", "Híbrida", "CLT", 2, 1, StatusVaga.ABERTA),
    ("TM-ENG-007", "Engenheiro de Processos", "Engenharia", "Guarulhos, SP", "Presencial", "CLT", 1, 3, StatusVaga.PAUSADA),
    ("TM-RH-008", "Analista de Recursos Humanos", "Recursos Humanos", "São Paulo, SP", "Híbrida", "CLT", 1, 2, StatusVaga.ABERTA),
]


def seed() -> None:
    with SessionLocal() as db:
        admin = db.scalar(select(Usuario).where(Usuario.email == "admin@metroform.com"))
        if not admin:
            admin = Usuario(nome="Administrador TalentMatch", email="admin@metroform.com", senha_hash=hash_password("Admin@123"), perfil=PerfilUsuario.ADMIN, status=StatusUsuario.ATIVO); db.add(admin); db.flush()
        employee = db.scalar(select(Usuario).where(Usuario.email == "funcionario@metroform.com"))
        if not employee:
            employee = Usuario(nome="Ricardo Oliveira", email="funcionario@metroform.com", senha_hash=hash_password("Funcionario@123"), perfil=PerfilUsuario.FUNCIONARIO, status=StatusUsuario.ATIVO); db.add(employee); db.flush()
            profile = PerfilFuncionario(usuario_id=employee.id, cargo_atual="Assistente Administrativo", departamento="Administrativo", telefone="(11) 99999-1234", resumo="Profissional organizado, colaborativo e orientado a resultados.", curriculo_path="uploads/curriculo_ricardo_placeholder.pdf", progresso=88); db.add(profile); db.flush()
            db.add_all([ExperienciaProfissional(perfil_id=profile.id, empresa="Metroform", cargo="Assistente Administrativo", inicio=date(2023, 1, 10), fim=None, descricao="Rotinas administrativas e indicadores."), FormacaoAcademica(perfil_id=profile.id, instituicao="Universidade Metropolitana", curso="Administração", nivel="Graduação", conclusao=date(2025, 12, 1))])
        for i in range(1, 11):
            email = f"candidato{i}@example.com"
            if not db.scalar(select(Usuario).where(Usuario.email == email)):
                candidate = Usuario(nome=f"Candidato Demonstração {i}", email=email, senha_hash=hash_password(f"Candidato@{i:03}"), perfil=PerfilUsuario.FUNCIONARIO, status=StatusUsuario.ATIVO); db.add(candidate); db.flush(); db.add(PerfilFuncionario(usuario_id=candidate.id, cargo_atual="Profissional", departamento="Operações", progresso=60 + i))
        for name, category in [("Python", "Técnica"), ("SQL", "Técnica"), ("Git", "Técnica"), ("Comunicação", "Comportamental"), ("Trabalho em equipe", "Comportamental")]:
            if not db.scalar(select(Competencia).where(Competencia.nome == name)): db.add(Competencia(nome=name, categoria=category))
        db.flush()
        for code, title, department, location, modality, contract, qty, exp, status in JOBS:
            if not db.scalar(select(Vaga).where(Vaga.codigo == code)):
                db.add(Vaga(codigo=code, titulo=title, departamento=department, local=location, modalidade=modality, contrato=contract, quantidade=qty, experiencia_anos=exp, descricao=f"Oportunidade para {title} na Metroform.", responsabilidades="Atuar com segurança, qualidade e colaboração; acompanhar indicadores; propor melhorias.", requisitos_obrigatorios=f"Formação compatível e disponibilidade. Experiência: {exp} ano(s).", requisitos_desejaveis="Conhecimento do setor industrial e melhoria contínua.", beneficios="Vale-transporte, refeição, assistência médica e desenvolvimento.", abertura=date.today(), limite=date.today() + timedelta(days=45), responsavel_id=admin.id, status=status))
        db.commit()
        employee = db.scalar(select(Usuario).where(Usuario.email == "funcionario@metroform.com")); jobs = list(db.scalars(select(Vaga).order_by(Vaga.id)))
        if employee and not db.scalar(select(Candidatura).where(Candidatura.usuario_id == employee.id)):
            apps = [Candidatura(usuario_id=employee.id, vaga_id=jobs[4].id, status=StatusCandidatura.ENTREVISTA_RH, score_tecnico=78, score_comportamental=86, score_experiencia=75, score_formacao=82, score_competencias=80, score_total=80), Candidatura(usuario_id=employee.id, vaga_id=jobs[7].id, status=StatusCandidatura.TESTE_TECNICO, score_total=62)]; db.add_all(apps); db.flush()
            db.add_all([VagaFavorita(usuario_id=employee.id, vaga_id=jobs[5].id), Tarefa(usuario_id=employee.id, candidatura_id=apps[1].id, titulo="Enviar comprovante de formação", descricao="Anexe o documento em PDF.", prazo=datetime.now(UTC)+timedelta(days=3), status=StatusTarefa.PENDENTE), Entrevista(candidatura_id=apps[0].id, inicio=datetime.now(UTC)+timedelta(days=5), local="Metroform — Guarulhos", status=StatusEntrevista.CONFIRMADA), Notificacao(usuario_id=employee.id, titulo="Entrevista confirmada", texto="Sua entrevista com o RH foi confirmada.", link=f"/funcionario/candidaturas/{apps[0].id}"), ConsentimentoLGPD(usuario_id=employee.id, finalidade="Recrutamento e seleção", aceito=True)])
            conversation = Conversa(candidatura_id=apps[0].id, assunto="Entrevista com RH"); db.add(conversation); db.flush(); db.add_all([Mensagem(conversa_id=conversation.id, remetente_id=admin.id, conteudo="Olá Ricardo, sua entrevista está confirmada."), Mensagem(conversa_id=conversation.id, remetente_id=employee.id, conteudo="Obrigado! Estarei presente.", lida_em=datetime.now(UTC))])
            questionnaire = Questionario(titulo="Conhecimentos Administrativos", tipo=TipoQuestionario.TECNICO, publicado=True, tempo_minutos=30); db.add(questionnaire); db.flush(); db.add(ResultadoQuestionario(usuario_id=employee.id, questionario_id=questionnaire.id, nota=82, concluido_em=datetime.now(UTC)))
        candidates = list(db.scalars(select(Usuario).where(Usuario.email.like("candidato%@example.com"))))
        current = db.scalar(select(Candidatura).where(Candidatura.usuario_id.in_([c.id for c in candidates]))) if candidates else None
        if not current:
            for i, candidate in enumerate(candidates):
                for offset in range(2 if i < 5 else 1):
                    app = Candidatura(usuario_id=candidate.id, vaga_id=jobs[(i+offset)%len(jobs)].id, status=list(StatusCandidatura)[(i+offset)%6], score_tecnico=60+i*2, score_comportamental=70+i, score_experiencia=55+i*3, score_formacao=70, score_competencias=65+i, score_total=68+i); db.add(app); db.flush(); db.add(HistoricoEtapa(candidatura_id=app.id, origem="ENVIADA", destino=app.status.value, autor_id=admin.id, observacao="Movimentação de demonstração"))
        if not db.scalar(select(ConfiguracaoSistema).where(ConfiguracaoSistema.chave == "retencao_dias")): db.add(ConfiguracaoSistema(chave="retencao_dias", valor="730", descricao="Retenção de dados de candidatos"))
        db.commit()


if __name__ == "__main__": seed()
