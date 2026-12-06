# Chroma Desktop 1.1
Ubuntu 26.04 / GNOME. Instalar dependencias: `sudo apt install python3-gi python3-pil gir1.2-gtk-4.0 gir1.2-adw-1`.
Probar: `/usr/bin/python3 chroma.py --dry-run`. Abrir interfaz: `/usr/bin/python3 chroma.py`. Instalar: `bash install.sh`. Desinstalar: `bash ~/.local/share/chroma-desktop/uninstall.sh`.
El modo automático consulta el fondo local cada 15 segundos. El modo manual admite HEX. El acento nativo se aproxima a la paleta de GNOME; el modo GTK experimental añade un bloque delimitado a gtk.css sin sustituir estilos ajenos. Restaurar elimina ese bloque y recupera el acento inicial. No modifica GNOME Shell, dock, terminal ni aplicaciones aisladas; algunas apps requieren reinicio. No admite fondos XML dinámicos ni remotos. No ejecutar como root. No probado en sesión GNOME 50 real.

Novedades: icono propio, diálogo Acerca de y pestaña Información con comandos copiables. Para actualizar, cerrar la interfaz y ejecutar bash install.sh desde esta carpeta; conserva la configuración.

## v1.2 — GNOME Shell 50
Instala con `bash install.sh`, cierra sesión y vuelve a entrar. Ejecuta `gnome-extensions enable chroma-shell@chromadesktop.local`. En Apariencia activa Colores de GNOME Shell y pulsa Guardar y aplicar. Los estilos son experimentales, no sustituyen el tema ni cambian la transparencia del dock. Para desactivar: `gnome-extensions disable chroma-shell@chromadesktop.local`. Diagnóstico: `gnome-extensions info chroma-shell@chromadesktop.local`.

## 1.3
Motor cromático con diversidad de matices e intensidad ajustable. Conserva la extensión Shell existente.
