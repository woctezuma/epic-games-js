URL=${WEBPACK_URL:-https://static-assets-prod.epicgames.com/epic-store/static/webpack/}

curl --create-dirs -O --output-dir data ${URL}loadable-stats.json
