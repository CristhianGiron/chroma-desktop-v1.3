#!/usr/bin/env bash
set -eu
cd "$(dirname "$0")"
base="$HOME/.local/share/chroma-desktop"
pkill -f "^/usr/bin/python3 $base/chroma.py$" || true
mkdir -p "$HOME/.config/chroma-desktop"
ext="$HOME/.local/share/gnome-shell/extensions/chroma-shell@chromadesktop.local"

mkdir -p "$ext"
if [[ ! -f "$ext/extension.js" ]]; then
  install -m 644 shell/metadata.json shell/extension.js "$ext/"
fi
mkdir -p "$base" "$HOME/.local/share/applications" "$HOME/.config/autostart" "$HOME/.local/bin"
pkill -f "^/usr/bin/python3 $base/chroma.py --daemon$" || true
mkdir -p "$HOME/.local/share/icons/hicolor/scalable/apps"
install -m 644 io.github.chromadesktop.App.svg "$HOME/.local/share/icons/hicolor/scalable/apps/"
rm -f "$HOME/.local/share/applications/chroma-desktop.desktop"
install -m 755 chroma.py "$base/chroma.py"
install -m 755 uninstall.sh "$base/uninstall.sh"
cat > "$HOME/.local/bin/chroma-desktop" <<EOF
#!/bin/sh
exec /usr/bin/python3 "$base/chroma.py" "\$@"
EOF
chmod +x "$HOME/.local/bin/chroma-desktop"
for dest in "$HOME/.local/share/applications/io.github.chromadesktop.App.desktop" "$HOME/.config/autostart/chroma-desktop.desktop"; do
args=''; [[ "$dest" == */autostart/* ]] && args=' --daemon'
cat > "$dest" <<EOF
[Desktop Entry]
Type=Application
Name=Chroma Desktop
Exec="$base/chroma.py"$args
Icon=io.github.chromadesktop.App
Terminal=false
Categories=Settings;Utility;
EOF
done
nohup "$base/chroma.py" --daemon > "$base/daemon.log" 2>&1 </dev/null &
echo 'Instalado. Busca Chroma Desktop en aplicaciones.'

gnome-extensions enable chroma-shell@chromadesktop.local || echo "Cierra sesión, vuelve a entrar y activa la extensión Chroma Shell."
