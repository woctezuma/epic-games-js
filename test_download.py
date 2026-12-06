import json
from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest
import requests

import download


def make_response(*, ok: bool = True, text: str = "// js") -> MagicMock:
    response = MagicMock()
    response.ok = ok
    response.text = text
    if not ok:
        response.raise_for_status.side_effect = requests.HTTPError("404")
    else:
        response.raise_for_status.return_value = None
    return response


def test_download_all_the_assets_picks_js_file(tmp_path: Path) -> None:
    download.DATA_FOLDER = f"{tmp_path}/"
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
    download.DATA_FOLDER = f"{tmp_path}/"

    with (
        patch("download.requests.get", return_value=make_response(ok=False)),
        pytest.raises(requests.HTTPError),
    ):
        download.download_asset("missing.js", f"{tmp_path}/missing.js")

    assert not (tmp_path / "missing.js").exists()


def test_load_json_roundtrip(tmp_path: Path) -> None:
    payload = {"key": ["a.js", "b.css"]}
    fname = tmp_path / "data.json"
    fname.write_text(json.dumps(payload), encoding="utf8")

    assert download.load_json(str(fname)) == payload
