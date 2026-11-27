from sqlalchemy import Integer, String, ForeignKey, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class Subject(Base):
    __tablename__ = "subjects"

    subject_id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True
    )

    name: Mapped[str] = mapped_column(
        String(150),
        nullable=False
    )

    standard_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("standards.standard_id"),
        nullable=False
    )

    __table_args__ = (
        UniqueConstraint(
            "name",
            "standard_id",
            name="uq_subject_name_standard"
        ),
    )