from __future__ import annotations

import argparse
import json
import mimetypes
import os
import shutil
import socket
import subprocess
import sys
import tempfile
import threading
import time
import urllib.parse
import webbrowser
from dataclasses import dataclass, field
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path, PurePosixPath
from typing import Any

from websockets.sync.server import serve


HOST = "127.0.0.1"
APP_NAME = "BenaLed"


def resource_root() -> Path:
    if getattr(sys, "frozen", False):
        base_path = Path(getattr(sys, "_MEIPASS")).resolve()
    else:
        base_path = Path(__file__).resolve().parent

    app_path = base_path / "app"
    return app_path if app_path.is_dir() else base_path


@dataclass
class AppState:
    lock: threading.RLock = field(default_factory=threading.RLock)
    oled_mode: str = "exhibition"
    queue_mode_enabled: bool = False
    rotation_paused: bool = False
    default_turn_sec: int = 60
    min_turn_sec: int = 15
    max_turn_sec: int = 300
    max_users: int = 4
    ap_max_connections: int = 4
    queue: list[str] = field(default_factory=list)
    turn_remaining_sec: int = 0
    last_tick: float = field(default_factory=time.monotonic)
    latest_matrix_bytes: int = 0
    latest_matrix_at: float = 0.0
    shutdown_requested: threading.Event = field(default_factory=threading.Event)

    def snapshot(self) -> dict[str, Any]:
        with self.lock:
            self._tick_locked()
            current_user = self.queue[0] if self.queue else ""
            has_active_turn = self.queue_mode_enabled and bool(current_user)

            return {
                "ok": True,
                "oled_mode": self.oled_mode,
                "queue_mode_enabled": self.queue_mode_enabled,
                "rotation_paused": self.rotation_paused,
                "default_turn_sec": self.default_turn_sec,
                "min_turn_sec": self.min_turn_sec,
                "max_turn_sec": self.max_turn_sec,
                "max_users": self.max_users,
                "ap_max_connections": self.ap_max_connections,
                "queue": list(self.queue),
                "queue_count": len(self.queue),
                "current_user": current_user,
                "turn_remaining_sec": self.turn_remaining_sec if has_active_turn else 0,
                "has_active_turn": has_active_turn,
                "is_current_turn": has_active_turn,
                "latest_matrix_bytes": self.latest_matrix_bytes,
                "latest_matrix_at": self.latest_matrix_at,
            }

    def apply_action(self, action: str, payload: dict[str, str]) -> dict[str, Any]:
        with self.lock:
            self._tick_locked()

            if action == "status":
                return self.snapshot()

            if action == "set_oled_mode":
                mode = payload.get("mode", "")
                if mode not in {"exhibition", "technical"}:
                    raise ValueError("Modo da OLED invalido.")
                self.oled_mode = mode
                return self.snapshot()

            if action == "set_queue_mode":
                self.queue_mode_enabled = _to_bool(payload.get("enabled"))
                if self.queue_mode_enabled and self.queue and self.turn_remaining_sec <= 0:
                    self.turn_remaining_sec = self.default_turn_sec
                return self.snapshot()

            if action == "clear_queue":
                self.queue.clear()
                self.turn_remaining_sec = 0
                return self.snapshot()

            if action == "set_rotation":
                self.rotation_paused = _to_bool(payload.get("paused"))
                return self.snapshot()

            if action == "apply_policies":
                self.default_turn_sec = _read_int(payload, "default_turn_sec", self.default_turn_sec, 1, 24 * 60 * 60)
                self.min_turn_sec = _read_int(payload, "min_turn_sec", self.min_turn_sec, 1, 24 * 60 * 60)
                self.max_turn_sec = _read_int(payload, "max_turn_sec", self.max_turn_sec, 1, 24 * 60 * 60)
                self.max_users = _read_int(payload, "max_users", self.max_users, 1, self.ap_max_connections)

                if self.min_turn_sec > self.max_turn_sec:
                    self.min_turn_sec, self.max_turn_sec = self.max_turn_sec, self.min_turn_sec

                self.default_turn_sec = max(self.min_turn_sec, min(self.default_turn_sec, self.max_turn_sec))
                self.turn_remaining_sec = min(self.turn_remaining_sec, self.default_turn_sec)
                return self.snapshot()

            raise ValueError("Acao administrativa desconhecida.")

    def register_matrix(self, data: bytes) -> None:
        with self.lock:
            self.latest_matrix_bytes = len(data)
            self.latest_matrix_at = time.time()

    def _tick_locked(self) -> None:
        now = time.monotonic()
        elapsed = int(now - self.last_tick)
        if elapsed <= 0:
            return

        self.last_tick = now
        if (
            self.queue_mode_enabled
            and not self.rotation_paused
            and self.queue
            and self.turn_remaining_sec > 0
        ):
            self.turn_remaining_sec = max(0, self.turn_remaining_sec - elapsed)


