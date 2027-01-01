# Copyright (c) 2026 离雨 / Muse (GitHub: 3141156041-create)
# SPDX-License-Identifier: MIT · Watermark: MUSE-WM-0d186ee9-642dc228
"""Clean minimal desktop window: snapshot, undo, command check.

Zero dependencies. Serves the single-file page on 127.0.0.1 and opens
it like a native app (pywebview if installed, else Edge/Chrome
``--app`` window, else default browser). On open it auto-detects the
current folder, common work folders and existing snapshots. The page
pings the local server; when the window closes the pings stop and
this process exits, so a windowed exe never lingers invisibly.
Restore/delete are only called after an in-page confirmation.
"""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import time
import urllib.parse
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from . import __version__, updates
from .app_html import HTML, UI
from .core import (create_snapshot, default_store, delete_snapshot,
                   diff_snapshot, list_snapshots, restore_snapshot)
from .danger import check_command
from .i18n import detect_lang, normalize_lang

TITLE = "Agent Undo"
_ID_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9\-]{0,80}$")
_ICON_SVG = (
    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1024 1024">'
    '<defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1">'
    '<stop offset="0" stop-color="#F6B84C"/>'
    '<stop offset="1" stop-color="#E8890C"/></linearGradient>'
    '<clipPath id="c"><rect width="1024" height="1024" rx="232"/>'
    '</clipPath></defs><g clip-path="url(#c)">'
    '<rect width="1024" height="1024" fill="url(#g)"/>'
    '<ellipse cx="512" cy="-145" rx="772" ry="475" fill="#fff" '
    'opacity="0.16"/><ellipse cx="512" cy="1210" rx="772" ry="450" '
    'fill="#000" opacity="0.10"/></g>'
    '<g stroke="#fff" stroke-width="54" stroke-linecap="round" '
    'stroke-linejoin="round"><path d="M396 380 A215 215 0 1 1 402 706" '
    'fill="none" stroke-width="56"/>'
    '<path d="M408 276 L296 364 L408 452" fill="none" '
    'stroke-width="56"/></g></svg>'
)


def render_html(lang="zh-CN"):
    ui = json.dumps(UI, ensure_ascii=False).replace("</", "<\\/")
    return (HTML.replace("__UI_JSON__", ui)
                .replace("__ICON_SVG__", _ICON_SVG)
                .replace("__ICON_URI__",
                         urllib.parse.quote(_ICON_SVG, safe=""))
                .replace("__DEFAULT_LANG__", normalize_lang(lang)))


def _is_safe_dir(path):
    try:
        resolved = Path(path).expanduser().resolve()
    except OSError:
        return False
    return (resolved.is_dir()
            and resolved != Path(resolved.anchor)
            and resolved != Path.home().resolve())


def detect_candidates(store=None, cwd=None):
    """Current folder + snapshot targets + common work folders."""
    seen, out = set(), []

    def add(path):
        if path and _is_safe_dir(path):
            resolved = str(Path(path).expanduser().resolve())
            if resolved not in seen:
                seen.add(resolved)
                out.append(resolved)

    add(cwd or os.getcwd())
    for snap in reversed(list_snapshots(store)):
        if not snap.is_file:
            add(snap.target)
    home = Path.home()
    for name in ("Documents", "Desktop", "workspace", "projects",
                 "Documents/GitHub", "dev", "code"):
        add(home / name)
    return out[:8]


def snapshot_summary(snap):
    return {"id": snap.id, "created_at": snap.created_at,
            "target": snap.target, "label": snap.label,
            "is_file": snap.is_file, "file_count": len(snap.files),
            "total_size": snap.total_size,
            "skipped_count": len(snap.skipped)}


def state_payload(lang="zh-CN", store=None, cwd=None):
    lang = normalize_lang(lang)
    store = Path(store) if store else default_store()
    candidates = detect_candidates(store=store, cwd=cwd)
    snaps = list_snapshots(store)
    return {
        "lang": lang, "version": __version__,
        "cwd": str(Path(cwd or os.getcwd()).resolve()),
        "store": str(store),
        "candidates": candidates,
        "suggested": candidates[0] if candidates else "",
        "snapshots": [snapshot_summary(s) for s in reversed(snaps)],
    }


def _valid_id(snapshot_id):
    if not isinstance(snapshot_id, str) or not _ID_RE.match(snapshot_id):
        raise ValueError("bad snapshot id")
    return snapshot_id


