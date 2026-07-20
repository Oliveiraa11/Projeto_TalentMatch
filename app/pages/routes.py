from nicegui import app, ui
from sqlalchemy import func, select

from app.components.layout import card, empty_state, page_header, shell, status_chip
from app.core.constants import PerfilUsuario, StatusCandidatura, StatusVaga
from app.database.session import SessionLocal
from app.models import Candidatura, Entrevista, PerfilFuncionario, Usuario, Vaga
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

    with ui.element("div").classes("tm-login"):
        with ui.card().classes("tm-login-shell"):
            with ui.element("div").classes("tm-login-side"):
                with ui.row().classes("items-center gap-3"):
                    ui.icon("workspace_premium").classes("tm-login-logo-icon")
                    ui.label("METROFORM").classes("tm-login-logo")
                ui.label("TalentMatch").classes("tm-login-brand")
                ui.label("Recrutamento inteligente para empresas que escalam").classes("tm-login-tagline")
                with ui.column().classes("tm-login-features gap-4"):
                    for item in ["Painéis claros para decisões", "Fluxo completo de recrutamento", "Processos seguros e auditáveis"]:
                        with ui.row().classes("items-start gap-3"):
                            with ui.element("div").classes("tm-login-feature-icon"):
                                ui.icon("check", color="white").classes("text-base")
                            ui.label(item).classes("tm-login-feature")
                ui.label("Acompanhe vagas, candidatos e entrevistas com controle e transparência.").classes("tm-login-caption")
            with ui.column().classes("tm-login-form"):
                ui.label("Bem-vindo de volta").classes("tm-login-form-title")
                ui.label("Faça login para acessar o painel Metroform e continuar seus processos.").classes("tm-login-form-subtitle")
                email = ui.input("E-mail", validation={"Informe um e-mail válido": lambda v: "@" in v}).props("outlined type=email").classes("w-full tm-login-field")
                password = ui.input("Senha", password=True, password_toggle_button=True).props("outlined").classes("w-full tm-login-field")
                with ui.row().classes("items-center justify-between gap-2"):
                    remember = ui.checkbox("Lembrar de mim").classes("tm-login-checkbox")
                    ui.button(
                        "Esqueci minha senha",
                        on_click=lambda: ui.notify(
                            "Instruções simuladas enviadas para o e-mail cadastrado",
                            type="info",
                        ),
                    ).props("flat no-caps").classes("tm-login-forgot")
                ui.button("Entrar", on_click=submit).props("unelevated no-caps").classes("tm-login-button")


@ui.page("/acesso-negado")
def denied():
    with ui.column().classes("items-center justify-center min-h-screen gap-4 p-4"):
        with ui.card().classes("tm-card items-center gap-4 px-8 py-8"):
            ui.icon("lock", color="red").classes("text-6xl")
            ui.label("Acesso negado").classes("text-3xl font-bold")
            ui.label("Seu perfil não possui permissão para esta página.").classes("tm-muted")
            ui.button("Voltar ao início", on_click=lambda: ui.navigate.to("/login")).props("unelevated no-caps")


