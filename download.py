import json
import os
from pathlib import Path

import requests

DATA_FOLDER = "data/"
DATA_FNAME = "loadable-stats.json"
CHUNK_FIELD = "assetsByChunkName"
JS_FILE_EXTENSION = ".js"
WEBPACK_URL = os.environ.get(
    "WEBPACK_URL",
    "https://static-assets-prod.epicgames.com/epic-store/static/webpack/",
)
TIMEOUT_IN_SECONDS = 30


def load_json(fname: str) -> dict:
    with Path(fname).open(encoding="utf8") as f:
        return json.load(f)


def save_text(text: str, fname: str) -> None:
    Path(fname).write_text(text, encoding="utf8")


def download_asset(asset_fname: str, fname: str) -> None:
    r = requests.get(f"{WEBPACK_URL}{asset_fname}", timeout=TIMEOUT_IN_SECONDS)
    r.raise_for_status()

    save_text(r.text, fname)


def download_all_the_assets(data_chunks: dict[str, list[str]]) -> None:
    for chunk_name, assets in data_chunks.items():
        js_assets = [fname for fname in assets if fname.endswith(JS_FILE_EXTENSION)]

        if js_assets:
            num_assets = len(js_assets)
            if num_assets > 1:
                print(
                    f"[WARNING] {num_assets} assets match to {chunk_name}: {js_assets}",
                )
            download_asset(
                asset_fname=js_assets[0],
                fname=f"{DATA_FOLDER}{chunk_name}{JS_FILE_EXTENSION}",
            )


def main() -> None:
    data = load_json(f"{DATA_FOLDER}{DATA_FNAME}")
    download_all_the_assets(data[CHUNK_FIELD])


if __name__ == "__main__":
    main()
