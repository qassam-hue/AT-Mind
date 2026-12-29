"""AT-Mind desktop launcher: runs the local server (FastAPI + static UI) and opens the browser."""
from __future__ import annotations

import json
import os
import socket
import sys
import threading
import time
import urllib.request
import webbrowser
from pathlib import Path

from app.version import __version__

HOST = "127.0.0.1"
DEFAULT_PORT = 8765
PORT_RANGE = 20
SERVICE_NAME = "at-mind-desktop"


def web_dir() -> Path:
    """Where the exported Next.js UI lives (bundled in the exe or frontend/out in dev)."""
    if getattr(sys, "frozen", False):
        base = Path(getattr(sys, "_MEIPASS", Path(sys.executable).resolve().parent))
        return base / "web"
    env = os.environ.get("AT_MIND_WEB_DIR", "").strip()
    if env:
        return Path(env).resolve()
    return Path(__file__).resolve().parents[2] / "frontend" / "out"


def _candidate_ports() -> list[int]:
    env_port = os.environ.get("AT_MIND_PORT", "").strip()
    ports: list[int] = []
    if env_port.isdigit():
        ports.append(int(env_port))
    ports.extend(DEFAULT_PORT + i for i in range(PORT_RANGE))
    return ports


def _health_service(port: int) -> str | None:
    # Fast TCP pre-check: Windows can stall ~2s on a refused localhost connect.
    try:
        with socket.create_connection((HOST, port), timeout=0.3):
            pass
    except OSError:
        return None
    try:
        with urllib.request.urlopen(f"http://{HOST}:{port}/health", timeout=1.0) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            return data.get("service") if isinstance(data, dict) else None
    except Exception:
        return None


def _find_running_instance(ports: list[int]) -> int | None:
    from concurrent.futures import ThreadPoolExecutor

    with ThreadPoolExecutor(max_workers=min(8, len(ports))) as pool:
        results = list(pool.map(_health_service, ports))
    for port, service in zip(ports, results):
        if service == SERVICE_NAME:
            return port
    return None


def _port_free(port: int) -> bool:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        try:
            s.bind((HOST, port))
        except OSError:
            return False
        return True


def _pick_port(ports: list[int]) -> int:
    for p in ports:
        if _port_free(p):
            return p
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind((HOST, 0))
        return int(s.getsockname()[1])


def _open_browser(url: str) -> None:
    if os.environ.get("AT_MIND_NO_BROWSER"):
        return
    try:
        webbrowser.open(url)
    except Exception:
        pass


def _say(text: str = "") -> None:
    try:
        print(text, flush=True)
    except Exception:
        pass


def _setup_console() -> None:
    if sys.platform == "win32":
        try:
            import ctypes

            ctypes.windll.kernel32.SetConsoleOutputCP(65001)
            ctypes.windll.kernel32.SetConsoleCP(65001)
        except Exception:
            pass
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except Exception:
            pass


def _pause_if_interactive() -> None:
    """Keep the console window open after a startup error (when double-clicked)."""
    try:
        if sys.stdin is not None and sys.stdin.isatty() and not os.environ.get("AT_MIND_NO_PAUSE"):
            input("  اضغط Enter للإغلاق…")
    except Exception:
        pass


def _banner(url: str) -> None:
    line = "=" * 62
    _say()
    _say(line)
    _say(f"  AT-Mind v{__version__} — المُعيد الإلكتروني الذكي")
    _say(line)
    _say()
    _say(f"  التطبيق يعمل الآن على جهازك:  {url}")
    _say("  سيُفتح المتصفح تلقائياً على هذا العنوان (إن لم يفتح فانسخه يدوياً).")
    _say()
    _say("  لا تغلق هذه النافذة أثناء الاستخدام — إغلاقها يوقف التطبيق.")
    _say("  لإيقاف التطبيق: أغلق هذه النافذة أو اضغط Ctrl+C.")
    _say()
    _say("  QUTB LABS — Precision AI Engineering | نبني العقل، ونتقن البناء")
    _say(line)
    _say()


def main() -> int:
    _setup_console()
    ports = _candidate_ports()

    # Single instance: if AT-Mind is already running, just reopen the browser on it.
    running_port = _find_running_instance(ports)
    if running_port is not None:
        url = f"http://{HOST}:{running_port}/"
        _say()
        _say("  AT-Mind يعمل بالفعل — جارٍ فتح المتصفح على النسخة المفتوحة…")
        _say(f"  {url}")
        _say("  (إن لم يفتح المتصفح تلقائياً فانسخ العنوان أعلاه يدوياً)")
        _say()
        _open_browser(url)
        return 0

    port = _pick_port(ports)
    url = f"http://{HOST}:{port}/"

    try:
        from app.desktop_app import create_desktop_app

        app = create_desktop_app(web_dir())
    except Exception as exc:
        _say()
        _say(f"  تعذّر تجهيز التطبيق: {exc}")
        _say("  إذا كنت تشغّل الكود من المصدر فتأكد أولاً من بناء الواجهة: cd frontend && npm run build")
        _say()
        _pause_if_interactive()
        return 1

    import uvicorn

    config = uvicorn.Config(app, host=HOST, port=port, log_level="warning", access_log=False)
    server = uvicorn.Server(config)
    thread = threading.Thread(target=server.run, name="at-mind-server", daemon=False)
    thread.start()

    deadline = time.time() + 25
    while time.time() < deadline and not server.started:
        if not thread.is_alive():
            break
        time.sleep(0.05)

    if not server.started:
        _say()
        _say("  تعذّر تشغيل الخادم المحلي. قد يكون المنفذ مشغولاً — أغلق النسخ الأخرى من AT-Mind وحاول مجدداً.")
        _say()
        _pause_if_interactive()
        return 1

    _banner(url)
    _open_browser(url)

    try:
        while thread.is_alive():
            thread.join(0.5)
    except KeyboardInterrupt:
        _say()
        _say("  جارٍ إيقاف التطبيق…")
        server.should_exit = True
        thread.join(timeout=5)
    return 0