def admin_dashboard():
    if not require(PerfilUsuario.ADMIN): return
    with SessionLocal() as db:
        stats = [db.scalar(select(func.count()).select_from(Vaga).where(Vaga.status == StatusVaga.ABERTA)) or 0, db.scalar(select(func.count()).select_from(Usuario).where(Usuario.perfil == PerfilUsuario.FUNCIONARIO)) or 0, db.scalar(select(func.count()).select_from(Candidatura)) or 0, db.scalar(select(func.count()).select_from(Entrevista)) or 0]
        recent = list(db.scalars(select(Vaga).order_by(Vaga.created_at.desc()).limit(5)))

    def content():
        page_header("Dashboard RH", "Visão geral do pipeline, vagas e atividade recente", badge="Painel operacional", actions=lambda: ui.button("Exportar relatório", icon="download", on_click=lambda: ui.notify("Relatório pronto", type="positive")).props("outline no-caps"))
        with ui.element("div").classes("tm-grid w-full"):
            card("Vagas abertas", str(stats[0]), "work", "blue", "Abertas para candidatura")
            card("Candidatos", str(stats[1]), "groups", "indigo", "No pool ativo")
            card("Candidaturas", str(stats[2]), "description", "green", "No processo atual")
            card("Entrevistas", str(stats[3]), "event", "orange", "Agendadas e confirmadas")
        with ui.element("div").classes("grid grid-cols-1 xl:grid-cols-[1.2fr_0.8fr] gap-4 w-full"):
            with ui.card().classes("tm-card"):
                ui.label("Funil de recrutamento").classes("text-lg font-bold")
                ui.echart({"xAxis":{"type":"category","data":["Inscritos","Triagem","Testes","Entrevistas","Aprovados"]},"yAxis":{"type":"value"},"series":[{"type":"bar","data":[stats[2],12,8,stats[3],2],"itemStyle":{"color":"#2563EB"}}]}).classes("h-72")
            with ui.card().classes("tm-card"):
                ui.label("Vagas recentes").classes("text-lg font-bold")
                with ui.column().classes("gap-2 mt-3"):
                    for job in recent:
                        with ui.row().classes("w-full justify-between items-center py-2 border-b border-slate-100"):
                            ui.link(job.titulo, f"/admin/vagas/{job.id}").classes("text-blue-600 font-medium")
                            status_chip(job.status.value.title(), "primary")
    shell("ADMIN", "Dashboard", "Visão geral do recrutamento e seleção", content)


def jobs_page(role: PerfilUsuario):
    if not require(role): return
    with SessionLocal() as db: jobs = list(db.scalars(select(Vaga).where(Vaga.deleted_at.is_(None)).order_by(Vaga.created_at.desc())))

    def content():
        page_header("Vagas", "Encontre e gerencie oportunidades na Metroform", badge="Recrutamento", actions=lambda: ui.button("Nova vaga", icon="add", on_click=lambda: ui.navigate.to("/admin/vagas/nova")).props("unelevated no-caps"))
        with ui.element("div").classes("tm-filter-bar w-full flex-wrap items-center"):
            ui.input("Pesquisar vagas").props("outlined dense prepend-icon=search").classes("grow min-w-[280px]")
            ui.select(["Todas", "Aberta", "Pausada", "Encerrada"], value="Todas", label="Status").props("outlined dense")
            ui.button("Filtrar", icon="filter_alt").props("outline no-caps")
        with ui.element("div").classes("tm-grid-3 w-full"):
            for job in jobs:
                with ui.card().classes("tm-card tm-job"):
                    with ui.row().classes("w-full justify-between items-start"):
                        ui.label(job.titulo).classes("font-bold text-lg")
                        status_chip(job.status.value.title(), "primary")
                    ui.label(f"{job.departamento} • {job.local}").classes("tm-muted")
                    ui.label(f"{job.modalidade} · {job.contrato} · {job.quantidade} vaga(s)").classes("text-sm")
                    ui.label(f"Experiência: {job.experiencia_anos} ano(s)").classes("tm-muted text-sm")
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
        page_header(job.titulo, f"{job.codigo} • {job.departamento} • {job.local}", badge=job.status.value.title(), actions=lambda: ui.button("Compartilhar", icon="share", on_click=lambda: ui.notify("Link copiado", type="positive")).props("outline no-caps"))
        with ui.element("div").classes("grid grid-cols-1 xl:grid-cols-[1.2fr_0.8fr] gap-4 w-full"):
            with ui.card().classes("tm-card"):
                ui.label("Sobre a vaga").classes("font-bold text-lg")
                ui.label(job.descricao).classes("tm-muted")
                ui.label("Responsabilidades").classes("font-bold text-lg mt-3")
                ui.label(job.responsabilidades).classes("tm-muted")
                ui.label("Requisitos").classes("font-bold text-lg mt-3")
                ui.label(job.requisitos_obrigatorios).classes("tm-muted")
                ui.label("Benefícios").classes("font-bold text-lg mt-3")
                ui.label(job.beneficios).classes("tm-muted")
                if role == PerfilUsuario.FUNCIONARIO:
                    ui.button("Candidatar-me", on_click=apply, icon="send").props("unelevated no-caps").classes("mt-4")
                else:
                    with ui.row().classes("gap-2 mt-4"):
                        ui.button("Editar", on_click=lambda: ui.navigate.to(f"/admin/vagas/{job.id}/editar")).props("unelevated no-caps")
                        ui.button("Pausar vaga", on_click=lambda: ui.notify("Status atualizado", type="positive")).props("outline no-caps")
            with ui.card().classes("tm-card"):
                ui.label("Resumo rápido").classes("font-bold text-lg")
                with ui.column().classes("gap-2 mt-2"):
                    ui.label(f"Contrato: {job.contrato}").classes("tm-muted")
                    ui.label(f"Modalidade: {job.modalidade}").classes("tm-muted")
                    ui.label(f"Vagas: {job.quantidade}").classes("tm-muted")
                    ui.label(f"Experiência: {job.experiencia_anos} ano(s)").classes("tm-muted")
    shell(role.value, "Detalhes da vaga", "Informações, requisitos e processo", content)


