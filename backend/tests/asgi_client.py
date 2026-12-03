"""Lightweight ASGI test client using only the Python standard library."""

import asyncio
import json
from dataclasses import dataclass
from typing import Any, Dict, List, Optional, Tuple
from urllib.parse import urlencode


@dataclass
class ASGIResponse:
    """Minimal HTTP response returned by ASGIClient."""

    status_code: int
    headers: Dict[str, str]
    body: bytes

    @property
    def text(self) -> str:
        return self.body.decode("utf-8")

    def json(self) -> Any:
        return json.loads(self.text)


class ASGIClient:
    """Invoke a FastAPI/ASGI application directly in memory for unit tests."""

    def __init__(self, app: Any) -> None:
        self.app = app

    def request(
        self,
        method: str,
        path: str,
        *,
        json_body: Optional[Any] = None,
        params: Optional[Dict[str, Any]] = None,
        headers: Optional[Dict[str, str]] = None,
    ) -> ASGIResponse:
        return asyncio.run(
            self._async_request(
                method.upper(),
                path,
                json_body=json_body,
                params=params,
                headers=headers,
            )
        )

    def get(
        self,
        path: str,
        *,
        params: Optional[Dict[str, Any]] = None,
        headers: Optional[Dict[str, str]] = None,
    ) -> ASGIResponse:
        return self.request("GET", path, params=params, headers=headers)

    def post(
        self,
        path: str,
        *,
        json_body: Optional[Any] = None,
        headers: Optional[Dict[str, str]] = None,
    ) -> ASGIResponse:
        return self.request("POST", path, json_body=json_body, headers=headers)

    def patch(
        self,
        path: str,
        *,
        json_body: Optional[Any] = None,
        headers: Optional[Dict[str, str]] = None,
    ) -> ASGIResponse:
        return self.request("PATCH", path, json_body=json_body, headers=headers)

    def delete(
        self,
        path: str,
        *,
        headers: Optional[Dict[str, str]] = None,
    ) -> ASGIResponse:
        return self.request("DELETE", path, headers=headers)

    async def _async_request(
        self,
        method: str,
        path: str,
        *,
        json_body: Optional[Any] = None,
        params: Optional[Dict[str, Any]] = None,
        headers: Optional[Dict[str, str]] = None,
    ) -> ASGIResponse:
        body_bytes = b""
        raw_headers: List[Tuple[bytes, bytes]] = []
        if headers:
            for key, value in headers.items():
                raw_headers.append((key.lower().encode("latin-1"), value.encode("latin-1")))

        if json_body is not None:
            body_bytes = json.dumps(json_body).encode("utf-8")
            raw_headers.append((b"content-type", b"application/json"))
            raw_headers.append((b"content-length", str(len(body_bytes)).encode("latin-1")))

        query_string = b""
        if params:
            filtered = {k: v for k, v in params.items() if v is not None}
            query_string = urlencode(filtered, doseq=True).encode("latin-1")

        scope = {
            "type": "http",
            "asgi": {"version": "3.0"},
            "http_version": "1.1",
            "method": method,
            "scheme": "http",
            "path": path,
            "raw_path": path.encode("latin-1"),
            "query_string": query_string,
            "headers": raw_headers,
            "client": ("127.0.0.1", 50000),
            "server": ("127.0.0.1", 8000),
        }

        request_sent = False

        async def receive() -> Dict[str, Any]:
            nonlocal request_sent
            if not request_sent:
                request_sent = True
                return {"type": "http.request", "body": body_bytes, "more_body": False}
            return {"type": "http.disconnect"}

        status_code = 500
        resp_headers: Dict[str, str] = {}
        chunks: List[bytes] = []

        async def send(message: Dict[str, Any]) -> None:
            nonlocal status_code
            if message["type"] == "http.response.start":
                status_code = message["status"]
                for k, v in message.get("headers", []):
                    resp_headers[k.decode("latin-1").lower()] = v.decode("latin-1")
            elif message["type"] == "http.response.body":
                chunks.append(message.get("body", b""))

        await self.app(scope, receive, send)
        return ASGIResponse(
            status_code=status_code,
            headers=resp_headers,
            body=b"".join(chunks),
        )
