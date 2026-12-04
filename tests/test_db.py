import uuid

import pytest
from sqlalchemy import inspect, text

import app.models  # noqa: F401  (register all models)
from app.db.base import Base
from app.db.session import SessionLocal, engine
from app.models import Site, SiteMembership, SiteRole, User

EXPECTED_TABLES = {
    "users",
    "sites",
    "site_memberships",
    "edge_devices",
    "cameras",
    "zones",
    "security_incidents",
    "security_detections",
    "event_evidence",
    "notifications",
    "monitoring_controls",
    "monitoring_control_logs",
    "monitoring_commands",
}


@pytest.fixture(scope="module")
def db_session():
    session = SessionLocal()
    try:
        yield session
    finally:
        session.rollback()
        session.close()


def test_database_connection():
    with engine.connect() as conn:
        assert conn.execute(text("SELECT 1")).scalar() == 1


def test_all_models_registered():
    assert EXPECTED_TABLES.issubset(set(Base.metadata.tables.keys()))


def test_foreign_key_relationships_defined():
    insp = inspect(engine)
    site_fks = {fk["referred_table"] for fk in insp.get_foreign_keys("site_memberships")}
    assert {"sites", "users"} <= site_fks
    cam_fks = {fk["referred_table"] for fk in insp.get_foreign_keys("cameras")}
    assert {"sites", "edge_devices"} <= cam_fks
    zone_fks = {fk["referred_table"] for fk in insp.get_foreign_keys("zones")}
    assert "cameras" in zone_fks
    inc_fks = {fk["referred_table"] for fk in insp.get_foreign_keys("security_incidents")}
    assert {"sites", "cameras", "zones"} <= inc_fks


def test_orm_roundtrip(db_session):
    user = User(
        id=uuid.uuid4(),
        full_name="Test User",
        email=f"test-{uuid.uuid4().hex[:8]}@example.com",
        hashed_password="not-a-real-hash",
    )
    site = Site(
        id=uuid.uuid4(), name="Test Site", created_by=user.id, site_type="WAREHOUSE"
    )
    db_session.add_all([user, site])
    db_session.flush()
    db_session.add(
        SiteMembership(site_id=site.id, user_id=user.id, role=SiteRole.OWNER.value)
    )
    db_session.commit()
    try:
        assert db_session.get(User, user.id) is not None
        assert db_session.get(Site, site.id).created_by == user.id
    finally:
        for obj in db_session.query(SiteMembership).filter_by(site_id=site.id):
            db_session.delete(obj)
        db_session.delete(site)
        db_session.delete(user)
        db_session.commit()


def test_health_endpoints():
    from fastapi.testclient import TestClient

    from app.main import app

    client = TestClient(app)
    assert client.get("/health").json() == {"status": "ok"}
    resp = client.get("/health/database")
    assert resp.status_code == 200
    assert resp.json()["status"] == "healthy"
