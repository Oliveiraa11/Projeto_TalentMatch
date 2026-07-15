from nicegui import app, ui
from sqlalchemy import func, select

from app.components.layout import card, empty_state, shell
from app.core.constants import PerfilUsuario, StatusCandidatura, StatusVaga
from app.database.session import SessionLocal
from app.models import Candidatura, Entrevista, Usuario, Vaga
from app.services.auth import authenticate
from app.services.recruitment import apply_to_job


def require(role: PerfilUsuario) -> bool:
    if not app.storage.user.get("id"): ui.navigate.to("/login"); return False
    if app.storage.user.get("role") != role.value: ui.navigate.to("/acesso-negado"); return False
    return True


@ui.page("/")
def root(): ui.navigate.to("/login")


@ui.page("/login")
def login_page():
    if app.storage.user.get("id"): ui.navigate.to("/admin/dashboard" if app.storage.user["role"] == "ADMIN" else "/funcionario/inicio"); return
    def submit():
        with SessionLocal() as db: user = authenticate(db, email.value, password.value)
        if not user: ui.notify("Credenciais inválidas ou acesso temporariamente bloqueado", type="negative"); return
        app.storage.user.update({"id": user.id, "name": user.nome, "role": user.perfil.value, "remember": remember.value})
        ui.navigate.to("/admin/dashboard" if user.perfil == PerfilUsuario.ADMIN else "/funcionario/inicio")
    with ui.column().classes("tm-login w-full"):
        with ui.card().classes("tm-login-card tm-card gap-5"):
            ui.label("TalentMatch").classes("text-3xl font-extrabold text-blue-600"); ui.label("Recrutamento inteligente Metroform").classes("tm-muted")
            email = ui.input("E-mail", validation={"Informe um e-mail válido": lambda v: "@" in v}).props("outlined type=email").classes("w-full")
            password = ui.input("Senha", password=True, password_toggle_button=True).props("outlined").classes("w-full")
            remember = ui.checkbox("Lembrar de mim")
            ui.button("Entrar", on_click=submit).props("unelevated no-caps").classes("w-full bg-primary py-3")
            ui.button("Esqueci minha senha", on_click=lambda: ui.notify("Instruções simuladas enviadas para o e-mail cadastrado", type="info")).props("flat no-caps")


@ui.page("/acesso-negado")
def denied():
    with ui.column().classes("items-center justify-center min-h-screen gap-4"): ui.icon("lock", color="red").classes("text-6xl"); ui.label("Acesso negado").classes("text-3xl font-bold"); ui.label("Seu perfil não possui permissão para esta página."); ui.button("Voltar ao início", on_click=lambda: ui.navigate.to("/login"))


def admin_dashboard():
    if not require(PerfilUsuario.ADMIN): return
    with SessionLocal() as db:
        stats = [db.scalar(select(func.count()).select_from(Vaga).where(Vaga.status == StatusVaga.ABERTA)) or 0, db.scalar(select(func.count()).select_from(Usuario).where(Usuario.perfil == PerfilUsuario.FUNCIONARIO)) or 0, db.scalar(select(func.count()).select_from(Candidatura)) or 0, db.scalar(select(func.count()).select_from(Entrevista)) or 0]
        recent = list(db.scalars(select(Vaga).order_by(Vaga.created_at.desc()).limit(5)))
    def content():
        with ui.element("div").classes("tm-grid w-full"): card("Vagas abertas", str(stats[0]), "work"); card("Candidatos", str(stats[1]), "groups", "indigo"); card("Candidaturas", str(stats[2]), "description", "green"); card("Entrevistas", str(stats[3]), "event", "orange")
        with ui.element("div").classes("grid grid-cols-1 lg:grid-cols-2 gap-4 w-full"):
            with ui.card().classes("tm-card"): ui.label("Funil de recrutamento").classes("text-lg font-bold"); ui.echart({"xAxis":{"type":"category","data":["Inscritos","Triagem","Testes","Entrevistas","Aprovados"]},"yAxis":{"type":"value"},"series":[{"type":"bar","data":[stats[2],12,8,stats[3],2],"itemStyle":{"color":"#2563EB"}}]}).classes("h-72")
            with ui.card().classes("tm-card"): ui.label("Vagas recentes").classes("text-lg font-bold"); [ui.link(job.titulo, f"/admin/vagas/{job.id}").classes("block text-blue-600 py-2") for job in recent]
    shell("ADMIN", "Dashboard", "Visão geral do recrutamento e seleção", content)


