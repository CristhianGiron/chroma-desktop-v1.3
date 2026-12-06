import Gio from 'gi://Gio';
import GLib from 'gi://GLib';
import St from 'gi://St';
import {Extension} from 'resource:///org/gnome/shell/extensions/extension.js';
export default class ChromaShell extends Extension {
    enable() {
        this._file = Gio.File.new_for_path(GLib.build_filenamev([GLib.get_user_config_dir(), 'chroma-desktop', 'shell.css']));
        this._monitor = this._file.get_parent().monitor_directory(Gio.FileMonitorFlags.NONE, null);
        this._monitor.connect('changed', (_m, f, other) => {
            if (f.equal(this._file) || other?.equal(this._file)) {
                if (this._timer) GLib.source_remove(this._timer);
                this._timer = GLib.timeout_add(GLib.PRIORITY_DEFAULT, 200, () => { this._timer = 0; this._reload(); return GLib.SOURCE_REMOVE; });
            }
        });
        this._reload();
    }
    _reload() {
        const theme = St.ThemeContext.get_for_stage(global.stage).get_theme();
        if (this._theme) this._theme.unload_stylesheet(this._file);
        this._theme = null;
        if (this._file.query_exists(null)) {
            try { theme.load_stylesheet(this._file); this._theme = theme; } catch (e) { console.error(`Chroma: ${e}`); }
        }
    }
    disable() {
        if (this._timer) GLib.source_remove(this._timer);
        this._timer = 0;
        this._monitor?.cancel(); this._monitor = null;
        if (this._theme) this._theme.unload_stylesheet(this._file);
        this._theme = null; this._file = null;
    }
}
