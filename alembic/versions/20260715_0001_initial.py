"""Initial complete schema."""
from alembic import op
from app.database.base import Base
import app.models  # noqa: F401

revision = "20260715_0001"
down_revision = None
branch_labels = None
depends_on = None

def upgrade(): Base.metadata.create_all(bind=op.get_bind())
def downgrade(): Base.metadata.drop_all(bind=op.get_bind())

