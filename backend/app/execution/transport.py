"""HTTP transport of F08 (S₁.1 v1.1 08.4, 13.5). Distinguishes exactly the phases the call protocol needs:
failure before the connection exists (nothing sent), after it but before the status line (send uncertain), and after
the status line (sent, body lost or too large). The host was checked against the egress allowlist by the caller."""

from __future__ import annotations

import http.client
import socket
import ssl
from collections.abc import Callable
from urllib.parse import urlsplit

from ..plugins.base import TransportFailure, WireRequest, WireResponse


class HttpTransport:
    def send(self, wire: WireRequest, timeout_s: float, max_bytes: int,
             on_status: Callable[[int], None]) -> WireResponse | TransportFailure:
        u = urlsplit(wire.url)
        if u.scheme not in ("http", "https") or not u.hostname:
            return TransportFailure("BEFORE_CONNECT", "CONNECT")
        conn: http.client.HTTPConnection
        if u.scheme == "https":
            conn = http.client.HTTPSConnection(u.hostname, u.port, timeout=timeout_s,
                                               context=ssl.create_default_context())
        else:
            conn = http.client.HTTPConnection(u.hostname, u.port, timeout=timeout_s)
        try:
            conn.connect()
        except socket.timeout:
            conn.close()
            return TransportFailure("BEFORE_CONNECT", "TIMEOUT")
        except OSError:
            conn.close()
            return TransportFailure("BEFORE_CONNECT", "CONNECT")
        try:
            try:
                path = (u.path or "/") + (f"?{u.query}" if u.query else "")
                conn.request("POST", path, body=wire.body, headers=dict(wire.headers))
                resp = conn.getresponse()
            except socket.timeout:
                return TransportFailure("AFTER_CONNECT", "TIMEOUT")
            except OSError:
                return TransportFailure("AFTER_CONNECT", "RESET")
            except http.client.HTTPException:
                return TransportFailure("AFTER_CONNECT", "RESET")
            on_status(resp.status)
            headers = tuple((k.lower(), v) for k, v in resp.getheaders())
            try:
                body = resp.read(max_bytes + 1)
            except (OSError, http.client.HTTPException):
                return TransportFailure("AFTER_STATUS", "READ", WireResponse(resp.status, headers, b""))
            if len(body) > max_bytes:
                return TransportFailure("AFTER_STATUS", "TOO_LARGE", WireResponse(resp.status, headers, body[:max_bytes]))
            return WireResponse(resp.status, headers, body)
        finally:
            conn.close()
