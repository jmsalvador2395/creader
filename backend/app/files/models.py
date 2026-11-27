import uuid
import enum
from datetime import datetime
from typing import Optional

from sqlalchemy import ForeignKey, String, UniqueConstraint, func
from sqlalchemy.orm import Mapped, mapped_column

from app.core.db.base import Base

### ENUMS ###

class SourceKind(str, enum.Enum):
    LOCAL = "local"
    SSHFS = "sshfs"
    NFS = "nfs"
    SMB = "smb"

class SourceMemberRole(str, enum.Enum):
    OWNER = "owner"
    VIEWER = "viewer"

### TABLE DEFINITIONS ###

class Source(Base):
    __tablename__ = "source"

    source_id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    name: Mapped[str]
    kind: Mapped[SourceKind]
    root_path: Mapped[str]
    date_created: Mapped[datetime] = mapped_column(server_default=func.now())

class SourceMember(Base):
    __tablename__ = "source_member"
    source_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("source.source_id", ondelete="CASCADE", onupdate="CASCADE"), 
        primary_key=True
    )
    user_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("user.id", ondelete="CASCADE", onupdate="CASCADE"),
        primary_key=True
    )
    role: Mapped[SourceMemberRole]


class LocalSource(Base):
    __tablename__ = "local_source"

    source_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("source.source_id", ondelete="CASCADE", onupdate="CASCADE"),
        primary_key=True
    )

class SshfsSource(Base):
    __tablename__ = "sshfs_source"

    source_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("source.source_id", ondelete="CASCADE", onupdate="CASCADE"),
        primary_key=True
    )
    host: Mapped[str]
    port: Mapped[int] = mapped_column(default=22)
    username: Mapped[str]
    encrypted_password: Mapped[str]

class NfsSource(Base):
    __tablename__ = "nfs_source"

    source_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("source.source_id", ondelete="CASCADE", onupdate="CASCADE"),
        primary_key=True
    )
    host: Mapped[str]
    export_path: Mapped[str]
    mount_options: Mapped[Optional[str]]

class SmbSource(Base):
    __tablename__ = "smb_source"

    source_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("source.source_id", ondelete="CASCADE", onupdate="CASCADE"),
        primary_key=True
    )
    host: Mapped[str]
    port: Mapped[Optional[int]]
    share_name: Mapped[str]
    username: Mapped[str]
    domain: Mapped[Optional[str]]

class File(Base):
    __tablename__ = "file"
    __table_args__ = (UniqueConstraint("source_id", "path"),)

    # storage-level metadata
    file_id: Mapped[uuid.UUID] = mapped_column(
        primary_key=True, 
        default=uuid.uuid4
    )
    source_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("source.source_id", ondelete="CASCADE", onupdate="CASCADE")
    )
    path: Mapped[str]
    date_created: Mapped[datetime]
    date_modified: Mapped[datetime]
    size: Mapped[int]

    # db-level metadata
    date_added: Mapped[datetime] = mapped_column(server_default=func.now())
    date_deleted: Mapped[Optional[datetime]]
    missing_since: Mapped[bool] = mapped_column(default=False)