import uuid
from datetime import datetime

from sqlalchemy import Boolean, CheckConstraint, DateTime, ForeignKey, String, Text, func
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.models.mixins import TimestampMixin, UUIDPrimaryKeyMixin


class MonitoringControl(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """Current desired monitoring state for a scope.

    Scope is hierarchical: site-wide (camera_id & zone_id NULL),
    per-camera, or per-zone. ``is_monitoring_paused=True`` means
    intrusion alerting is paused while recording/health checks continue.
    At most one active control row per scope is expected; the service
    layer enforces this (scope columns are indexed for lookup).
    """

    __tablename__ = "monitoring_controls"

    site_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("sites.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    camera_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("cameras.id", ondelete="CASCADE"),
        nullable=True,
        index=True,
    )
    zone_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("zones.id", ondelete="CASCADE"),
        nullable=True,
        index=True,
    )
    is_monitoring_paused: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    pause_reason: Mapped[str | None] = mapped_column(String(500), nullable=True)
    paused_by: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
    )
    resume_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )

    site: Mapped["Site"] = relationship()
    camera: Mapped["Camera | None"] = relationship()
    zone: Mapped["Zone | None"] = relationship()
    paused_by_user: Mapped["User | None"] = relationship(foreign_keys=[paused_by])
    logs: Mapped[list["MonitoringControlLog"]] = relationship(
        back_populates="control", cascade="all, delete-orphan"
    )
    commands: Mapped[list["MonitoringCommand"]] = relationship(
        back_populates="control"
    )


class MonitoringControlLog(UUIDPrimaryKeyMixin, Base):
    """Append-only audit trail of every monitoring control change."""

    __tablename__ = "monitoring_control_logs"

    control_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("monitoring_controls.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    action: Mapped[str] = mapped_column(String(20), nullable=False)
    actor_user_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
    )
    reason: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    control: Mapped["MonitoringControl"] = relationship(back_populates="logs")
    actor: Mapped["User | None"] = relationship(foreign_keys=[actor_user_id])


class MonitoringCommand(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """Outbound command queued for an edge device.

    Commands stay PENDING until the device acknowledges them; an
    offline device receives pending commands on reconnect. A command is
    only considered applied after ``acknowledged_at`` is set.
    """

    __tablename__ = "monitoring_commands"
    __table_args__ = (
        CheckConstraint(
            "command_type IN ('APPLY_CONTROL','CLEAR_CONTROL','SYNC_STATE','RESTART_AGENT')",
            name="ck_commands_type",
        ),
        CheckConstraint(
            "status IN ('PENDING','DELIVERED','APPLIED','FAILED','EXPIRED')",
            name="ck_commands_status",
        ),
    )

    control_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("monitoring_controls.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    edge_device_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("edge_devices.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    command_type: Mapped[str] = mapped_column(String(30), nullable=False)
    payload: Mapped[dict] = mapped_column(JSONB, nullable=False, default=dict)
    status: Mapped[str] = mapped_column(String(20), default="PENDING", nullable=False, index=True)
    issued_by: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
    )
    delivered_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    acknowledged_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )

    control: Mapped["MonitoringControl"] = relationship(back_populates="commands")
    edge_device: Mapped["EdgeDevice"] = relationship()
    issuer: Mapped["User | None"] = relationship(foreign_keys=[issued_by])
