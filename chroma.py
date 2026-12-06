#!/usr/bin/python3
import argparse, colorsys, json, os, re, sys, time, fcntl
from pathlib import Path
from urllib.parse import urlparse, unquote
from PIL import Image, ImageOps
ROOT=Path(os.getenv('XDG_CONFIG_HOME',Path.home()/'.config'))/'chroma-desktop'
ROOT.mkdir(parents=True,exist_ok=True)
COLORS=dict(blue='#3584e4',teal='#2190a4',green='#3a944a',yellow='#c88800',orange='#ed5b00',red='#e62d42',pink='#d56199',purple='#9141ac',slate='#6f8396')
DEFAULT=dict(auto=True,custom=False,manual='',interval=15,shell=True,intensity=75)
def load():
    return DEFAULT | (json.loads((ROOT/'settings.json').read_text()) if (ROOT/'settings.json').exists() else {})
def save(c):
    p=ROOT/'settings.tmp'; p.write_text(json.dumps(c)); p.replace(ROOT/'settings.json')
def rgb(h): return tuple(int(h[i:i+2],16) for i in (1,3,5))
def hx(c): return '#%02x%02x%02x'%tuple(c)
def palette(path, intensity=75):
    strength=max(0,min(100,intensity))/100
    with Image.open(path) as im:
        im=ImageOps.exif_transpose(im).convert('RGB'); im.thumbnail((320,320))
        bins=[[] for _ in range(24)]
        for pixel in im.getdata():
            h,s,v=colorsys.rgb_to_hsv(*(x/255 for x in pixel))
            if s<.12 or v<.22: continue
            bins[int(h*24)%24].append((h,s,v))
    import math
    candidates=[]
    for group in bins:
        if len(group)<max(8,im.width*im.height*.0015): continue
        h=(math.atan2(sum(math.sin(x[0]*math.tau) for x in group),sum(math.cos(x[0]*math.tau) for x in group))/math.tau)%1
        s=sum(x[1] for x in group)/len(group); v=sum(x[2] for x in group)/len(group)
        score=len(group)**.55*(.35+s)*(.4+v)
        candidates.append((score,h,s,v))
    if not candidates: return '#8492a6',['#8492a6','#aab5c4','#66758a']
    selected=[]
    for item in sorted(candidates,reverse=True):
        if all(min(abs(item[1]-x[1]),1-abs(item[1]-x[1]))>=.075 for x in selected): selected.append(item)
        if len(selected)==6: break
    def vivid(item):
        _,h,s,v=item
        s=s*(1-strength)+max(.58,min(.85,s))*strength
        v=v*(1-strength)+max(.84,min(.98,v))*strength
        return hx(round(x*255) for x in colorsys.hsv_to_rgb(h,s,v))
    swatches=[vivid(x) for x in selected]
    return swatches[0],swatches
def gio():
    from gi.repository import Gio
    return Gio
def settings(schema): return gio().Settings.new(schema)
def wallpaper():
    b=settings('org.gnome.desktop.background'); i=settings('org.gnome.desktop.interface'); key='picture-uri-dark' if i.get_string('color-scheme')=='prefer-dark' else 'picture-uri'; uri=b.get_string(key) or b.get_string('picture-uri'); u=urlparse(uri)
    if u.scheme not in ('','file') or u.netloc not in ('','localhost'): raise ValueError('Fondo no local')
    return Path(unquote(u.path))
def native(): return settings('org.gnome.desktop.interface')
def backup():
    p=ROOT/'original.json'
    if not p.exists(): p.write_text(json.dumps({'accent':native().get_string('accent-color')}))
START='/* CHROMA START */'; END='/* CHROMA END */'
def css_path(version): return ROOT.parent/version/'gtk.css'
def strip(s): return re.sub(re.escape(START)+r'.*?'+re.escape(END)+r'\n?', '',s,flags=re.S)
def css_apply(color=None):
    for version in ('gtk-3.0','gtk-4.0'):
        p=css_path(version); old=p.read_text() if p.exists() else ''; clean=strip(old)
        if color:
            p.parent.mkdir(parents=True,exist_ok=True); r,g,b=rgb(color); lum=sum(w*((x/255/12.92) if x/255<=.04045 else ((x/255+.055)/1.055)**2.4) for w,x in zip((.2126,.7152,.0722),(r,g,b))); fg='#000000' if lum>.179 else '#ffffff'
            clean += ('\n' if clean and not clean.endswith('\n') else '')+f'{START}\n@define-color accent_color {color};\n@define-color accent_bg_color {color};\n@define-color accent_fg_color {fg};\n@define-color theme_selected_bg_color {color};\n@define-color theme_selected_fg_color {fg};\n{END}\n'
        if clean!=old: p.write_text(clean)
