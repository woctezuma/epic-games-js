import json
import os
import shutil
import subprocess
import sys
import threading
from collections.abc import Iterator
from contextlib import contextmanager
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest
import requests

import download

REPO_ROOT = Path(__file__).parent


def make_response(*, ok: bool = True, text: str = "// js") -> MagicMock:
    response = MagicMock()
    response.ok = ok
    response.text = text
    if not ok:
        response.raise_for_status.side_effect = requests.HTTPError("404")
    else:
        response.raise_for_status.return_value = None
    return response


@contextmanager
def serve_routes(routes: dict[str, tuple[int, bytes]]) -> Iterator[str]:
    class Handler(BaseHTTPRequestHandler):
        def do_GET(self) -> None:
            status, body = routes.get(self.path, (404, b"Not found"))
            self.send_response(status)
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def log_message(self, _format: str, *_args: object) -> None:
            pass

    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        yield f"http://127.0.0.1:{server.server_port}/"
    finally:
        server.shutdown()
        thread.join(timeout=5)
        server.server_close()


def copy_scripts(tmp_path: Path) -> None:
    for fname in ("download.py", "download.sh"):
        shutil.copy2(REPO_ROOT / fname, tmp_path / fname)


def run_refresh(tmp_path: Path, url: str) -> subprocess.CompletedProcess[str]:
    env = {
        "PATH": os.environ["PATH"],
        "PYTHON": sys.executable,
        "WEBPACK_URL": url,
    }
    return subprocess.run(
        [str(tmp_path / "download.sh")],
        cwd=tmp_path,
        env=env,
        capture_output=True,
        text=True,
        timeout=15,
        check=False,
    )


def read_snapshot(data_dir: Path) -> dict[str, bytes]:
    return {path.name: path.read_bytes() for path in data_dir.iterdir()}


def make_existing_snapshot(tmp_path: Path) -> dict[str, bytes]:
    data_dir = tmp_path / "data"
    data_dir.mkdir()
    (data_dir / "loadable-stats.json").write_text("old manifest", encoding="utf8")
    (data_dir / "main.js").write_text("old main", encoding="utf8")
    (data_dir / "stale.js").write_text("stale", encoding="utf8")
    return read_snapshot(data_dir)


def test_download_all_the_assets_picks_js_file(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(download, "DATA_FOLDER", str(tmp_path))
    chunks = {
        "main": ["main.abc123.js"],
        "styles": ["styles.abc123.css", "styles.def456.js"],
        "empty": ["styles.abc123.css"],
    }

    with patch("download.requests.get", return_value=make_response()) as mock_get:
        download.download_all_the_assets(chunks)

    assert mock_get.call_count == 2
    saved = sorted(p.name for p in tmp_path.glob("*.js"))
    assert saved == ["main.js", "styles.js"]


def test_download_asset_raises_on_failure(tmp_path: Path) -> None:
    with (
        patch("download.requests.get", return_value=make_response(ok=False)),
        pytest.raises(requests.HTTPError),
    ):
        download.download_asset("missing.js", tmp_path / "missing.js")

    assert not (tmp_path / "missing.js").exists()


def test_load_json_roundtrip(tmp_path: Path) -> None:
    payload = {"key": ["a.js", "b.css"]}
    fname = tmp_path / "data.json"
    fname.write_text(json.dumps(payload), encoding="utf8")

    assert download.load_json(fname) == payload


def test_refresh_replaces_the_complete_snapshot(tmp_path: Path) -> None:
    copy_scripts(tmp_path)
    make_existing_snapshot(tmp_path)
    manifest = json.dumps(
        {"assetsByChunkName": {"main": ["main.new.js"]}},
    ).encode()
    routes = {
        "/loadable-stats.json": (200, manifest),
        "/main.new.js": (200, b"new main"),
    }

    with serve_routes(routes) as url:
        result = run_refresh(tmp_path, url.rstrip("/"))

    assert result.returncode == 0, result.stderr
    assert read_snapshot(tmp_path / "data") == {
        "loadable-stats.json": manifest,
        "main.js": b"new main",
    }
    assert not list(tmp_path.glob(".data-*"))


def test_manifest_failure_preserves_the_existing_snapshot(tmp_path: Path) -> None:
    copy_scripts(tmp_path)
    before = make_existing_snapshot(tmp_path)

    with serve_routes({"/loadable-stats.json": (503, b"upstream error")}) as url:
        result = run_refresh(tmp_path, url)

    assert result.returncode != 0
    assert read_snapshot(tmp_path / "data") == before
    assert not list(tmp_path.glob(".data-*"))


def test_asset_failure_preserves_the_existing_snapshot(tmp_path: Path) -> None:
    copy_scripts(tmp_path)
    before = make_existing_snapshot(tmp_path)
    manifest = json.dumps(
        {"assetsByChunkName": {"main": ["main.new.js"]}},
    ).encode()
    routes = {
        "/loadable-stats.json": (200, manifest),
        "/main.new.js": (503, b"upstream error"),
    }

    with serve_routes(routes) as url:
        result = run_refresh(tmp_path, url)

    assert result.returncode != 0
    assert read_snapshot(tmp_path / "data") == before
    assert not list(tmp_path.glob(".data-*"))
