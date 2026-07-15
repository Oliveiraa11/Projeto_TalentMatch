from datetime import date, datetime
from decimal import Decimal

from sqlalchemy import Boolean, Date, DateTime, Enum, ForeignKey, Index, Integer, Numeric, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.constants import (PerfilUsuario, StatusCandidatura, StatusEntrevista, StatusTarefa, StatusUsuario, StatusVaga, TipoQuestionario)
from app.database.base import Base, TimestampMixin


class Usuario(TimestampMixin, Base):
    __tablename__ = "usuarios"
    id: Mapped[int] = mapped_column(primary_key=True)
    nome: Mapped[str] = mapped_column(String(150), index=True)
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True)
    senha_hash: Mapped[str] = mapped_column(String(255))
    perfil: Mapped[PerfilUsuario] = mapped_column(Enum(PerfilUsuario))
    status: Mapped[StatusUsuario] = mapped_column(Enum(StatusUsuario), default=StatusUsuario.ATIVO)
    tentativas_login: Mapped[int] = mapped_column(default=0)
    bloqueado_ate: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    ultimo_login: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    deleted_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    perfil_funcionario: Mapped["PerfilFuncionario | None"] = relationship(back_populates="usuario", uselist=False)


class PerfilFuncionario(TimestampMixin, Base):
    __tablename__ = "perfis_funcionario"
    id: Mapped[int] = mapped_column(primary_key=True)
    usuario_id: Mapped[int] = mapped_column(ForeignKey("usuarios.id", ondelete="CASCADE"), unique=True)
    cargo_atual: Mapped[str | None] = mapped_column(String(120))
    departamento: Mapped[str | None] = mapped_column(String(120))
    telefone: Mapped[str | None] = mapped_column(String(30))
    resumo: Mapped[str | None] = mapped_column(Text)
    curriculo_path: Mapped[str | None] = mapped_column(String(255))
    progresso: Mapped[int] = mapped_column(default=0)
    usuario: Mapped[Usuario] = relationship(back_populates="perfil_funcionario")


class ExperienciaProfissional(TimestampMixin, Base):
    __tablename__ = "experiencias_profissionais"
    id: Mapped[int] = mapped_column(primary_key=True); perfil_id: Mapped[int] = mapped_column(ForeignKey("perfis_funcionario.id", ondelete="CASCADE"), index=True)
    empresa: Mapped[str] = mapped_column(String(150)); cargo: Mapped[str] = mapped_column(String(120)); inicio: Mapped[date] = mapped_column(Date); fim: Mapped[date | None] = mapped_column(Date); descricao: Mapped[str | None] = mapped_column(Text)


class FormacaoAcademica(TimestampMixin, Base):
    __tablename__ = "formacoes_academicas"
    id: Mapped[int] = mapped_column(primary_key=True); perfil_id: Mapped[int] = mapped_column(ForeignKey("perfis_funcionario.id", ondelete="CASCADE"), index=True)
    instituicao: Mapped[str] = mapped_column(String(150)); curso: Mapped[str] = mapped_column(String(150)); nivel: Mapped[str] = mapped_column(String(60)); conclusao: Mapped[date | None] = mapped_column(Date)


class Competencia(TimestampMixin, Base):
    __tablename__ = "competencias"
    id: Mapped[int] = mapped_column(primary_key=True); nome: Mapped[str] = mapped_column(String(100), unique=True); categoria: Mapped[str] = mapped_column(String(60))


class CompetenciaFuncionario(Base):
    __tablename__ = "competencias_funcionario"
    perfil_id: Mapped[int] = mapped_column(ForeignKey("perfis_funcionario.id", ondelete="CASCADE"), primary_key=True)
    competencia_id: Mapped[int] = mapped_column(ForeignKey("competencias.id", ondelete="CASCADE"), primary_key=True)
    nivel: Mapped[int] = mapped_column(default=1)


class Vaga(TimestampMixin, Base):
    __tablename__ = "vagas"
    id: Mapped[int] = mapped_column(primary_key=True); codigo: Mapped[str] = mapped_column(String(30), unique=True, index=True); titulo: Mapped[str] = mapped_column(String(160), index=True)
    departamento: Mapped[str] = mapped_column(String(100)); local: Mapped[str] = mapped_column(String(120)); modalidade: Mapped[str] = mapped_column(String(30)); contrato: Mapped[str] = mapped_column(String(30))
    quantidade: Mapped[int] = mapped_column(default=1); experiencia_anos: Mapped[int] = mapped_column(default=0); descricao: Mapped[str] = mapped_column(Text); responsabilidades: Mapped[str] = mapped_column(Text)
    requisitos_obrigatorios: Mapped[str] = mapped_column(Text); requisitos_desejaveis: Mapped[str] = mapped_column(Text); beneficios: Mapped[str] = mapped_column(Text)
    abertura: Mapped[date] = mapped_column(Date); limite: Mapped[date] = mapped_column(Date); responsavel_id: Mapped[int] = mapped_column(ForeignKey("usuarios.id"))
    peso_tecnico: Mapped[Decimal] = mapped_column(Numeric(5, 2), default=35); peso_comportamental: Mapped[Decimal] = mapped_column(Numeric(5, 2), default=25); peso_experiencia: Mapped[Decimal] = mapped_column(Numeric(5, 2), default=15); peso_formacao: Mapped[Decimal] = mapped_column(Numeric(5, 2), default=10); peso_competencias: Mapped[Decimal] = mapped_column(Numeric(5, 2), default=15)
    status: Mapped[StatusVaga] = mapped_column(Enum(StatusVaga), default=StatusVaga.RASCUNHO); deleted_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))