def jobs_page(role: PerfilUsuario):
    if not require(role): return
    with SessionLocal() as db: jobs = list(db.scalars(select(Vaga).where(Vaga.deleted_at.is_(None)).order_by(Vaga.created_at.desc())))
    def content():
        with ui.row().classes("w-full gap-3"): ui.input("Pesquisar vagas").props("outlined dense prepend-icon=search").classes("grow"); ui.select(["Todas", "Aberta", "Pausada", "Encerrada"], value="Todas", label="Status").props("outlined dense");
        with ui.element("div").classes("tm-grid-3 w-full"):
            for job in jobs:
                with ui.card().classes("tm-card tm-job"):
                    with ui.row().classes("w-full justify-between"): ui.label(job.titulo).classes("font-bold text-lg"); ui.label(job.status.value.title()).classes("tm-badge")
                    ui.label(f"{job.departamento} • {job.local}").classes("tm-muted"); ui.label(f"{job.modalidade} · {job.contrato} · {job.quantidade} vaga(s)").classes("text-sm")
                    path = f"/{'admin' if role == PerfilUsuario.ADMIN else 'funcionario'}/vagas/{job.id}"; ui.button("Ver detalhes", on_click=lambda p=path: ui.navigate.to(p)).props("flat no-caps color=primary")
        if not jobs: empty_state("Nenhuma vaga encontrada", "Ajuste os filtros ou cadastre uma nova vaga.")
    shell(role.value, "Vagas" if role == PerfilUsuario.ADMIN else "Vagas disponíveis", "Encontre e gerencie oportunidades na Metroform", content)


def job_detail(role: PerfilUsuario, job_id: int):
    if not require(role): return
    with SessionLocal() as db: job = db.get(Vaga, job_id)
    if not job: ui.notify("Vaga não encontrada", type="negative"); return
    def apply():
        with SessionLocal() as db:
            try: apply_to_job(db, app.storage.user["id"], db.get(Vaga, job_id)); ui.notify("Candidatura enviada com sucesso", type="positive")
            except ValueError as exc: ui.notify(str(exc), type="warning")
    def content():
        with ui.card().classes("tm-card w-full"):
            with ui.row().classes("w-full justify-between items-start"):
                with ui.column().classes("gap-1"): ui.label(job.titulo).classes("text-2xl font-bold"); ui.label(f"{job.codigo} • {job.departamento} • {job.local}").classes("tm-muted")
                ui.label(job.status.value.title()).classes("tm-badge")
            ui.separator(); ui.label("Sobre a vaga").classes("font-bold text-lg"); ui.label(job.descricao); ui.label("Responsabilidades").classes("font-bold text-lg mt-3"); ui.label(job.responsabilidades); ui.label("Requisitos").classes("font-bold text-lg mt-3"); ui.label(job.requisitos_obrigatorios); ui.label("Benefícios").classes("font-bold text-lg mt-3"); ui.label(job.beneficios)
            if role == PerfilUsuario.FUNCIONARIO: ui.button("Candidatar-me", on_click=apply, icon="send").props("unelevated no-caps")
            else:
                with ui.row(): ui.button("Editar", on_click=lambda: ui.navigate.to(f"/admin/vagas/{job.id}/editar")).props("unelevated no-caps"); ui.button("Pausar vaga", on_click=lambda: ui.notify("Status atualizado", type="positive")).props("outline no-caps")
    shell(role.value, "Detalhes da vaga", "Informações, requisitos e processo", content)


