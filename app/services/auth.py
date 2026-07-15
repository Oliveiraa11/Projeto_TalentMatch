from datetime import UTC, datetime, timedelta

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.constants import StatusUsuario
from app.core.security import verify_password
from app.models import RegistroAcesso, Usuario


def authenticate(db: Session, email: str, password: str) -> Usuario | None:
    user = db.scalar(select(Usuario).where(Usuario.email == email.lower().strip()))
    now = datetime.now(UTC)
    if not user or user.status != StatusUsuario.ATIVO or (user.bloqueado_ate and user.bloqueado_ate > now):
        db.add(RegistroAcesso(usuario_id=user.id if user else None, evento="LOGIN", sucesso=False)); db.commit(); return None
    if not verify_password(password, user.senha_hash):
        user.tentativas_login += 1
        if user.tentativas_login >= 5: user.bloqueado_ate = now + timedelta(minutes=15); user.tentativas_login = 0
        db.add(RegistroAcesso(usuario_id=user.id, evento="LOGIN", sucesso=False)); db.commit(); return None
    user.tentativas_login = 0; user.bloqueado_ate = None; user.ultimo_login = now
    db.add(RegistroAcesso(usuario_id=user.id, evento="LOGIN", sucesso=True)); db.commit(); return user