def applications_page():
    if not require(PerfilUsuario.FUNCIONARIO): return
    with SessionLocal() as db: rows = list(db.execute(select(Candidatura, Vaga).join(Vaga).where(Candidatura.usuario_id == app.storage.user["id"])))

    def content():
        page_header("Minhas candidaturas", "Acompanhe cada etapa dos seus processos", badge="Fluxo ativo")
        for application, job in rows:
            with ui.card().classes("tm-card w-full"):
                with ui.row().classes("w-full justify-between"):
                    ui.label(job.titulo).classes("text-lg font-bold")
                    status_chip(application.status.value.replace("_", " ").title(), "primary")
                ui.label(f"Candidatura #{application.id} • Score de compatibilidade: {application.score_total}%").classes("tm-muted")
                ui.linear_progress(value=list(StatusCandidatura).index(application.status)/9, color="primary").props("rounded")
                ui.button("Acompanhar candidatura", on_click=lambda i=application.id: ui.navigate.to(f"/funcionario/candidaturas/{i}")).props("flat no-caps")
        if not rows: empty_state("Nenhuma candidatura", "Explore as vagas e candidate-se a uma oportunidade.")
    shell("FUNCIONARIO", "Minhas candidaturas", "Acompanhe cada etapa dos seus processos", content)


def candidates_page():
    if not require(PerfilUsuario.ADMIN): return
    with SessionLocal() as db:
        rows = list(db.execute(select(Usuario, PerfilFuncionario).join(PerfilFuncionario, PerfilFuncionario.usuario_id == Usuario.id, isouter=True).where(Usuario.perfil == PerfilUsuario.FUNCIONARIO, Usuario.deleted_at.is_(None)).order_by(Usuario.created_at.desc())))

    def content():
        page_header("Candidatos", "Acompanhe perfis, status e evolução do pipeline", badge="Talent pool", actions=lambda: ui.button("Exportar", icon="download", on_click=lambda: ui.notify("Exportação iniciada", type="positive")).props("outline no-caps"))
        with ui.element("div").classes("tm-filter-bar w-full flex-wrap items-center"):
            ui.input("Pesquisar candidato").props("outlined dense prepend-icon=search").classes("grow min-w-[280px]")
            ui.select(["Todos", "Ativos", "Inativos"], value="Todos", label="Status").props("outlined dense")
            ui.button("Filtrar", icon="filter_alt").props("outline no-caps")
        with ui.card().classes("tm-card w-full"):
            with ui.element("div").classes("tm-table-shell"):
                with ui.element("table").classes("tm-table"):
                    with ui.element("thead"):
                        with ui.element("tr"):
                            for header in ["Nome", "E-mail", "Departamento", "Status", "Ações"]:
                                with ui.element("th"):
                                    ui.label(header).classes("font-semibold")
                    with ui.element("tbody"):
                        for user, profile in rows:
                            with ui.element("tr"):
                                with ui.element("td"):
                                    ui.label(user.nome).classes("font-medium")
                                with ui.element("td"):
                                    ui.label(user.email).classes("tm-muted")
                                with ui.element("td"):
                                    ui.label(profile.departamento if profile else "—").classes("tm-muted")
                                with ui.element("td"):
                                    status_chip(user.status.value.title(), "success")
                                with ui.element("td"):
                                    ui.button("Ver perfil", on_click=lambda uid=user.id: ui.navigate.to(f"/admin/candidatos/{uid}")).props("flat no-caps color=primary")
        if not rows: empty_state("Nenhum candidato encontrado", "Ainda não há perfis cadastrados para análise.")
    shell("ADMIN", "Candidatos", "Gerencie o talent pool e acompanhe os candidatos", content)


