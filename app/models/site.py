import enum
import uuid

from sqlalchemy import Boolean, CheckConstraint, ForeignKey, String
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.models.mixins import TimestampMixin, UUIDPrimaryKeyMixin


class SiteRole(str, enum.Enum):
    OWNER = "OWNER"
    ADMIN = "ADMIN"
    OPERATOR = "OPERATOR"
    VIEWER = "VIEWER"


class User(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "users"

    full_name: Mapped[str] = mapped_column(String(150), nullable=False)
    email: Mapped[str] = mapped_column(String(255), unique=True, nullable=False, index=True)
    hashed_password: Mapped[str] = mapped_column(String(255), nullable=False)
    phone_number: Mapped[str | None] = mapped_column(String(30), nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    is_verified: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    created_sites: Mapped[list["Site"]] = relationship(
        back_populates="created_by_user",
        foreign_keys="Site.created_by",
    )
    site_memberships: Mapped[list["SiteMembership"]] = relationship(
        back_populates="user",
        cascade="all, delete-orphan",
        foreign_keys="SiteMembership.user_id",
    )


class Site(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "sites"
    __table_args__ = (
        CheckConstraint(
            "site_type IN ('FISH_POND','AGRICULTURAL_FARM','WAREHOUSE','FACTORY','OTHER')",
            name="ck_sites_site_type",
        ),
    )

    name: Mapped[str] = mapped_column(String(150), nullable=False)
    description: Mapped[str | None] = mapped_column(String(1000), nullable=True)
    address: Mapped[str | None] = mapped_column(String(500), nullable=True)
    site_type: Mapped[str] = mapped_column(String(50), default="OTHER", nullable=False)
    created_by: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="RESTRICT"),
        nullable=False,
        index=True,
    )
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    created_by_user: Mapped["User"] = relationship(
        back_populates="created_sites", foreign_keys=[created_by]
    )
    memberships: Mapped[list["SiteMembership"]] = relationship(
        back_populates="site", cascade="all, delete-orphan"
    )
    cameras: Mapped[list["Camera"]] = relationship(back_populates="site")
    edge_devices: Mapped[list["EdgeDevice"]] = relationship(back_populates="site")
    incidents: Mapped[list["SecurityIncident"]] = relationship(back_populates="site")


class SiteMembership(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "site_memberships"
    __table_args__ = (
        CheckConstraint(
            "role IN ('OWNER','ADMIN','OPERATOR','VIEWER')",
            name="ck_site_memberships_role",
        ),
        CheckConstraint(
            "granted_by IS NULL OR granted_by <> user_id",
            name="ck_site_memberships_not_self_grant",
        ),
    )

    site_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("sites.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    role: Mapped[str] = mapped_column(String(20), default=SiteRole.VIEWER.value, nullable=False)
    granted_by: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
    )

    site: Mapped["Site"] = relationship(back_populates="memberships")
    user: Mapped["User"] = relationship(
        back_populates="site_memberships", foreign_keys=[user_id]
    )
    granter: Mapped["User | None"] = relationship(foreign_keys=[granted_by])