def _to_bool(value: str | None) -> bool:
    return str(value or "").lower() in {"1", "true", "yes", "on"}


def _read_int(payload: dict[str, str], key: str, default: int, minimum: int, maximum: int) -> int:
    raw_value = payload.get(key)
    if raw_value is None:
        return default

    try:
        value = int(raw_value)
    except ValueError as exc:
        raise ValueError(f"Valor invalido para {key}.") from exc

    return max(minimum, min(value, maximum))


class BenaLedServer(ThreadingHTTPServer):
    def __init__(self, server_address: tuple[str, int], handler_class: type[BaseHTTPRequestHandler], root: Path, state: AppState, ws_port: int):
        super().__init__(server_address, handler_class)
        self.root = root
        self.state = state
        self.ws_port = ws_port


class BenaLedRequestHandler(BaseHTTPRequestHandler):
    server: BenaLedServer

    def do_GET(self) -> None:
        parsed = urllib.parse.urlparse(self.path)
        route = urllib.parse.unquote(parsed.path)

        if route == "/queue-status":
            self._send_json(self.server.state.snapshot())
            return

        file_path = self._route_to_file(route)
        if file_path is None:
            self.send_error(404)
            return

        self._send_file(file_path, route)

    def do_POST(self) -> None:
        parsed = urllib.parse.urlparse(self.path)
        if parsed.path == "/exit":
            self.server.state.shutdown_requested.set()
            self._send_json({"ok": True})
            return

        if parsed.path != "/admin":
            self.send_error(404)
            return

        length = int(self.headers.get("Content-Length", "0") or "0")
        body = self.rfile.read(length).decode("utf-8", errors="replace")
        form = urllib.parse.parse_qs(body, keep_blank_values=True)
        payload = {key: values[-1] if values else "" for key, values in form.items()}
        action = payload.pop("action", "status")

        try:
            self._send_json(self.server.state.apply_action(action, payload))
        except ValueError as exc:
            self._send_json({"ok": False, "message": str(exc)}, status=400)

    def log_message(self, _format: str, *args: Any) -> None:
        return

    def _route_to_file(self, route: str) -> Path | None:
        if route in {"", "/"}:
            return self.server.root / "index.html"

        if route == "/admin":
            return self.server.root / "admin.html"

        rel_path = PurePosixPath(route.lstrip("/"))
        if any(part in {"", ".", ".."} for part in rel_path.parts):
            return None

        candidate = (self.server.root / Path(*rel_path.parts)).resolve()
        try:
            candidate.relative_to(self.server.root)
        except ValueError:
            return None

        if not candidate.is_file():
            return None

        return candidate

    def _send_file(self, path: Path, route: str) -> None:
        if path.suffix.lower() == ".html":
            html = path.read_text(encoding="utf-8", errors="replace")
            html = self._inject_desktop_helpers(html)
            data = html.encode("utf-8")
            content_type = "text/html; charset=utf-8"
        elif path.name == "app.js":
            script = path.read_text(encoding="utf-8", errors="replace")
            script = script.replace(
                "return `${protocol}//${window.location.host}${ESP_MATRIX_WS_PATH}`;",
                "return window.BENALED_WS_URL || `${protocol}//${window.location.host}${ESP_MATRIX_WS_PATH}`;",
            )
            data = script.encode("utf-8")
            content_type = "application/javascript; charset=utf-8"
        else:
            data = path.read_bytes()
            content_type = mimetypes.guess_type(str(path))[0] or "application/octet-stream"

        self.send_response(200)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(data)

    def _inject_desktop_helpers(self, html: str) -> str:
        ws_url = f"ws://{HOST}:{self.server.ws_port}/matrix"
        helper = f'<script>window.BENALED_WS_URL = "{ws_url}";</script>\n'

        marker = "</head>"
        if marker in html:
            return html.replace(marker, helper + "\n" + marker, 1)

        return helper + html

    def _send_json(self, payload: dict[str, Any], status: int = 200) -> None:
        data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(data)