def generic_page(role: PerfilUsuario, key: str, item_id: int | None = None):
    if not require(role): return
    titles = {"inicio":"Olá, Ricardo!","perfil":"Meu Perfil","candidatos":"Candidatos","processos":"Processos Seletivos","questionarios":"Questionários","relatorios":"Relatórios","usuarios":"Usuários","configuracoes":"Configurações","tarefas":"Tarefas","testes":"Testes","entrevistas":"Entrevistas","mensagens":"Mensagens","notificacoes":"Notificações"}
    title = titles.get(key, key.replace("_", " ").title())

    def content():
        page_header(title, "Dados atualizados e ações disponíveis", badge="Fluxo completo")
        if key == "inicio":
            with ui.element("div").classes("tm-grid w-full"):
                card("Perfil completo", "88%", "person", "blue", "Progresso do seu perfil")
                card("Candidaturas ativas", "2", "assignment", "indigo", "Em andamento")
                card("Tarefas pendentes", "1", "task", "orange", "Próximo prazo")
                card("Próxima entrevista", "5 dias", "event", "green", "Confirmada")
        elif key == "processos":
            with ui.row().classes("w-full flex-nowrap overflow-auto gap-4"):
                for stage in ["Triagem", "Teste técnico", "Entrevista RH", "Entrevista gestor", "Proposta"]:
                    with ui.column().classes("tm-kanban gap-3"):
                        ui.label(stage).classes("font-bold")
                        ui.label("Candidatos da etapa").classes("tm-muted text-sm")
                        with ui.card().classes("tm-card w-full").props("flat"):
                            ui.label("Registro de demonstração").classes("font-medium")
                            ui.label("Compatibilidade 78%" ).classes("tm-muted text-xs")
        elif key == "relatorios":
            with ui.element("div").classes("tm-grid w-full"):
                card("Taxa de aprovação", "18,4%", "trending_up", "green", "Últimos 90 dias")
                card("Tempo médio", "24 dias", "schedule", "orange", "Até a contratação")
                card("Custo por contratação", "R$ 1.240", "payments", "blue", "Por posição")
                card("Retenção", "91%", "verified", "indigo", "Após 6 meses")
            ui.echart({"tooltip":{},"legend":{"data":["Candidaturas"]},"xAxis":{"data":["Jan","Fev","Mar","Abr","Mai","Jun"]},"yAxis":{},"series":[{"name":"Candidaturas","type":"line","smooth":True,"data":[42,58,51,78,89,103],"areaStyle":{},"lineStyle":{"color":"#2563EB"}}]}).classes("tm-card w-full h-96")
        elif key == "mensagens":
            with ui.card().classes("tm-card w-full min-h-96"):
                ui.label("RH Metroform").classes("font-bold")
                ui.chat_message("Olá! Sua entrevista está confirmada para a próxima semana.", name="Recrutamento", sent=False)
                ui.chat_message("Obrigado! Estarei presente.", name="Você", sent=True)
                field = ui.input("Digite uma mensagem").props("outlined").classes("w-full")
                ui.button("Enviar", on_click=lambda: (ui.notify("Mensagem enviada", type="positive"), field.set_value(""))).props("unelevated no-caps")
        elif key == "perfil":
            with ui.card().classes("tm-card w-full"):
                with ui.row().classes("items-center gap-4"):
                    ui.avatar("RO", size="72px", color="blue-1", text_color="blue-8")
                    with ui.column().classes("gap-1"):
                        ui.label("Ricardo Oliveira").classes("font-bold text-lg")
                        ui.label("Assistente Administrativo · Administrativo").classes("tm-muted")
                ui.input("Nome completo", value="Ricardo Oliveira").props("outlined").classes("w-full")
                ui.input("Cargo atual", value="Assistente Administrativo").props("outlined").classes("w-full")
                ui.textarea("Resumo profissional", value="Profissional organizado e orientado a resultados.").props("outlined").classes("w-full")
                ui.button("Salvar alterações", on_click=lambda: ui.notify("Perfil atualizado", type="positive")).props("unelevated no-caps")
        elif key == "configuracoes":
            with ui.card().classes("tm-card w-full"):
                ui.label("Preferências e segurança").classes("text-lg font-bold")
                ui.switch("Notificações por e-mail", value=True)
                ui.switch("Notificações no sistema", value=True)
                ui.select(["Português (Brasil)", "English"], value="Português (Brasil)", label="Idioma").props("outlined")
                ui.button("Salvar configurações", on_click=lambda: ui.notify("Configurações salvas", type="positive")).props("unelevated no-caps")
        else:
            with ui.card().classes("tm-card w-full"):
                ui.input(f"Pesquisar em {title}").props("outlined dense prepend-icon=search").classes("w-full")
                for i in range(1, 6):
                    with ui.row().classes("w-full justify-between items-center py-3 border-b border-slate-100"):
                        ui.label(f"{title} — registro {item_id or i}").classes("font-medium")
                        status_chip("Ativo", "success")
                        ui.button("Ver detalhes", on_click=lambda: ui.notify("Detalhes carregados")).props("flat no-caps")
    shell(role.value, title, "Dados atualizados e ações disponíveis", content)