def shell_apply(color=None):
    p=ROOT/'shell.css'
    if not color:
        p.unlink(missing_ok=True); return
    r,g,b=rgb(color)
    lum=sum(w*((x/255/12.92) if x/255<=.04045 else ((x/255+.055)/1.055)**2.4) for w,x in zip((.2126,.7152,.0722),(r,g,b)))
    fg='#000000' if lum>.179 else '#ffffff'
    css=f""".quick-toggle:checked, .quick-menu-toggle .quick-toggle:checked, .quick-menu-toggle .quick-toggle-arrow:checked, .calendar-day:selected, .calendar-day:checked, .calendar-today, .button:default, .modal-dialog-linked-button:default {{ background-color: {color}; color: {fg}; }}
.slider {{ -barlevel-active-background-color: {color}; }}
.popup-menu-item:focus, .popup-menu-item:selected {{ background-color: rgba({r},{g},{b},0.28); }}
.quick-toggle:checked:hover {{ background-color: {color}; color: {fg}; }}
"""
    if p.exists() and p.read_text()==css: return
    tmp=ROOT/'shell.css.tmp'; tmp.write_text(css); tmp.replace(p)
def apply(c, dry=False):
    color,swatches=palette(wallpaper(), c.get("intensity",75)) if not c['manual'] else (c['manual'],[c['manual']]); assert re.fullmatch(r'#[0-9a-fA-F]{6}',color)
    n=native(); allowed=n.get_range('accent-color').unpack()[1]; choices={k:v for k,v in COLORS.items() if k in allowed}; chosen=min(choices,key=lambda k:sum((a-b)**2 for a,b in zip(rgb(color),rgb(choices[k]))))
    if not dry:
        backup(); n.set_string('accent-color',chosen); css_apply(color if c['custom'] else None); shell_apply(color if c['shell'] else None)
    return color,swatches,chosen
def restore():
    c=load(); c['auto']=False; save(c); css_apply(); shell_apply(); p=ROOT/'original.json'
    if p.exists(): native().set_string('accent-color',json.loads(p.read_text())['accent']); p.unlink()
def daemon():
    with (ROOT/'daemon.lock').open('w') as lock:
        try: fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        except BlockingIOError: return
        last=None
        while True:
            try:
                c=load(); p=wallpaper() if not c['manual'] else None; sig=(json.dumps(c,sort_keys=True),str(p),p.stat().st_mtime_ns if p else 0)
                if c['auto'] and sig!=last: apply(c); last=sig
                if not c['auto']: last=None
            except Exception as e: print(e,file=sys.stderr,flush=True)
            time.sleep(15)
