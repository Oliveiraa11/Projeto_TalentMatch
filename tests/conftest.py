import os
os.environ["DATABASE_URL"] = "sqlite:///./test_talentmatch.db"

import pytest
from app.database.base import Base
from app.database.session import SessionLocal, engine

@pytest.fixture(autouse=True)
def database():
    Base.metadata.drop_all(engine); Base.metadata.create_all(engine)
    with SessionLocal() as db: yield db
    Base.metadata.drop_all(engine)

