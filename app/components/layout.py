from collections.abc import Callable

from nicegui import app, ui

ADMIN_MENU = [("dashboard", "Dashboard", "/admin/dashboard"), ("work", "Vagas", "/admin/vagas"), ("groups", "Candidatos", "/admin/candidatos"), ("view_kanban", "Processos Seletivos", "/admin/processos"), ("quiz", "Questionários", "/admin/questionarios"), ("analytics", "Relatórios", "/admin/relatorios"), ("manage_accounts", "Usuários", "/admin/usuarios"), ("settings", "Configurações", "/admin/configuracoes")]
EMPLOYEE_MENU = [("home", "Início", "/funcionario/inicio"), ("person", "Meu Perfil", "/funcionario/perfil"), ("work", "Vagas", "/funcionario/vagas"), ("assignment", "Minhas Candidaturas", "/funcionario/candidaturas"), ("task", "Tarefas", "/funcionario/tarefas"), ("quiz", "Testes", "/funcionario/testes"), ("event", "Entrevistas", "/funcionario/entrevistas"), ("chat", "Mensagens", "/funcionario/mensagens"), ("notifications", "Notificações", "/funcionario/notificacoes"), ("settings", "Configurações", "/funcionario/configuracoes")]


def logout() -> None:
    app.storage.user.clear(); ui.navigate.to("/login")


def shell(role: str, title: str, subtitle: str, content: Callable[[], None]) -> None:
    menu = ADMIN_MENU if role == "ADMIN" else EMPLOYEE_MENU
    with ui.header().classes("bg-white text-slate-900 border-b border-slate-200 h-16 sticky top-0 z-20"):
        ui.button(icon="menu", on_click=lambda: drawer.toggle()).props("flat round").classes("lg:hidden")
        ui.label("TalentMatch").classes("tm-brand")
        ui.space(); ui.button(icon="notifications").props("flat round color=grey-7")
        ui.avatar((app.storage.user.get("name") or "U")[0], color="blue-1", text_color="blue-8")
    with ui.left_drawer(value=True).classes("tm-sidebar") as drawer:
        with ui.column().classes("w-full p-3 gap-1"):
            ui.label("METROFORM").classes("text-xs font-bold text-slate-400 px-3 py-3")
            for icon, label, path in menu:
                ui.button(label, icon=icon, on_click=lambda p=path: ui.navigate.to(p)).props("flat align=left no-caps").classes("w-full text-slate-600 hover:text-slate-900 justify-start")
            ui.separator().classes("my-3"); ui.button("Sair", icon="logout", on_click=logout).props("flat align=left no-caps color=red").classes("w-full justify-start")
    with ui.column().classes("tm-main gap-6"):
        with ui.row().classes("w-full items-start justify-between gap-4 flex-wrap"):
            with ui.column().classes("gap-1"): ui.label(title).classes("tm-title"); ui.label(subtitle).classes("tm-muted")
        content()


def page_header(title: str, subtitle: str, badge: str | None = None, actions: Callable[[], None] | None = None) -> None:
    with ui.row().classes("w-full items-start justify-between gap-4 flex-wrap"):
        with ui.column().classes("gap-1"):
            if badge: ui.label(badge).classes("tm-badge")
            ui.label(title).classes("tm-title")
            ui.label(subtitle).classes("tm-muted")
        if actions: actions()


def card(title: str, value: str, icon: str, color: str = "blue", description: str | None = None) -> None:
    colors = {"blue": "linear-gradient(135deg,#2563EB,#3B82F6)", "indigo": "linear-gradient(135deg,#4338CA,#6366F1)", "green": "linear-gradient(135deg,#15803D,#22C55E)", "orange": "linear-gradient(135deg,#C2410C,#F59E0B)"}
    with ui.card().classes("tm-card tm-metric"):
        with ui.row().classes("w-full justify-between items-start"):
            with ui.column().classes("gap-2"):
                ui.label(title).classes("tm-muted text-sm")
                ui.label(value).classes("tm-kpi")
                if description: ui.label(description).classes("tm-muted text-sm")
            with ui.element("div").classes("tm-stat-icon").style(f"background:{colors.get(color, colors['blue'])}"):
                ui.icon(icon, color="white").classes("text-2xl")


def status_chip(text: str, tone: str = "primary") -> None:
    classes = {"primary": "tm-badge", "success": "tm-badge-success", "warning": "tm-badge-warning", "danger": "tm-badge-danger", "neutral": "tm-badge-neutral"}
    ui.label(text).classes(classes.get(tone, "tm-badge"))


def empty_state(title: str, text: str) -> None:
    with ui.card().classes("tm-card w-full items-center py-12 gap-2"):
        ui.icon("inbox", color="blue-3").classes("text-5xl")
        ui.label(title).classes("text-lg font-bold")
        ui.label(text).classes("tm-muted")