def do_snapshot(path, label="", store=None):
    path = str(path or "").strip()
    if not path or len(path) > 4096:
        raise ValueError("path required")
    snap = create_snapshot(path, store=store,
                           label=str(label or "")[:200])
    return snapshot_summary(snap)


def do_diff(snapshot_id, store=None):
    return diff_snapshot(_valid_id(snapshot_id), store=store).to_dict()


def do_restore(snapshot_id, store=None):
    return restore_snapshot(_valid_id(snapshot_id), store=store)


def do_delete(snapshot_id, store=None):
    snap = delete_snapshot(_valid_id(snapshot_id), store=store)
    return {"deleted": snap.id}


def do_check(command, lang="zh-CN"):
    command = str(command or "").strip()
    if not command or len(command) > 4000:
        raise ValueError("command required")
    return check_command(command).to_dict(normalize_lang(lang))


class _Server(ThreadingHTTPServer):
    daemon_threads = True
    last_ping = 0.0


def make_server(port=0, lang="zh-CN", store=None):
    html = render_html(lang).encode("utf-8")
    store = Path(store) if store else None

    class Handler(BaseHTTPRequestHandler):
        def _send(self, body, ctype="application/json", status=200):
            if isinstance(body, (dict, list)):
                body = json.dumps(body, ensure_ascii=False).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", ctype)
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self):
            parsed = urllib.parse.urlparse(self.path)
            qs = urllib.parse.parse_qs(parsed.query)
            self.server.last_ping = time.time()
            if parsed.path == "/__ping":
                return self._send(b"ok", "text/plain")
            if parsed.path in ("/", "/index.html"):
                return self._send(html, "text/html; charset=utf-8")
            if parsed.path == "/api/state":
                lang_q = (qs.get("lang") or ["zh-CN"])[0]
                try:
                    return self._send(state_payload(lang_q, store=store))
                except Exception as exc:
                    return self._send({"error": str(exc)}, status=500)
            return self._send({"error": "not found"}, status=404)

        def do_POST(self):
            parsed = urllib.parse.urlparse(self.path)
            self.server.last_ping = time.time()
            try:
                length = int(self.headers.get("Content-Length") or 0)
                data = json.loads(self.rfile.read(length) or b"{}")
            except Exception:
                return self._send({"error": "bad json"}, status=400)
            try:
                if parsed.path == "/api/snapshot":
                    return self._send(do_snapshot(
                        data.get("path"), data.get("label", ""),
                        store=store))
                if parsed.path == "/api/diff":
                    return self._send(do_diff(data.get("id"), store=store))
                if parsed.path == "/api/restore":
                    return self._send(do_restore(data.get("id"),
                                                 store=store))
                if parsed.path == "/api/delete":
                    return self._send(do_delete(data.get("id"),
                                                store=store))
                if parsed.path == "/api/check":
                    return self._send(do_check(
                        data.get("command"), data.get("lang", "zh-CN")))
                if parsed.path == "/api/check-update":
                    return self._send(updates.check_software_update())
                if parsed.path == "/api/download-update":
                    info = updates.check_software_update()
                    if not info["asset"]:
                        return self._send({"error": "no asset"}, status=400)
                    path = updates.download_update(info["asset"])
                    updates.open_path(os.path.dirname(path))
                    return self._send({"ok": True, "path": path,
                                       "latest": info["latest"]})
            except (ValueError, FileNotFoundError) as exc:
                return self._send({"error": str(exc)}, status=400)
            except Exception as exc:
                return self._send({"error": str(exc)}, status=500)
            return self._send({"error": "not found"}, status=404)

        def log_message(self, *args):
            pass

    srv = _Server(("127.0.0.1", port), Handler)
    srv.last_ping = time.time()
    return srv


def _browser_candidates():
    names = []
    if sys.platform.startswith("win"):
        roots = [os.environ.get("ProgramFiles(x86)", ""),
                 os.environ.get("ProgramFiles", ""),
                 os.environ.get("LOCALAPPDATA", "")]
        for root in roots:
            if root:
                names += [os.path.join(
                    root, r"Microsoft\Edge\Application\msedge.exe"),
                    os.path.join(
                        root, r"Google\Chrome\Application\chrome.exe")]
        names += ["msedge", "chrome"]
    elif sys.platform == "darwin":
        names += ["/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
                  "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
                  "microsoft-edge", "google-chrome"]
    else:
        names += ["microsoft-edge", "google-chrome", "google-chrome-stable",
                  "chromium", "chromium-browser", "brave-browser"]
    found = []
    for n in names:
        path = n if os.path.isfile(n) else shutil.which(n)
        if path and path not in found:
            found.append(path)
    return found