ui.page("/admin/dashboard")(admin_dashboard)
ui.page("/admin/vagas")(lambda: jobs_page(PerfilUsuario.ADMIN))
ui.page("/funcionario/vagas")(lambda: jobs_page(PerfilUsuario.FUNCIONARIO))
ui.page("/funcionario/candidaturas")(applications_page)
ui.page("/admin/candidatos")(candidates_page)
ui.page("/admin/vagas/{job_id}")(lambda job_id: job_detail(PerfilUsuario.ADMIN, int(job_id)))
ui.page("/funcionario/vagas/{job_id}")(lambda job_id: job_detail(PerfilUsuario.FUNCIONARIO, int(job_id)))


def register(path: str, role: PerfilUsuario, key: str) -> None:
    def handler() -> None:
        generic_page(role, key)
    ui.page(path)(handler)


for path, key in [("/admin/vagas/nova", "nova vaga"), ("/admin/processos", "processos"), ("/admin/questionarios", "questionarios"), ("/admin/questionarios/novo", "novo questionário"), ("/admin/relatorios", "relatorios"), ("/admin/usuarios", "usuarios"), ("/admin/usuarios/novo", "novo usuário"), ("/admin/configuracoes", "configuracoes")]: register(path, PerfilUsuario.ADMIN, key)
for path, key in [("/funcionario/inicio", "inicio"), ("/funcionario/perfil", "perfil"), ("/funcionario/tarefas", "tarefas"), ("/funcionario/testes", "testes"), ("/funcionario/entrevistas", "entrevistas"), ("/funcionario/mensagens", "mensagens"), ("/funcionario/notificacoes", "notificacoes"), ("/funcionario/configuracoes", "configuracoes")]: register(path, PerfilUsuario.FUNCIONARIO, key)


def register_detail(path: str, role: PerfilUsuario, key: str) -> None:
    def handler(id: str) -> None:
        generic_page(role, key, int(id))
    ui.page(path)(handler)


for path, key in [("/admin/vagas/{id}/editar", "editar vaga"), ("/admin/candidatos/{id}", "candidatos"), ("/admin/processos/{id}", "processos"), ("/admin/questionarios/{id}", "questionarios"), ("/admin/questionarios/{id}/editar", "editar questionário"), ("/admin/usuarios/{id}", "usuarios")]: register_detail(path, PerfilUsuario.ADMIN, key)
for path, key in [("/funcionario/candidaturas/{id}", "candidaturas"), ("/funcionario/tarefas/{id}", "tarefas"), ("/funcionario/testes/{id}", "testes"), ("/funcionario/testes/{id}/resultado", "resultado do teste"), ("/funcionario/entrevistas/{id}", "entrevistas"), ("/funcionario/mensagens/{id}", "mensagens")]: register_detail(path, PerfilUsuario.FUNCIONARIO, key)
