# Epic Games JS

This repository contains Python code to retrieve data (JSON, JavaScript) from the Epic Games store (EGS).
The downloaded webpack bundles are snapshots of the storefront frontend, useful for offline analysis, diffing, or archival.

![Cover][img-cover]

## Requirements

- Install the latest version of [Python 3.X][python-download].
- Install the dependencies with `pip install -r requirements.txt`.

## Usage

- Run the following script to download the JSON file `loadable-stats.json`:

```bash
./download.sh
```

- Then run the following script to download the linked JavaScript files:

```bash
python download.py
```

Both scripts read the base asset URL from the `WEBPACK_URL` environment variable, which defaults to the Epic Games store CDN.

## Tests

```bash
python -m pytest
```

<!-- Definitions -->

[img-cover]: https://github.com/woctezuma/epic-games-js/wiki/img/cover.jpg
[python-download]: https://www.python.org/downloads/
