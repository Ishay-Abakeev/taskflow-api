from datetime import date

from sqlalchemy import ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


class User(Base):
    __tablename__ = "users"

    # Primary key & authentication fields
    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True)
    hashed_password: Mapped[str] = mapped_column(String(255))
    created_at: Mapped[date] = mapped_column(default=date.today)


class Application(Base):
    __tablename__ = "applications"

    # Primary key & core fields
    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    owner_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    company: Mapped[str] = mapped_column(String(120))
    role: Mapped[str] = mapped_column(String(120))
    work_mode: Mapped[str] = mapped_column(String(30), default="hybrid")
    status: Mapped[str] = mapped_column(String(30), default="applied", index=True)

    # Optional details
    job_url: Mapped[str | None] = mapped_column(String(500))
    applied_date: Mapped[date | None] = mapped_column()
    follow_up_date: Mapped[date | None] = mapped_column()
    notes: Mapped[str | None] = mapped_column(Text)

    # Timestamps
    created_at: Mapped[date] = mapped_column(default=date.today)
    updated_at: Mapped[date] = mapped_column(
        default=date.today, onupdate=date.today
    )