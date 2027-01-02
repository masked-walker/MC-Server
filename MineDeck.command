#!/bin/bash
set -eu
cd -P -- "$(dirname "$0")"
if ! command -v python3 >/dev/null; then
    echo "请先安装 Python 3.9 或更高版本，详见 MineDeck.md。"
    exit 1
fi
exec python3 -B minedeck/server.py
