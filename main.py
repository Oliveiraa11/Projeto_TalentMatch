import os
from pathlib import Path

from nicegui import app, ui

from app.core.config import get_settings
from app.database.base import Base
from app.database.session import engine
from app.pages import routes  # noqa: F401

settings = get_settings()
Base.metadata.create_all(engine)
app.add_static_files("/static", Path(__file__).parent / "app" / "static")
ui.add_head_html('<link rel="preconnect" href="https://fonts.googleapis.com"><link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap" rel="stylesheet"><link rel="stylesheet" href="/static/css/theme.css">')

port = int(os.getenv('PORT', '8080'))
ui.run(host='0.0.0.0', port=port, title=settings.app_name, storage_secret=settings.storage_secret, favicon="💼", reload=False)

