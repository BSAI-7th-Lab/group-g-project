"""Full HTTP end-to-end tests against a live Uvicorn server with SQLite persistence."""

import http.client
import json
import os
import socket
import subprocess
import sys
import tempfile
import time
import unittest
from typing import Any, Dict, Optional, Tuple


def _find_free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.bind(("127.0.0.1", 0))
        return int(sock.getsockname()[1])


class HTTPEndpointsIntegrationTests(unittest.TestCase):
    """Exercise all REST endpoints, validation, CORS, Swagger docs, and conflict rules over HTTP."""

    server_proc: subprocess.Popen[str]
    tmpdir: tempfile.TemporaryDirectory[str]
    port: int

    @classmethod
    def setUpClass(cls) -> None:
        cls.tmpdir = tempfile.TemporaryDirectory()
        db_path = os.path.join(cls.tmpdir.name, "http_e2e.db")
        cls.port = _find_free_port()

        env = os.environ.copy()
        env["DATABASE_URL"] = f"sqlite:///{db_path}"
        env["DATABASE_ECHO"] = "false"
        env["AUTO_CREATE_TABLES"] = "true"

        backend_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        cls.server_proc = subprocess.Popen(
            [
                sys.executable,
                "-m",
                "uvicorn",
                "app.main:app",
                "--host",
                "127.0.0.1",
                "--port",
                str(cls.port),
            ],
            cwd=backend_dir,
            env=env,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
        )

        deadline = time.monotonic() + 15.0
        while time.monotonic() < deadline:
            if cls.server_proc.poll() is not None:
                output = cls.server_proc.communicate()[0]
                raise RuntimeError(f"Uvicorn exited early: {output}")
            try:
                status_code, _, _ = cls._raw_request("GET", "/health")
                if status_code == 200:
                    return
            except Exception:
                time.sleep(0.2)

        cls.tearDownClass()
        raise RuntimeError("Timed out waiting for Uvicorn test server to start.")

    @classmethod
    def tearDownClass(cls) -> None:
        if getattr(cls, "server_proc", None) and cls.server_proc.poll() is None:
            cls.server_proc.terminate()
            try:
                cls.server_proc.communicate(timeout=5)
            except subprocess.TimeoutExpired:
                cls.server_proc.kill()
                cls.server_proc.communicate()
        if getattr(cls, "tmpdir", None):
            cls.tmpdir.cleanup()

    @classmethod
    def _raw_request(
        cls,
        method: str,
        path: str,
        body: Optional[Dict[str, Any]] = None,
        headers: Optional[Dict[str, str]] = None,
    ) -> Tuple[int, Dict[str, str], str]:
        req_headers = dict(headers or {})
        payload: Optional[bytes] = None
        if body is not None:
            payload = json.dumps(body).encode("utf-8")
            req_headers["Content-Type"] = "application/json"

        conn = http.client.HTTPConnection("127.0.0.1", cls.port, timeout=5)
        try:
            conn.request(method, path, body=payload, headers=req_headers)
            resp = conn.getresponse()
            raw = resp.read().decode("utf-8")
            resp_headers = {k.lower(): v for k, v in resp.getheaders()}
            return resp.status, resp_headers, raw
        finally:
            conn.close()

    def _json_request(
        self,
        method: str,
        path: str,
        body: Optional[Dict[str, Any]] = None,
    ) -> Tuple[int, Any]:
        status_code, _, raw = self._raw_request(method, path, body=body)
        return status_code, json.loads(raw) if raw else None

    def test_system_swagger_cors_and_not_found(self) -> None:
        code, root = self._json_request("GET", "/")
        self.assertEqual(code, 200)
        self.assertEqual(root["health_url"], "/health")

        code, health = self._json_request("GET", "/health")
        self.assertEqual(code, 200)
        self.assertEqual(health["database"], "connected")

        code, _, docs_html = self._raw_request("GET", "/docs")
        self.assertEqual(code, 200)
        self.assertIn("swagger-ui", docs_html.lower())

        code, openapi = self._json_request("GET", "/openapi.json")
        self.assertEqual(code, 200)
        self.assertEqual(len(openapi["paths"]), 18)

        code, resp_headers, _ = self._raw_request(
            "OPTIONS",
            "/health",
            headers={
                "Origin": "http://localhost:5173",
                "Access-Control-Request-Method": "GET",
            },
        )
        self.assertEqual(code, 200)
        self.assertEqual(
            resp_headers.get("access-control-allow-origin"), "http://localhost:5173"
        )

        code, missing = self._json_request("GET", "/api/v1/does-not-exist")
        self.assertEqual(code, 404)
        self.assertFalse(missing["success"])
        self.assertEqual(missing["error"]["code"], "HTTP_404")

    def test_full_crud_availability_booking_conflicts_and_cancellation(self) -> None:
        # 1. Floor & Classroom CRUD
        code, floor = self._json_request(
            "POST",
            "/api/v1/floors",
            {"floor_number": 4, "name": "4th Floor", "description": "Audit wing"},
        )
        self.assertEqual(code, 201)

        code, room_a = self._json_request(
            "POST",
            "/api/v1/classrooms",
            {
                "floor_id": floor["id"],
                "room_number": "401",
                "name": "Room 401",
                "capacity": 50,
            },
        )
        self.assertEqual(code, 201)

        code, room_b = self._json_request(
            "POST",
            "/api/v1/classrooms",
            {
                "floor_id": floor["id"],
                "room_number": "402",
                "name": "Room 402",
                "capacity": 45,
            },
        )
        self.assertEqual(code, 201)

        code, updated_room = self._json_request(
            "PATCH",
            f"/api/v1/classrooms/{room_b['id']}",
            {"capacity": 60},
        )
        self.assertEqual(code, 200)
        self.assertEqual(updated_room["capacity"], 60)

        # 2. Academic CRUD (teachers, courses, batches)
        code, t1 = self._json_request(
            "POST",
            "/api/v1/teachers",
            {
                "employee_code": "HTTP-T1",
                "full_name": "Dr. Hira",
                "email": "hira@uni.edu",
            },
        )
        self.assertEqual(code, 201)
        code, t2 = self._json_request(
            "POST",
            "/api/v1/teachers",
            {
                "employee_code": "HTTP-T2",
                "full_name": "Prof. Kamran",
                "email": "kamran@uni.edu",
            },
        )
        self.assertEqual(code, 201)

        code, c1 = self._json_request(
            "POST",
            "/api/v1/courses",
            {"code": "HTTP-101", "title": "Intro to AI", "credit_hours": 3},
        )
        self.assertEqual(code, 201)

        code, b1 = self._json_request(
            "POST",
            "/api/v1/batches",
            {
                "program_name": "BS Artificial Intelligence",
                "semester": 5,
                "section": "B",
                "batch_code": "BSAI-5B",
            },
        )
        self.assertEqual(code, 201)
        code, b2 = self._json_request(
            "POST",
            "/api/v1/batches",
            {
                "program_name": "BS Computer Science",
                "semester": 7,
                "section": "B",
                "batch_code": "BSCS-7B",
            },
        )
        self.assertEqual(code, 201)

        # 3. Validation error (end_time <= start_time must return 422 JSON cleanly)
        code, invalid_resp = self._json_request(
            "POST",
            "/api/v1/bookings",
            {
                "booking_date": "2026-12-15",
                "start_time": "12:00:00",
                "end_time": "11:00:00",
                "teacher_id": t1["id"],
                "course_id": c1["id"],
                "batch_id": b1["id"],
                "room_id": room_a["id"],
            },
        )
        self.assertEqual(code, 422)
        self.assertEqual(invalid_resp["error"]["code"], "VALIDATION_ERROR")

        # 4. Regular timetable entry (Monday 08:30-10:00 in room_a)
        code, tt = self._json_request(
            "POST",
            "/api/v1/timetables",
            {
                "day_of_week": "Monday",
                "start_time": "08:30:00",
                "end_time": "10:00:00",
                "teacher_id": t1["id"],
                "course_id": c1["id"],
                "batch_id": b1["id"],
                "room_id": room_a["id"],
            },
        )
        self.assertEqual(code, 201)

        # Timetable conflict on Monday 2026-12-14 -> 409
        code, tt_conflict = self._json_request(
            "POST",
            "/api/v1/bookings",
            {
                "booking_date": "2026-12-14",
                "start_time": "09:00:00",
                "end_time": "10:00:00",
                "teacher_id": t2["id"],
                "course_id": c1["id"],
                "batch_id": b2["id"],
                "room_id": room_a["id"],
            },
        )
        self.assertEqual(code, 409)
        self.assertEqual(tt_conflict["error"]["code"], "BOOKING_CONFLICT")

        # 5. Successful booking on Tuesday 2026-12-15 10:00-11:30
        code, booking = self._json_request(
            "POST",
            "/api/v1/bookings",
            {
                "booking_date": "2026-12-15",
                "start_time": "10:00:00",
                "end_time": "11:30:00",
                "teacher_id": t1["id"],
                "course_id": c1["id"],
                "batch_id": b1["id"],
                "room_id": room_a["id"],
                "regular_timetable_id": tt["id"],
                "reason": "HTTP E2E test",
            },
        )
        self.assertEqual(code, 201)
        self.assertEqual(booking["room"]["room_number"], "401")

        # Duplicate booking -> 409
        code, dup = self._json_request(
            "POST",
            "/api/v1/bookings",
            {
                "booking_date": "2026-12-15",
                "start_time": "10:00:00",
                "end_time": "11:30:00",
                "teacher_id": t1["id"],
                "course_id": c1["id"],
                "batch_id": b1["id"],
                "room_id": room_a["id"],
            },
        )
        self.assertEqual(code, 409)

        # Availability check on 2026-12-15 for 10:00-11:30 only_available=true excludes room_a, includes room_b
        code, avail = self._json_request(
            "GET",
            f"/api/v1/rooms/availability?target_date=2026-12-15&floor_id={floor['id']}&start_time=10:00:00&end_time=11:30:00&only_available=true",
        )
        self.assertEqual(code, 200)
        avail_ids = [
            item["classroom"]["id"]
            for fl in avail["floors"]
            for item in fl["classrooms"]
        ]
        self.assertNotIn(room_a["id"], avail_ids)
        self.assertIn(room_b["id"], avail_ids)

        # Retrieve booking details & cancel booking
        code, fetched = self._json_request("GET", f"/api/v1/bookings/{booking['id']}")
        self.assertEqual(code, 200)
        self.assertEqual(fetched["status"], "SCHEDULED")

        code, cancelled = self._json_request(
            "PATCH",
            f"/api/v1/bookings/{booking['id']}/cancel",
            {"cancellation_reason": "Completed audit"},
        )
        self.assertEqual(code, 200)
        self.assertEqual(cancelled["status"], "CANCELLED")

        # Missing record -> 404
        code, not_found = self._json_request("GET", "/api/v1/bookings/99999")
        self.assertEqual(code, 404)
        self.assertEqual(not_found["error"]["code"], "BOOKING_NOT_FOUND")


if __name__ == "__main__":
    unittest.main()
