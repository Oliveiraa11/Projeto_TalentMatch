from sqlalchemy import func, select
from app.database.seed import seed
from app.database.session import SessionLocal
from app.models import Candidatura, Usuario, Vaga

def test_seed_is_idempotent(database):
    seed(); seed()
    with SessionLocal() as db:
        assert db.scalar(select(func.count()).select_from(Usuario).where(Usuario.email=="admin@metroform.com")) == 1
        assert db.scalar(select(func.count()).select_from(Vaga)) == 8
        assert db.scalar(select(func.count()).select_from(Candidatura)) >= 17

