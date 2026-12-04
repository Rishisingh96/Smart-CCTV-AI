import uuid

from sqlalchemy import Boolean, ForeignKey, String
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.models.mixins import TimestampMixin, UUIDPrimaryKeyMixin


class Zone(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """Restricted zone for a camera.

    ``coordinates`` stores the same shape as configs/zones.json:
        {"camera_id": ..., "zone_name": ..., "frame_width": ...,
         "frame_height": ..., "points": [{"x": 0-100, "y": 0-100}, ...]}
    so existing JSON zone configs remain compatible.
    """

    __tablename__ = "zones"

    camera_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("cameras.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    zone_name: Mapped[str] = mapped_column(String(150), nullable=False)
    coordinates: Mapped[dict] = mapped_column(JSONB, nullable=False)
    is_enabled: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    camera: Mapped["Camera"] = relationship(back_populates="zones")
    incidents: Mapped[list["SecurityIncident"]] = relationship(back_populates="zone")
