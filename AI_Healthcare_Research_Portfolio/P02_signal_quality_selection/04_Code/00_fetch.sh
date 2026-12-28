#!/bin/sh
# Download both open datasets into $WORK and check hashes. Usage: WORK=/some/folder sh 00_fetch.sh   (needs about 5 GB)
set -e
HERE=$(cd "$(dirname "$0")" && pwd); : "${WORK:?set WORK}"; mkdir -p "$WORK/dl" "$WORK/wrist"
[ -f "$WORK/dl/dalia.zip" ] || curl -sfL -o "$WORK/dl/dalia.zip" "https://archive.ics.uci.edu/static/public/495/ppg+dalia.zip"
B=https://physionet-open.s3.amazonaws.com/wrist/1.0.0
curl -sf "$B/RECORDS" -o "$WORK/wrist/RECORDS"
for r in $(cat "$WORK/wrist/RECORDS"); do for e in hea atr dat; do [ -f "$WORK/wrist/$r.$e" ] || curl -sf "$B/$r.$e" -o "$WORK/wrist/$r.$e"; done; done
(cd "$WORK" && sha256sum -c "$HERE/data.sha256" --quiet) && echo "hashes match"
