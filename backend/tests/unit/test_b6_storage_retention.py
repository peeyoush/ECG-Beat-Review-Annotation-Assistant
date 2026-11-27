from __future__ import annotations

from datetime import datetime, timedelta, timezone
import zlib
from uuid import uuid4

from sqlalchemy import create_engine, event, select, func
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

from app.storage.database import Base
from app.storage import models  # noqa: F401
from app.storage.cleanup import cleanup_expired_records
from app.storage.models import BeatModel, RecordModel


def _session_factory():
    engine = create_engine(
        "sqlite+pysqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )

    @event.listens_for(engine, "connect")
    def _enable_sqlite_foreign_keys(dbapi_connection, _connection_record):
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()

    Base.metadata.create_all(engine)
    return engine, sessionmaker(bind=engine, expire_on_commit=False, class_=Session)


def _record(record_id, *, expires_at, signal_bytes=b"demo-signal-payload"):
    now = datetime.now(timezone.utc)
    return RecordModel(
        id=record_id,
        display_name="retention-test",
        created_at=now - timedelta(minutes=5),
        expires_at=expires_at,
        source_format="csv",
        original_sampling_rate_hz=360.0,
        resampled=False,
        duration_sec=1.0,
        n_samples=361,
        lead_used="MLII",
        lead_validated=True,
        y_unit="input units",
        signal_blob=zlib.compress(signal_bytes),
        warnings=[],
        model_version="stub-v1",
        model_is_stub=True,
        model_calibrated=False,
        mean_heart_rate_bpm=72.0,
        min_heart_rate_bpm=70.0,
        max_heart_rate_bpm=74.0,
    )


def _beat(record_id):
    return BeatModel(
        record_id=record_id,
        beat_id=0,
        sample_index=180,
        time_sec=0.5,
        scored=True,
        model_label="N",
        probabilities={"N": 0.7, "S": 0.1, "V": 0.1, "F": 0.02, "Q": 0.08},
        confidence=0.7,
        low_confidence=None,
        support_level="supported",
        final_label="N",
        label_source="model",
        reviewed=False,
        pre_rr_sec=None,
        post_rr_sec=None,
        qc_flags=[],
    )


def test_expired_record_cleanup_removes_record_and_dependent_beats():
    engine, factory = _session_factory()
    now = datetime.now(timezone.utc)
    expired_id = uuid4()
    active_id = uuid4()

    with factory() as session:
        expired = _record(expired_id, expires_at=now - timedelta(seconds=1))
        active = _record(active_id, expires_at=now + timedelta(hours=1))
        expired.beats.append(_beat(expired_id))
        active.beats.append(_beat(active_id))
        session.add_all([expired, active])
        session.commit()

        removed = cleanup_expired_records(session, now=now)
        assert removed == 1
        assert session.get(RecordModel, expired_id) is None
        assert session.get(RecordModel, active_id) is not None
        remaining_beats = session.scalar(select(func.count()).select_from(BeatModel))
        assert remaining_beats == 1

    engine.dispose()


def test_cleanup_is_idempotent_when_no_records_are_expired():
    engine, factory = _session_factory()
    now = datetime.now(timezone.utc)

    with factory() as session:
        session.add(_record(uuid4(), expires_at=now + timedelta(hours=1)))
        session.commit()
        assert cleanup_expired_records(session, now=now) == 0
        assert cleanup_expired_records(session, now=now) == 0

    engine.dispose()


def test_signal_blob_is_compressed_and_round_trips():
    engine, factory = _session_factory()
    raw_signal = b"ECG-demonstration-waveform" * 20
    record_id = uuid4()

    with factory() as session:
        record = _record(record_id, expires_at=datetime.now(timezone.utc) + timedelta(hours=1), signal_bytes=raw_signal)
        session.add(record)
        session.commit()
        stored = session.get(RecordModel, record_id)
        assert stored is not None
        assert isinstance(stored.signal_blob, bytes)
        assert stored.signal_blob != raw_signal
        assert zlib.decompress(stored.signal_blob) == raw_signal

    engine.dispose()
