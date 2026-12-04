import uuid
from datetime import datetime

from sqlalchemy import BigInteger, CheckConstraint, DateTime, ForeignKey, String
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.models.mixins import UUIDPrimaryKeyMixin


class EventEvidence(UUIDPrimaryKeyMixin, Base):
    """Metadata reference to evidence media stored on disk/object storage.
    Only the storage key and metadata live in PostgreSQL."""

    __tablename__ = "event_evidence"
    __table_args__ = (
        CheckConstraint(
            "evidence_type IN ('SNAPSHOT','VIDEO_CLIP','AUDIO_CLIP')",
            name="ck_evidence_type",
        ),
    )

    incident_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("security_incidents.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    evidence_type: Mapped[str] = mapped_column(String(20), nullable=False)
    storage_key: Mapped[str] = mapped_column(String(1000), nullable=False)
    file_size: Mapped[int | None] = mapped_column(BigInteger, nullable=True)
    captured_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False
    )

    incident: Mapped["SecurityIncident"] = relationship(
        back_populates="evidence"
    )