class RequisitoVaga(TimestampMixin, Base):
    __tablename__ = "requisitos_vaga"; id: Mapped[int] = mapped_column(primary_key=True); vaga_id: Mapped[int] = mapped_column(ForeignKey("vagas.id", ondelete="CASCADE")); descricao: Mapped[str] = mapped_column(String(255)); obrigatorio: Mapped[bool] = mapped_column(Boolean, default=True)


class CompetenciaVaga(Base):
    __tablename__ = "competencias_vaga"; vaga_id: Mapped[int] = mapped_column(ForeignKey("vagas.id", ondelete="CASCADE"), primary_key=True); competencia_id: Mapped[int] = mapped_column(ForeignKey("competencias.id"), primary_key=True); peso: Mapped[int] = mapped_column(default=1)


class VagaFavorita(TimestampMixin, Base):
    __tablename__ = "vagas_favoritas"; __table_args__ = (UniqueConstraint("usuario_id", "vaga_id"),)
    id: Mapped[int] = mapped_column(primary_key=True); usuario_id: Mapped[int] = mapped_column(ForeignKey("usuarios.id", ondelete="CASCADE")); vaga_id: Mapped[int] = mapped_column(ForeignKey("vagas.id", ondelete="CASCADE"))


class Candidatura(TimestampMixin, Base):
    __tablename__ = "candidaturas"; __table_args__ = (UniqueConstraint("usuario_id", "vaga_id", name="uq_candidatura_usuario_vaga"), Index("ix_candidatura_status", "status"))
    id: Mapped[int] = mapped_column(primary_key=True); usuario_id: Mapped[int] = mapped_column(ForeignKey("usuarios.id")); vaga_id: Mapped[int] = mapped_column(ForeignKey("vagas.id")); status: Mapped[StatusCandidatura] = mapped_column(Enum(StatusCandidatura), default=StatusCandidatura.ENVIADA)
    score_tecnico: Mapped[Decimal] = mapped_column(Numeric(5, 2), default=0); score_comportamental: Mapped[Decimal] = mapped_column(Numeric(5, 2), default=0); score_experiencia: Mapped[Decimal] = mapped_column(Numeric(5, 2), default=0); score_formacao: Mapped[Decimal] = mapped_column(Numeric(5, 2), default=0); score_competencias: Mapped[Decimal] = mapped_column(Numeric(5, 2), default=0); score_total: Mapped[Decimal] = mapped_column(Numeric(5, 2), default=0)


class HistoricoEtapa(TimestampMixin, Base):
    __tablename__ = "historicos_etapa"; id: Mapped[int] = mapped_column(primary_key=True); candidatura_id: Mapped[int] = mapped_column(ForeignKey("candidaturas.id", ondelete="CASCADE")); origem: Mapped[str] = mapped_column(String(50)); destino: Mapped[str] = mapped_column(String(50)); autor_id: Mapped[int] = mapped_column(ForeignKey("usuarios.id")); observacao: Mapped[str | None] = mapped_column(Text)


class Questionario(TimestampMixin, Base):
    __tablename__ = "questionarios"; id: Mapped[int] = mapped_column(primary_key=True); titulo: Mapped[str] = mapped_column(String(160)); tipo: Mapped[TipoQuestionario] = mapped_column(Enum(TipoQuestionario)); publicado: Mapped[bool] = mapped_column(default=False); tempo_minutos: Mapped[int] = mapped_column(default=60)


class Questao(TimestampMixin, Base):
    __tablename__ = "questoes"; id: Mapped[int] = mapped_column(primary_key=True); questionario_id: Mapped[int] = mapped_column(ForeignKey("questionarios.id", ondelete="CASCADE")); enunciado: Mapped[str] = mapped_column(Text); tipo: Mapped[str] = mapped_column(String(40)); pontos: Mapped[Decimal] = mapped_column(Numeric(6, 2), default=1)


class Alternativa(TimestampMixin, Base):
    __tablename__ = "alternativas"; id: Mapped[int] = mapped_column(primary_key=True); questao_id: Mapped[int] = mapped_column(ForeignKey("questoes.id", ondelete="CASCADE")); texto: Mapped[str] = mapped_column(Text); correta: Mapped[bool] = mapped_column(default=False)


class RespostaQuestionario(TimestampMixin, Base):
    __tablename__ = "respostas_questionario"; __table_args__ = (UniqueConstraint("usuario_id", "questao_id"),)
    id: Mapped[int] = mapped_column(primary_key=True); usuario_id: Mapped[int] = mapped_column(ForeignKey("usuarios.id")); questao_id: Mapped[int] = mapped_column(ForeignKey("questoes.id")); resposta: Mapped[str] = mapped_column(Text)


