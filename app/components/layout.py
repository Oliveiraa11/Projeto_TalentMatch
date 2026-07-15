from collections.abc import Callable

from nicegui import app, ui

ADMIN_MENU = [("dashboard", "Dashboard", "/admin/dashboard"), ("work", "Vagas", "/admin/vagas"), ("groups", "Candidatos", "/admin/candidatos"), ("view_kanban", "Processos Seletivos", "/admin/processos"), ("quiz", "Questionários", "/admin/questionarios"), ("analytics", "Relatórios", "/admin/relatorios"), ("manage_accounts", "Usuários", "/admin/usuarios"), ("settings", "Configurações", "/admin/configuracoes")]
EMPLOYEE_MENU = [("home", "Início", "/funcionario/inicio"), ("person", "Meu Perfil", "/funcionario/perfil"), ("work", "Vagas", "/funcionario/vagas"), ("assignment", "Minhas Candidaturas", "/funcionario/candidaturas"), ("task", "Tarefas", "/funcionario/tarefas"), ("quiz", "Testes", "/funcionario/testes"), ("event", "Entrevistas", "/funcionario/entrevistas"), ("chat", "Mensagens", "/funcionario/mensagens"), ("notifications", "Notificações", "/funcionario/notificacoes"), ("settings", "Configurações", "/funcionario/configuracoes")]


def logout() -> None:
    app.storage.user.clear(); ui.navigate.to("/login")


def shell(role: str, title: str, subtitle: str, content: Callable[[], None]) -> None:
    menu = ADMIN_MENU if role == "ADMIN" else EMPLOYEE_MENU
    with ui.header().classes("bg-white text-slate-900 border-b border-slate-200 h-16"):
        ui.button(icon="menu", on_click=lambda: drawer.toggle()).props("flat round").classes("lg:hidden")
        ui.label("TalentMatch").classes("tm-brand")
        ui.space(); ui.button(icon="notifications").props("flat round color=grey-7")
        ui.avatar((app.storage.user.get("name") or "U")[0], color="blue-1", text_color="blue-8")
    with ui.left_drawer(value=True).classes("tm-sidebar") as drawer:
        with ui.column().classes("w-full p-3 gap-1"):
            ui.label("METROFORM").classes("text-xs font-bold text-slate-400 px-3 py-3")
            for icon, label, path in menu:
                ui.button(label, icon=icon, on_click=lambda p=path: ui.navigate.to(p)).props("flat align=left no-caps").classes("w-full text-slate-600")
            ui.separator().classes("my-3"); ui.button("Sair", icon="logout", on_click=logout).props("flat align=left no-caps color=red").classes("w-full")
    with ui.column().classes("tm-main gap-6"):
        with ui.row().classes("w-full items-end justify-between"):
            with ui.column().classes("gap-0"): ui.label(title).classes("tm-title"); ui.label(subtitle).classes("tm-muted")
        content()


def card(title: str, value: str, icon: str, color: str = "blue") -> None:
    with ui.card().classes("tm-card w-full"):
        with ui.row().classes("w-full justify-between items-center"):
            with ui.column().classes("gap-1"): ui.label(title).classes("tm-muted text-sm"); ui.label(value).classes("tm-kpi")
            ui.icon(icon, color=color).classes("text-3xl")


def empty_state(title: str, text: str) -> None:
    with ui.card().classes("tm-card w-full items-center py-12"): ui.icon("inbox", color="blue-3").classes("text-5xl"); ui.label(title).classes("text-lg font-bold"); ui.label(text).classes("tm-muted")

