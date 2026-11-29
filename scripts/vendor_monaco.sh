#!/usr/bin/env bash
# Pobiera Monaco Editor (build AMD z katalogu min/) do app/static/vendor/monaco,
# żeby edytor działał bez internetu. Serwer sam wybierze kopię lokalną, gdy istnieje.
#
# Źródło: oficjalny tarball z rejestru npm, weryfikowany przypiętą sumą SHA-512
# (pole dist.integrity z https://registry.npmjs.org/monaco-editor/<wersja>).
# Wersja musi się zgadzać z MONACO_VERSION w app/server.py.
set -euo pipefail

VERSION="0.52.2"
URL="https://registry.npmjs.org/monaco-editor/-/monaco-editor-${VERSION}.tgz"
SHA512="18441611999f90e18b75ddd72bcaf2adf5b3dc020ff18ca655788f1c475ec2b52aee6874aab2ab7c72cd09771b07ab139cc2e7399df3b5288a71c885524209c1"

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
TARGET="$ROOT/app/static/vendor/monaco"

tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"' EXIT

echo "Pobieram monaco-editor ${VERSION} z rejestru npm…"
curl -fsSL "$URL" -o "$tmp/monaco.tgz"
if ! echo "${SHA512}  $tmp/monaco.tgz" | shasum -a 512 -c --status; then
    echo "Suma SHA-512 pobranego pliku się nie zgadza — przerywam." >&2
    exit 1
fi
echo "Suma SHA-512 zgodna ($(du -h "$tmp/monaco.tgz" | cut -f1) pobrane)."

# Wypakowujemy tylko to, czego potrzebuje przeglądarka, do świeżego katalogu.
mkdir "$tmp/extracted"
tar -xzf "$tmp/monaco.tgz" -C "$tmp/extracted" package/min/vs package/LICENSE

rm -rf "$TARGET"
mkdir -p "$TARGET"
mv "$tmp/extracted/package/min/vs" "$TARGET/vs"
mv "$tmp/extracted/package/LICENSE" "$TARGET/LICENSE"
echo "Gotowe: $(du -sh "$TARGET" | cut -f1) w ${TARGET#"$ROOT"/}"