def _open_app_window(url):
    for exe in _browser_candidates():
        profile = Path.home() / ".cache" / "agent-undo" / "browser-profile"
        try:
            profile.mkdir(parents=True, exist_ok=True)
            kwargs = {"stdout": subprocess.DEVNULL,
                      "stderr": subprocess.DEVNULL,
                      "stdin": subprocess.DEVNULL}
            if os.name == "nt":
                # windowed exe 无控制台句柄, 子进程继承会失败/闪黑框
                kwargs["creationflags"] = getattr(
                    subprocess, "CREATE_NO_WINDOW", 0)
            return subprocess.Popen(
                [exe, f"--app={url}", "--window-size=1180,800",
                 f"--user-data-dir={profile}", "--no-first-run",
                 "--disable-extensions"], **kwargs)
        except Exception:
            continue
    return None


def main(argv=None):
    lang = detect_lang()
    srv = make_server(lang=lang)
    url = f"http://127.0.0.1:{srv.server_address[1]}/"
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    try:
        try:
            import webview  # optional: true native window when available
            webview.create_window(TITLE, url, width=1180, height=800,
                                  min_size=(860, 560))
            webview.start()
            return 0
        except ImportError:
            pass
        proc = _open_app_window(url)
        if proc is None:
            # 没有 Edge/Chrome 时不要跳默认浏览器页签: 抛错让入口
            # 打开 Tk 原生窗口兜底 (pack_entry 已处理)。
            raise RuntimeError("no Edge/Chrome app-window browser found")
        # 等窗口心跳: 冷启动/杀毒扫描时浏览器可能 >20s 才打开页面,
        # 首个心跳前给 120s; Edge/Chrome 把 --app 转发给已运行的
        # 同 profile 进程时启动器会立刻退出, 不能据此关服务器,
        # 否则刚打开的窗口就断连。心跳停 20s 才判定窗口已关。
        started = time.time()
        first_ping = srv.last_ping
        proc_exited_at = None
        while True:
            time.sleep(1)
            now = time.time()
            seen_ping = srv.last_ping > first_ping
            if proc.poll() is not None and proc_exited_at is None:
                proc_exited_at = now
            if seen_ping and now - srv.last_ping > 20:
                break
            if not seen_ping and proc_exited_at is not None \
                    and now - proc_exited_at > 15:
                break
            if not seen_ping and now - started > 120:
                break
        return 0
    finally:
        srv.shutdown()
        srv.server_close()


def self_test():
    """Headless smoke test: page renders, APIs answer; no GUI."""
    html = render_html()
    for token in ("nav_protect", "confirm_restore_title", "/api/snapshot",
                  "/api/restore", "/api/check", "/api/check-update",
                  "prefers-color-scheme", "#f5f5f7"):
        assert token in html, token
    with tempfile.TemporaryDirectory() as tmp:
        project = Path(tmp) / "project"
        project.mkdir()
        (project / "a.txt").write_text("hello", encoding="utf-8")
        store = Path(tmp) / "store"
        snap = do_snapshot(str(project), "self-test", store=store)
        assert snap["file_count"] == 1
        assert do_check("rm -rf ~/x")["level"] in ("high", "critical")
        srv = make_server(store=store)
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        try:
            base = f"http://127.0.0.1:{srv.server_address[1]}"
            with urllib.request.urlopen(base + "/", timeout=10) as resp:
                assert resp.status == 200
                assert "Agent Undo" in resp.read().decode("utf-8")
            with urllib.request.urlopen(base + "/api/state?lang=en",
                                        timeout=10) as resp:
                data = json.loads(resp.read().decode("utf-8"))
            assert data["lang"] == "en"
            assert len(data["snapshots"]) == 1
        finally:
            srv.shutdown()
            srv.server_close()
    print("self-test ok: snapshot window page + APIs served")
    return 0


if __name__ == "__main__":
    if "--self-test" in sys.argv:
        raise SystemExit(self_test())
    raise SystemExit(main())