def applications_page():
    if not require(PerfilUsuario.FUNCIONARIO): return
    with SessionLocal() as db: rows = list(db.execute(select(Candidatura, Vaga).join(Vaga).where(Candidatura.usuario_id == app.storage.user["id"])))
    def content():
        for application, job in rows:
            with ui.card().classes("tm-card w-full"):
                with ui.row().classes("w-full justify-between"): ui.label(job.titulo).classes("text-lg font-bold"); ui.label(application.status.value.replace("_"," ").title()).classes("tm-badge")
                ui.label(f"Candidatura #{application.id} • Score de compatibilidade: {application.score_total}%").classes("tm-muted"); ui.linear_progress(value=list(StatusCandidatura).index(application.status)/9, color="primary").props("rounded")
                ui.button("Acompanhar candidatura", on_click=lambda i=application.id: ui.navigate.to(f"/funcionario/candidaturas/{i}")).props("flat no-caps")
        if not rows: empty_state("Nenhuma candidatura", "Explore as vagas e candidate-se a uma oportunidade.")
    shell("FUNCIONARIO", "Minhas candidaturas", "Acompanhe cada etapa dos seus processos", content)


def generic_page(role: PerfilUsuario, key: str, item_id: int | None = None):
    if not require(role): return
    titles = {"inicio":"Olá, Ricardo!","perfil":"Meu Perfil","candidatos":"Candidatos","processos":"Processos Seletivos","questionarios":"Questionários","relatorios":"Relatórios","usuarios":"Usuários","configuracoes":"Configurações","tarefas":"Tarefas","testes":"Testes","entrevistas":"Entrevistas","mensagens":"Mensagens","notificacoes":"Notificações"}
    title = titles.get(key, key.replace("_"," ").title())
    def content():
        if key == "inicio":
            with ui.element("div").classes("tm-grid w-full"): card("Perfil completo", "88%", "person", "blue"); card("Candidaturas ativas", "2", "assignment", "indigo"); card("Tarefas pendentes", "1", "task", "orange"); card("Próxima entrevista", "5 dias", "event", "green")
        elif key == "processos":
            with ui.row().classes("w-full flex-nowrap overflow-auto gap-4"):
                for stage in ["Triagem","Teste técnico","Entrevista RH","Entrevista gestor","Proposta"]:
                    with ui.column().classes("tm-kanban gap-3"):
                        ui.label(stage).classes("font-bold")
                        ui.label("Candidatos da etapa").classes("tm-muted text-sm")
                        with ui.card().classes("tm-card w-full").props("flat"):
                            ui.label("Registro de demonstração").classes("font-medium")
                            ui.label("Compatibilidade 78%").classes("tm-muted text-xs")
        elif key == "relatorios":
            with ui.element("div").classes("tm-grid w-full"): card("Taxa de aprovação", "18,4%", "trending_up", "green"); card("Tempo médio", "24 dias", "schedule", "orange"); card("Custo por contratação", "R$ 1.240", "payments", "blue"); card("Retenção", "91%", "verified", "indigo")
            ui.echart({"tooltip":{},"legend":{"data":["Candidaturas"]},"xAxis":{"data":["Jan","Fev","Mar","Abr","Mai","Jun"]},"yAxis":{},"series":[{"name":"Candidaturas","type":"line","smooth":True,"data":[42,58,51,78,89,103],"areaStyle":{},"lineStyle":{"color":"#2563EB"}}]}).classes("tm-card w-full h-96")
        elif key == "mensagens":
            with ui.card().classes("tm-card w-full min-h-96"):
                ui.label("RH Metroform").classes("font-bold"); ui.chat_message("Olá! Sua entrevista está confirmada para a próxima semana.", name="Recrutamento", sent=False); ui.chat_message("Obrigado! Estarei presente.", name="Você", sent=True); field=ui.input("Digite uma mensagem").props("outlined").classes("w-full"); ui.button("Enviar", on_click=lambda: (ui.notify("Mensagem enviada", type="positive"), field.set_value(""))).props("unelevated no-caps")
        elif key == "perfil":
            with ui.card().classes("tm-card w-full"):
                with ui.row().classes("items-center"): ui.avatar("RO", size="72px", color="blue-1", text_color="blue-8");
                ui.input("Nome completo", value="Ricardo Oliveira").props("outlined").classes("w-full"); ui.input("Cargo atual", value="Assistente Administrativo").props("outlined").classes("w-full"); ui.textarea("Resumo profissional", value="Profissional organizado e orientado a resultados.").props("outlined").classes("w-full"); ui.button("Salvar alterações", on_click=lambda: ui.notify("Perfil atualizado", type="positive")).props("unelevated no-caps")
        elif key == "configuracoes":
            with ui.card().classes("tm-card w-full"): ui.label("Preferências e segurança").classes("text-lg font-bold"); ui.switch("Notificações por e-mail", value=True); ui.switch("Notificações no sistema", value=True); ui.select(["Português (Brasil)","English"], value="Português (Brasil)", label="Idioma").props("outlined"); ui.button("Salvar configurações", on_click=lambda: ui.notify("Configurações salvas", type="positive")).props("unelevated no-caps")
        else:
            with ui.card().classes("tm-card w-full"):
                ui.input(f"Pesquisar em {title}").props("outlined dense prepend-icon=search").classes("w-full");
                for i in range(1, 6):
                    with ui.row().classes("w-full justify-between items-center py-3 border-b border-slate-100"): ui.label(f"{title} — registro {item_id or i}").classes("font-medium"); ui.label("Ativo").classes("tm-badge"); ui.button("Ver detalhes", on_click=lambda: ui.notify("Detalhes carregados")).props("flat no-caps")
    shell(role.value, title, "Dados atualizados e ações disponíveis", content)


