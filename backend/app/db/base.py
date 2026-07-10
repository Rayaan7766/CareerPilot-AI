"""SQLAlchemy declarative base.

Kept in its own module (rather than alongside the engine/session in
`session.py`) so that `alembic/env.py` can import `Base.metadata` for
autogenerate support without also importing the engine — and, more
importantly, so every model module in `app/models/` can import `Base`
without risking a circular import back through `session.py`.
"""

from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    """Base class for all ORM models. Domain models (Milestone 2+) subclass
    this; nothing here yet, since Milestone 1 has no domain models."""
