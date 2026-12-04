import uuid
from datetime import datetime

from sqlalchemy import CheckConstraint, DateTime, ForeignKey, String
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.models.mixins import TimestampMixin, UUIDPrimaryKeyMixin


class EdgeDevice(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "edge_devices"
    __table_args__ = (
        CheckConstraint(
            "status IN ('ONLINE','OFFLINE','DEGRADED','UNKNOWN')",
            name="ck_edge_devices_status",
        ),
    )

    site_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("sites.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    device_name: Mapped[str] = mapped_column(String(150), nullable=False)
    device_identifier: Mapped[str] = mapped_column(
        String(150), unique=True, nullable=False, index=True
    )
    status: Mapped[str] = mapped_column(String(20), default="UNKNOWN", nullable=False)
    last_heartbeat_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    software_version: Mapped[str | None] = mapped_column(String(50), nullable=True)

    site: Mapped["Site"] = relationship(back_populates="edge_devices")
    cameras: Mapped[list["Camera"]] = relationship(back_populates="edge_device")