def gui():
    import gi
    gi.require_version('Gtk','4.0'); gi.require_version('Adw','1')
    from gi.repository import Gtk,Adw
    app=Adw.Application(application_id='io.github.chromadesktop.App')
    def activate(app):
        c=load(); w=Adw.ApplicationWindow(application=app,title='Chroma Desktop 1.3',default_width=620,default_height=650)
        outer=Gtk.Box(orientation=Gtk.Orientation.VERTICAL); header=Adw.HeaderBar(); outer.append(header); w.set_content(outer)
        stack=Adw.ViewStack(); switcher=Adw.ViewSwitcher(stack=stack); header.set_title_widget(switcher); outer.append(stack); stack.set_vexpand(True)
        about=Gtk.Button(icon_name='help-about-symbolic',tooltip_text='Acerca de Chroma Desktop'); header.pack_end(about)
        def show_about(_):
            dialog=Adw.AboutDialog(application_name='Chroma Desktop',application_icon='io.github.chromadesktop.App',version='1.3.0',comments='Colores dinámicos para GNOME a partir del fondo de pantalla. Desarrollado con Python, GTK4 y Libadwaita.')
            dialog.present(w)
        about.connect('clicked',show_about)
        def page(name,title,icon):
            scroll=Gtk.ScrolledWindow(); scroll.set_policy(Gtk.PolicyType.NEVER,Gtk.PolicyType.AUTOMATIC)
            content=Gtk.Box(orientation=Gtk.Orientation.VERTICAL,spacing=14,margin_top=24,margin_bottom=24,margin_start=24,margin_end=24)
            scroll.set_child(content); stack.add_titled_with_icon(scroll,name,title,icon); return content
        box=page('appearance','Apariencia','preferences-desktop-theme-symbolic')
        info=page('information','Información','dialog-information-symbolic')
        heading=Gtk.Label(label='Chroma Desktop 1.3.0'); heading.add_css_class('title-1'); info.append(heading)
        description=Gtk.Label(label='Python · GTK4 · Libadwaita\nPersonalización dinámica de GNOME. Los estilos GTK personalizados son experimentales.',wrap=True,xalign=0); info.append(description)
        commands=Adw.PreferencesGroup(title='Comandos útiles',description='Copia los comandos y ejecútalos en una terminal. No se ejecutan desde esta pantalla.'); info.append(commands)
        for title,cmd in [
            ('Instalar dependencias','sudo apt install python3-gi python3-pil gir1.3-gtk-4.0 gir1.3-adw-1'),
            ('Instalar o actualizar (desde la carpeta extraída)','bash install.sh'),
            ('Abrir aplicación','~/.local/bin/chroma-desktop'),
            ('Simular colores','~/.local/bin/chroma-desktop --dry-run'),
            ('Aplicar una vez','~/.local/bin/chroma-desktop --once'),
            ('Restaurar apariencia','~/.local/bin/chroma-desktop --restore'),
            ('Activar extensión Shell','gnome-extensions enable chroma-shell@chromadesktop.local'),
            ('Desactivar extensión Shell','gnome-extensions disable chroma-shell@chromadesktop.local'),
            ('Consultar registro','cat ~/.local/share/chroma-desktop/daemon.log'),
            ('Desinstalar','bash ~/.local/share/chroma-desktop/uninstall.sh')]:
            row=Adw.ActionRow(title=title); row.set_subtitle(cmd); row.set_subtitle_selectable(True)
            copy=Gtk.Button(icon_name='edit-copy-symbolic',tooltip_text='Copiar comando',valign=Gtk.Align.CENTER); copy.add_css_class('flat')
            def copy_command(button,command=cmd):
                button.get_clipboard().set(command); button.set_icon_name('emblem-ok-symbolic')
            copy.connect('clicked',copy_command); row.add_suffix(copy); commands.add(row)
        note=Gtk.Label(label='La desinstalación restaura el acento original y retira los estilos de Chroma. No elimina tus extensiones ni tus fondos.',wrap=True,xalign=0); note.add_css_class('dim-label'); info.append(note)
        title=Gtk.Label(label='Tu escritorio, tus colores'); title.add_css_class('title-1'); box.append(title)
        status=Gtk.Label(wrap=True); sw=Gtk.Box(spacing=8,homogeneous=True); box.append(sw)
        group=Adw.PreferencesGroup(title='Personalización'); box.append(group)
        auto=Adw.SwitchRow(title='Modo automático',subtitle='Actualiza cada 15 segundos si cambia el fondo',active=c['auto']); group.add(auto)
        custom=Adw.SwitchRow(title='Acento GTK personalizado',subtitle='Experimental; algunas apps requieren reinicio',active=c['custom']); group.add(custom)
        shell=Adw.SwitchRow(title='Colores de GNOME Shell',subtitle='Ajustes rápidos y menús (extensión experimental)',active=c['shell']); group.add(shell)
        intensity=Adw.SpinRow.new_with_range(0,100,5); intensity.set_title('Intensidad cromática'); intensity.set_subtitle('0 = natural · 100 = vibrante'); intensity.set_value(c['intensity']); group.add(intensity)
        entry=Adw.EntryRow(title='Color manual HEX (vacío = fondo)'); entry.set_text(c['manual']); group.add(entry)
        def config():
            v=entry.get_text().strip();
            if v and not re.fullmatch(r'#[0-9a-fA-F]{6}',v): raise ValueError('Usa un color como #3584e4')
            return DEFAULT|dict(auto=auto.get_active(),custom=custom.get_active(),shell=shell.get_active(),manual=v,intensity=int(intensity.get_value()))
        def refresh(do=False):
            try:
                cfg=config(); result=apply(cfg,not do)
                if do: save(cfg)
                color,colors,name=result
                while sw.get_first_child(): sw.remove(sw.get_first_child())
                for col in colors:
                    label=Gtk.Label(); label.set_markup(f'<span background="{col}" foreground="{col}">████</span>\n{col}'); sw.append(label)
                status.set_text(f'Acento: {color} · GNOME: {name}'+(' · Aplicado' if do else ' · Vista previa'))
            except Exception as e: status.set_text(str(e))
        for label,fn in [('Actualizar vista previa',lambda:refresh()),('Guardar y aplicar',lambda:refresh(True)),('Restaurar apariencia original',lambda: reset())]:
            b=Gtk.Button(label=label); b.connect('clicked',lambda _,f=fn:f()); box.append(b)
        def reset():
            try: restore(); auto.set_active(False); status.set_text('Apariencia restaurada; modo automático pausado.')
            except Exception as e: status.set_text(str(e))
        box.append(status); intensity.connect('notify::value',lambda *_:refresh()); refresh(); w.present()
    app.connect('activate',activate); app.run([])
if __name__=='__main__':
    p=argparse.ArgumentParser(); g=p.add_mutually_exclusive_group();
    for flag in ('daemon','once','dry-run','restore'): g.add_argument('--'+flag,action='store_true')
    a=p.parse_args()
    if a.daemon: daemon()
    elif a.restore: restore()
    elif a.once or a.dry_run: print(apply(load(),a.dry_run))
    else: gui()
