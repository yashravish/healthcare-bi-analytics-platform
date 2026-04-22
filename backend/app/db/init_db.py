"""Create all tables from SQLAlchemy metadata.

This is a lightweight alternative to Alembic for the portfolio demo.
For a production codebase you would drive migrations with Alembic.
"""

from app.db.session import Base, engine
from app import models  # noqa: F401 - register metadata


def create_all() -> None:
    Base.metadata.create_all(bind=engine)


if __name__ == "__main__":
    create_all()
    print("Schema created.")
