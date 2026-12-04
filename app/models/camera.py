import uuid

from sqlalchemy import CheckConstraint, ForeignKey, String
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.models.mixins import TimestampMixin, UUIDPrimaryKeyMixin


class Camera(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "cameras"
    __table_args__ = (
        CheckConstraint(
            "camera_type IN ('USB','RTSP','IP')",
            name="ck_cameras_camera_type",
        ),
        CheckConstraint(
            "status IN ('ACTIVE','INACTIVE','OFFLINE','MAINTENANCE')",
            name="ck_cameras_status",
        ),
    )

    site_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("sites.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    edge_device_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("edge_devices.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    camera_name: Mapped[str] = mapped_column(String(150), nullable=False)
    camera_type: Mapped[str] = mapped_column(String(20), default="USB", nullable=False)
    # NOTE: stream_url may embed credentials (e.g. rtsp://user:pass@host).
    # It is intentionally excluded from API schemas; encrypt before
    # production use.
    stream_url: Mapped[str | None] = mapped_column(String(1000), nullable=True)
    status: Mapped[str] = mapped_column(String(20), default="ACTIVE", nullable=False)
    resolution: Mapped[str | None] = mapped_column(String(20), nullable=True)

    site: Mapped["Site"] = relationship(back_populates="cameras")
    edge_device: Mapped["EdgeDevice | None"] = relationship(
        back_populates="cameras", foreign_keys=[edge_device_id]
    )
    zones: Mapped[list["Zone"]] = relationship(
        back_populates="camera", cascade="all, delete-orphan"
    )
    incidents: Mapped[list["SecurityIncident"]] = relationship(back_populates="camera")