def start_matrix_server(state: AppState) -> tuple[Any, int]:
    sock = socket.create_server((HOST, 0))
    ws_port = sock.getsockname()[1]

    def handle_connection(connection: Any) -> None:
        try:
            for message in connection:
                if isinstance(message, bytes):
                    state.register_matrix(message)
        except Exception:
            return

    server = serve(handle_connection, sock=sock, max_size=None)
    thread = threading.Thread(target=server.serve_forever, name="BenaLedMatrixWS", daemon=True)
    thread.start()
    return server, ws_port


def start_http_server(root: Path, state: AppState, ws_port: int) -> tuple[BenaLedServer, int]:
    server = BenaLedServer((HOST, 0), BenaLedRequestHandler, root, state, ws_port)
    thread = threading.Thread(target=server.serve_forever, name="BenaLedHTTP", daemon=True)
    thread.start()
    return server, server.server_port


def find_edge() -> str | None:
    candidates = [
        shutil.which("msedge"),
        os.path.join(os.environ.get("ProgramFiles(x86)", ""), "Microsoft", "Edge", "Application", "msedge.exe"),
        os.path.join(os.environ.get("ProgramFiles", ""), "Microsoft", "Edge", "Application", "msedge.exe"),
        os.path.join(os.environ.get("LocalAppData", ""), "Microsoft", "Edge", "Application", "msedge.exe"),
    ]

    for candidate in candidates:
        if candidate and Path(candidate).is_file():
            return candidate

    return None


def launch_browser(url: str, fullscreen: bool) -> tuple[subprocess.Popen[Any] | None, Path | None]:
    edge = find_edge()
    if edge is None:
        webbrowser.open(url)
        return None, None

    profile_dir = Path(tempfile.mkdtemp(prefix="benaled-edge-"))
    args = [
        edge,
        f"--user-data-dir={profile_dir}",
        "--guest",
        "--no-first-run",
        "--no-default-browser-check",
        "--disable-sync",
        "--disable-signin-promo",
        "--disable-translate",
        "--disable-features=msEdgeOnRampFRE,msEdgeSignInInterception,msEdgeSidebarV2",
        f"--app={url}",
    ]

    if fullscreen:
        args.insert(-1, "--start-fullscreen")

    return subprocess.Popen(args), profile_dir


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Executa o BenaLed como aplicativo local.")
    parser.add_argument("--admin", action="store_true", help="Abrir direto na tela administrativa.")
    parser.add_argument("--windowed", action="store_true", help="Abrir sem forcar tela cheia.")
    parser.add_argument("--no-browser", action="store_true", help="Subir o servidor sem abrir o navegador.")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    root = resource_root()
    state = AppState()

    matrix_server, ws_port = start_matrix_server(state)
    http_server, http_port = start_http_server(root, state, ws_port)

    route = "/admin" if args.admin else "/"
    url = f"http://{HOST}:{http_port}{route}"

    browser_process = None
    browser_profile_dir = None
    if not args.no_browser:
        browser_process, browser_profile_dir = launch_browser(url, fullscreen=not args.windowed)

    try:
        if args.no_browser:
            print(url, flush=True)
            while not state.shutdown_requested.is_set():
                time.sleep(0.2)
        elif browser_process is not None:
            while browser_process.poll() is None and not state.shutdown_requested.is_set():
                time.sleep(0.2)

            if state.shutdown_requested.is_set() and browser_process.poll() is None:
                browser_process.terminate()
                try:
                    browser_process.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    browser_process.kill()
        else:
            while not state.shutdown_requested.is_set():
                time.sleep(0.2)
    except KeyboardInterrupt:
        return 0
    finally:
        http_server.shutdown()
        matrix_server.shutdown()
        if browser_profile_dir is not None:
            shutil.rmtree(browser_profile_dir, ignore_errors=True)

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
