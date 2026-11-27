from sqlalchemy import BigInteger, Integer, ForeignKey, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column
from pgvector.sqlalchemy import Vector

from app.db.base import Base


class FileEmbedding(Base):
    __tablename__ = "file_embeddings"

    id: Mapped[int] = mapped_column(
        BigInteger,
        primary_key=True
    )

    file_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("files.file_id", ondelete="CASCADE"),
        nullable=False
    )

    chunk_index: Mapped[int] = mapped_column(
        Integer,
        nullable=False
    )

    chunk_text: Mapped[str] = mapped_column(
        Text,
        nullable=False
    )

    embedding: Mapped[list[float]] = mapped_column(
        Vector(768)
    )

    __table_args__ = (
        UniqueConstraint(
            "file_id",
            "chunk_index",
            name="uq_file_chunk"
        ),
    )