ui.page("/admin/dashboard")(admin_dashboard)
ui.page("/admin/vagas")(lambda: jobs_page(PerfilUsuario.ADMIN))
ui.page("/funcionario/vagas")(lambda: jobs_page(PerfilUsuario.FUNCIONARIO))
ui.page("/funcionario/candidaturas")(applications_page)
ui.page("/admin/vagas/{job_id}")(lambda job_id: job_detail(PerfilUsuario.ADMIN, int(job_id)))
ui.page("/funcionario/vagas/{job_id}")(lambda job_id: job_detail(PerfilUsuario.FUNCIONARIO, int(job_id)))


def register(path: str, role: PerfilUsuario, key: str) -> None:
    def handler() -> None:
        generic_page(role, key)
    ui.page(path)(handler)


for path, key in [("/admin/vagas/nova","nova vaga"),("/admin/candidatos","candidatos"),("/admin/processos","processos"),("/admin/questionarios","questionarios"),("/admin/questionarios/novo","novo questionário"),("/admin/relatorios","relatorios"),("/admin/usuarios","usuarios"),("/admin/usuarios/novo","novo usuário"),("/admin/configuracoes","configuracoes")]: register(path, PerfilUsuario.ADMIN, key)
for path, key in [("/funcionario/inicio","inicio"),("/funcionario/perfil","perfil"),("/funcionario/tarefas","tarefas"),("/funcionario/testes","testes"),("/funcionario/entrevistas","entrevistas"),("/funcionario/mensagens","mensagens"),("/funcionario/notificacoes","notificacoes"),("/funcionario/configuracoes","configuracoes")]: register(path, PerfilUsuario.FUNCIONARIO, key)


def register_detail(path: str, role: PerfilUsuario, key: str) -> None:
    def handler(id: str) -> None:
        generic_page(role, key, int(id))
    ui.page(path)(handler)


for path,key in [("/admin/vagas/{id}/editar","editar vaga"),("/admin/candidatos/{id}","candidatos"),("/admin/processos/{id}","processos"),("/admin/questionarios/{id}","questionarios"),("/admin/questionarios/{id}/editar","editar questionário"),("/admin/usuarios/{id}","usuarios")]: register_detail(path, PerfilUsuario.ADMIN, key)
for path,key in [("/funcionario/candidaturas/{id}","candidaturas"),("/funcionario/tarefas/{id}","tarefas"),("/funcionario/testes/{id}","testes"),("/funcionario/testes/{id}/resultado","resultado do teste"),("/funcionario/entrevistas/{id}","entrevistas"),("/funcionario/mensagens/{id}","mensagens")]: register_detail(path, PerfilUsuario.FUNCIONARIO, key)
