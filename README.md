# Epic Games JS

This repository contains Python code to retrieve data (JSON, JavaScript) from the Epic Games store (EGS).
The downloaded webpack bundles are snapshots of the storefront frontend, useful for offline analysis, diffing, or archival.

![Cover][img-cover]

## Requirements

- Install the latest version of [Python 3.X][python-download].
- Install the dependencies with `pip install -r requirements.txt`.

## Usage

Run the following script to download `loadable-stats.json` and its linked JavaScript files:

```bash
./download.sh
```

The script builds a complete snapshot in a staging directory and replaces `data/` only after every download succeeds. Failed refreshes leave the existing snapshot untouched, and successful refreshes remove files for chunks that are no longer present.

The download scripts read the base asset URL from the `WEBPACK_URL` environment variable, which defaults to the Epic Games store CDN.

## Tests

```bash
python -m pytest
```

<!-- Definitions -->

[img-cover]: https://github.com/woctezuma/epic-games-js/wiki/img/cover.jpg
[python-download]: https://www.python.org/downloads/
