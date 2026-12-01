from datetime import datetime

from sqlalchemy import (
    BigInteger,
    CheckConstraint,
    DateTime,
    ForeignKey,
    ForeignKeyConstraint,
    Index,
    String,
    Text,
    UniqueConstraint,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column

from backend.app.database import Base


# Repository class to store information about the repositories
class Repository(Base):
    __tablename__ = "repositories"
    
    id: Mapped[int] = mapped_column(primary_key=True)
    source_identifier: Mapped[str] = mapped_column(Text, unique=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
    )
    
# Revision class to store revision ID, hash, etc.
class Revision(Base):
    __tablename__ = "revisions"
    __table_args__ = (
        UniqueConstraint(
            "repository_id", "commit_sha", name="uq_revisions_repository_commit"
        ),
        CheckConstraint(
            "status IN ('pending', 'indexing', 'ready', 'failed')",
            name="check_revision_status",
        ),
    )
    
    id: Mapped[int] = mapped_column(primary_key=True)
    repository_id: Mapped[int] = mapped_column(ForeignKey("repositories.id"))
    commit_sha: Mapped[str] = mapped_column(String(64))
    status: Mapped[str] = mapped_column(String(16), server_default="pending")
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
    )
    indexed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    
# File class to store all indexed files and paths
class IndexedFile(Base):
    __tablename__ = "indexed_files"
    __table_args__ = (
        UniqueConstraint(
            "revision_id",
            "relative_path",
            name="uq_indexed_files_revision_path",
        ),
        CheckConstraint(
            "size_bytes >= 0",
            name="ck_indexed_files_size_nonnegative",
        ),
    )
    
    id: Mapped[int] = mapped_column(primary_key=True)
    revision_id: Mapped[str] = mapped_column(ForeignKey("revisions.id"))
    relative_path: Mapped[str] = mapped_column(Text)
    language: Mapped[str] = mapped_column(String(32))
    content_hash: Mapped[str] = mapped_column(String(64))
    size_bytes: Mapped[int] = mapped_column(BigInteger)
    
# Symbols class to store symbol data
class Symbol(Base):
    __tablename__ = "symbols"
    __table_args__ = (
        UniqueConstraint("file_id", "id", name="uq_symbols_file_id_id"),
        CheckConstraint(
            "start_line >= 1 AND end_line >= start_line",
            name="ck_symbols_line_range",
        ),
        Index("ix_symbols_file_start_line", "file_id", "start_line"),
    )
    
    id: Mapped[int] = mapped_column(primary_key=True)
    file_id: Mapped[int] = mapped_column(ForeignKey("indexed_files.id"))
    name: Mapped[str] = mapped_column(Text)
    qualified_name: Mapped[str] = mapped_column(Text)
    kind: Mapped[str] = mapped_column(String(32))
    start_line: Mapped[int] = mapped_column()
    end_line: Mapped[int] = mapped_column()
    source_code: Mapped[str] = mapped_column(Text)
    
# Chunk class to store different code chunks
class Chunk(Base):
    __tablename__ = "chunks"
    __table_args__ = (
        ForeignKeyConstraint(
            ["file_id", "symbol_id"],
            ["symbols.file_id", "symbols.id"],
            name="fk_chunks_symbol_in_file",
        ),
        CheckConstraint(
            "start_line >= 1 AND end_line >= start_line",
            "ck_chunks_line_range",
        ),
        Index("ix_chunks_file_start_line", "file_id", "start_line"),
    )
    
    id: Mapped[int] = mapped_column(primary_key=True)
    file_id: Mapped[int] = mapped_column(ForeignKey("indexed_files.id"))
    symbol_id: Mapped[int | None] = mapped_column()
    start_line: Mapped[int] = mapped_column()
    end_line: Mapped[int] = mapped_column()
    text: Mapped[str] = mapped_column(Text)
    content_hash: Mapped[str] = mapped_column(String(64))