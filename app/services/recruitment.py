from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models import Candidatura, Vaga


def apply_to_job(db: Session, user_id: int, job: Vaga) -> Candidatura:
    application = Candidatura(usuario_id=user_id, vaga_id=job.id)
    db.add(application)
    try: db.commit()
    except IntegrityError as exc:
        db.rollback(); raise ValueError("Candidatura já realizada para esta vaga") from exc
    db.refresh(application); return application