class ResultadoQuestionario(TimestampMixin, Base):
    __tablename__ = "resultados_questionario"; __table_args__ = (UniqueConstraint("usuario_id", "questionario_id"),)
    id: Mapped[int] = mapped_column(primary_key=True); usuario_id: Mapped[int] = mapped_column(ForeignKey("usuarios.id")); questionario_id: Mapped[int] = mapped_column(ForeignKey("questionarios.id")); nota: Mapped[Decimal] = mapped_column(Numeric(5, 2)); concluido_em: Mapped[datetime] = mapped_column(DateTime(timezone=True))


class Tarefa(TimestampMixin, Base):
    __tablename__ = "tarefas"; id: Mapped[int] = mapped_column(primary_key=True); usuario_id: Mapped[int] = mapped_column(ForeignKey("usuarios.id"), index=True); candidatura_id: Mapped[int | None] = mapped_column(ForeignKey("candidaturas.id")); titulo: Mapped[str] = mapped_column(String(160)); descricao: Mapped[str] = mapped_column(Text); prazo: Mapped[datetime] = mapped_column(DateTime(timezone=True)); status: Mapped[StatusTarefa] = mapped_column(Enum(StatusTarefa), default=StatusTarefa.PENDENTE)


class Entrevista(TimestampMixin, Base):
    __tablename__ = "entrevistas"; id: Mapped[int] = mapped_column(primary_key=True); candidatura_id: Mapped[int] = mapped_column(ForeignKey("candidaturas.id"), index=True); inicio: Mapped[datetime] = mapped_column(DateTime(timezone=True)); local: Mapped[str | None] = mapped_column(String(255)); link: Mapped[str | None] = mapped_column(String(500)); status: Mapped[StatusEntrevista] = mapped_column(Enum(StatusEntrevista), default=StatusEntrevista.AGUARDANDO_CONFIRMACAO)


class Conversa(TimestampMixin, Base):
    __tablename__ = "conversas"; id: Mapped[int] = mapped_column(primary_key=True); candidatura_id: Mapped[int] = mapped_column(ForeignKey("candidaturas.id"), index=True); assunto: Mapped[str] = mapped_column(String(160))


class Mensagem(TimestampMixin, Base):
    __tablename__ = "mensagens"; id: Mapped[int] = mapped_column(primary_key=True); conversa_id: Mapped[int] = mapped_column(ForeignKey("conversas.id", ondelete="CASCADE")); remetente_id: Mapped[int] = mapped_column(ForeignKey("usuarios.id")); conteudo: Mapped[str] = mapped_column(Text); lida_em: Mapped[datetime | None] = mapped_column(DateTime(timezone=True)); anexo: Mapped[str | None] = mapped_column(String(255))


class Notificacao(TimestampMixin, Base):
    __tablename__ = "notificacoes"; id: Mapped[int] = mapped_column(primary_key=True); usuario_id: Mapped[int] = mapped_column(ForeignKey("usuarios.id"), index=True); titulo: Mapped[str] = mapped_column(String(160)); texto: Mapped[str] = mapped_column(Text); link: Mapped[str | None] = mapped_column(String(500)); lida_em: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))


class ConfiguracaoSistema(TimestampMixin, Base):
    __tablename__ = "configuracoes_sistema"; id: Mapped[int] = mapped_column(primary_key=True); chave: Mapped[str] = mapped_column(String(120), unique=True); valor: Mapped[str] = mapped_column(Text); descricao: Mapped[str | None] = mapped_column(String(255))


class ConsentimentoLGPD(TimestampMixin, Base):
    __tablename__ = "consentimentos_lgpd"; id: Mapped[int] = mapped_column(primary_key=True); usuario_id: Mapped[int] = mapped_column(ForeignKey("usuarios.id")); finalidade: Mapped[str] = mapped_column(String(255)); aceito: Mapped[bool] = mapped_column(Boolean); ip: Mapped[str | None] = mapped_column(String(45))


class SolicitacaoPrivacidade(TimestampMixin, Base):
    __tablename__ = "solicitacoes_privacidade"; id: Mapped[int] = mapped_column(primary_key=True); usuario_id: Mapped[int] = mapped_column(ForeignKey("usuarios.id")); tipo: Mapped[str] = mapped_column(String(30)); status: Mapped[str] = mapped_column(String(30), default="PENDENTE"); concluida_em: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))


class RegistroAcesso(TimestampMixin, Base):
    __tablename__ = "registros_acesso"; id: Mapped[int] = mapped_column(primary_key=True); usuario_id: Mapped[int | None] = mapped_column(ForeignKey("usuarios.id")); evento: Mapped[str] = mapped_column(String(60)); ip: Mapped[str | None] = mapped_column(String(45)); user_agent: Mapped[str | None] = mapped_column(String(500)); sucesso: Mapped[bool] = mapped_column(Boolean, default=True)
