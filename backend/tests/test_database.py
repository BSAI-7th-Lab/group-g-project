"""Database configuration, session management, and initialization tests."""

import os
import tempfile
import unittest

from sqlalchemy import inspect, text
from sqlalchemy.orm import sessionmaker

from app.core.config import Settings, get_settings
from app.core.database import (
    Base,
    SessionLocal,
    _build_engine,
    check_db_connection,
    get_db,
    init_db,
)


class DatabaseConfigurationTests(unittest.TestCase):
    """Verify environment-based DB config, sessions, and SQLite initialization."""

    def test_settings_defaults_include_database_config(self) -> None:
        settings = get_settings()
        self.assertTrue(settings.DATABASE_URL.startswith("sqlite:///"))
        self.assertIsInstance(settings.DATABASE_ECHO, bool)
        self.assertIsInstance(settings.AUTO_CREATE_TABLES, bool)

        custom = Settings(DATABASE_URL="sqlite:///:memory:", DATABASE_ECHO=True)
        self.assertEqual(custom.DATABASE_URL, "sqlite:///:memory:")
        self.assertTrue(custom.DATABASE_ECHO)

        env_path = os.path.join(
            os.path.dirname(os.path.dirname(__file__)), ".env.example"
        )
        from_example = Settings(_env_file=env_path)
        self.assertIn("http://localhost:5173", from_example.CORS_ORIGINS)
        self.assertIn("http://localhost:3000", from_example.CORS_ORIGINS)

    def test_sqlite_engine_enables_foreign_keys_and_creates_all_tables(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = os.path.join(tmpdir, "test_init.db")
            test_engine = _build_engine(f"sqlite:///{db_path}", echo=False)
            try:
                self.assertTrue(check_db_connection(test_engine))
                init_db(test_engine)
                with test_engine.connect() as conn:
                    fk_state = conn.execute(text("PRAGMA foreign_keys")).scalar_one()
                self.assertEqual(fk_state, 1)

                table_names = set(inspect(test_engine).get_table_names())
                self.assertTrue(
                    {
                        "floors",
                        "classrooms",
                        "teachers",
                        "courses",
                        "student_batches",
                        "regular_timetables",
                        "makeup_bookings",
                    }.issubset(table_names)
                )
            finally:
                test_engine.dispose()

    def test_get_db_yields_and_closes_session(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = os.path.join(tmpdir, "test_session.db")
            test_engine = _build_engine(f"sqlite:///{db_path}", echo=False)
            TestSession = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)

            import app.core.database as db_module

            original_session_local = db_module.SessionLocal
            db_module.SessionLocal = TestSession
            try:
                gen = get_db()
                session = next(gen)
                try:
                    self.assertIsInstance(session, type(TestSession()))
                    result = session.execute(text("SELECT 1")).scalar_one()
                    self.assertEqual(result, 1)
                finally:
                    gen.close()
            finally:
                db_module.SessionLocal = original_session_local
                test_engine.dispose()
                self.assertIsNotNone(Base.metadata)
                self.assertIsNotNone(SessionLocal)


if __name__ == "__main__":
    unittest.main()
