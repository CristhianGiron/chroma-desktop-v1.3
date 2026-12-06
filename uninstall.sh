#!/usr/bin/env bash
set -eu
base="$HOME/.local/share/chroma-desktop"
pkill -f "^/usr/bin/python3 $base/chroma.py --daemon$" || true
/usr/bin/python3 "$base/chroma.py" --restore
rm -f "$HOME/.config/autostart/chroma-desktop.desktop" "$HOME/.local/share/applications/chroma-desktop.desktop" "$HOME/.local/share/applications/io.github.chromadesktop.App.desktop" "$HOME/.local/share/icons/hicolor/scalable/apps/io.github.chromadesktop.App.svg" "$HOME/.local/bin/chroma-desktop"
gnome-extensions disable chroma-shell@chromadesktop.local 2>/dev/null || true
rm -rf "$HOME/.local/share/gnome-shell/extensions/chroma-shell@chromadesktop.local"
rm -rf "$base"
