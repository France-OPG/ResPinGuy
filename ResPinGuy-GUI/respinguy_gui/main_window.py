#!/usr/bin/env python3
"""Fenêtre principale de ResPinGuy (configuration et build)."""

from __future__ import annotations

import os
import platform
import subprocess
import sys
import tempfile
import time
from pathlib import Path

import gi

gi.require_version("Gtk", "3.0")
from gi.repository import GLib, Gtk  # noqa: E402

from . import common, i18n  # noqa: E402

DEFAULT_NAME = "ResPinGuy-Custom"
DEFAULT_OUT = "/home/ResPinGuy"
DEFAULT_ROOTDIR = "bin boot etc home lib lib64 opt root sbin srv usr var"
DEFAULT_INSTALLER_NAME = "Installer l'OS"


class ProcessDialog(Gtk.Dialog):
    """Affiche la sortie d'une commande longue sans bloquer l'interface."""

    def __init__(self, parent, title: str, cmd: list[str], env: dict | None = None,
                 on_done=None, lang: str = "fr"):
        super().__init__(title=title, transient_for=parent, modal=True)
        self.lang = lang
        self.set_default_size(900, 560)
        self.close_button = self.add_button(i18n.tr(lang, "common.close"),
                                            Gtk.ResponseType.CLOSE)
        self.close_button.set_sensitive(False)
        self.connect("delete-event", self._on_delete)
        self.on_done = on_done
        self.rc: int | None = None
        self.log_path = Path(f"/tmp/respinguy-gui-tool-{os.getpid()}-{int(time.time())}.log")
        self.log_text = ""
        self._fh = open(self.log_path, "wb")
        child_env = os.environ.copy()
        if env:
            child_env.update(env)
        try:
            self.proc = subprocess.Popen(
                cmd,
                stdin=subprocess.DEVNULL,
                stdout=self._fh,
                stderr=subprocess.STDOUT,
                env=child_env,
                close_fds=True,
            )
        except OSError as exc:
            self._fh.close()
            self.rc = 1
            self.proc = None
            common.show_error(parent, title, str(exc))

        area = self.get_content_area()
        self.progress = Gtk.ProgressBar()
        self.progress.set_pulse_step(0.08)
        area.pack_start(self.progress, False, False, 0)
        self.status = Gtk.Label(label=i18n.tr(lang, "common.running"), xalign=0)
        area.pack_start(self.status, False, False, 0)
        view = Gtk.TextView()
        view.set_editable(False)
        view.set_monospace(True)
        self.buffer = view.get_buffer()
        scrolled = Gtk.ScrolledWindow()
        scrolled.set_hexpand(True)
        scrolled.set_vexpand(True)
        scrolled.add(view)
        area.pack_start(scrolled, True, True, 0)
        self.show_all()
        if self.proc is not None:
            GLib.timeout_add(250, self._poll)
        else:
            self._finish()

    def _poll(self) -> bool:
        if self.proc is None:
            return False
        self.progress.pulse()
        text = common.tail_text(self.log_path, 200)
        if text != self.log_text:
            self.log_text = text
            self.buffer.set_text(text)
        if self.proc.poll() is None:
            return True
        self.rc = self.proc.returncode
        self._finish()
        return False

    def _finish(self):
        try:
            self._fh.close()
        except OSError:
            pass
        self.close_button.set_sensitive(True)
        self.progress.set_fraction(1.0)
        if self.rc == 0:
            self.status.set_markup(
                f"<span foreground='#73ba25'>"
                f"{GLib.markup_escape_text(i18n.tr(self.lang, 'common.done'))}</span>"
            )
        else:
            self.status.set_markup(
                f"<span foreground='#ee0000'>"
                f"{GLib.markup_escape_text(i18n.tr(self.lang, 'common.failed', rc=self.rc))}"
                f"</span>"
            )
        if self.on_done:
            self.on_done(self.rc, self.log_path)

    def _on_delete(self, *_args):
        if self.proc is not None and self.proc.poll() is None:
            return True
        return False


class AdvancedDialog(Gtk.Dialog):
    """Noyau, initrd, dossiers et gestion avancée de /home."""

    def __init__(self, parent, cfg: dict[str, str], lang: str = "fr"):
        self.lang = lang
        super().__init__(title=self.tr("adv.title"), transient_for=parent, modal=True)
        self.set_default_size(880, 720)
        self.add_button(self.tr("common.cancel"), Gtk.ResponseType.CANCEL)
        self.add_button(self.tr("common.save"), Gtk.ResponseType.OK)
        self.set_default_response(Gtk.ResponseType.OK)
        self.cfg = dict(cfg)

        area = self.get_content_area()
        area.set_border_width(18)
        area.set_spacing(10)

        intro = Gtk.Label(xalign=0)
        intro.set_markup(
            f"<span size='large' weight='bold'>"
            f"{GLib.markup_escape_text(self.tr('adv.title'))}</span>\n"
            f"{GLib.markup_escape_text(self.tr('adv.intro'))}"
        )
        intro.set_line_wrap(True)
        area.pack_start(intro, False, False, 0)

        grid = Gtk.Grid(column_spacing=12, row_spacing=9)
        grid.set_hexpand(True)

        def add_row(row: int, label: str, widget: Gtk.Widget):
            lab = Gtk.Label(label=label, xalign=0)
            grid.attach(lab, 0, row, 1, 1)
            grid.attach(widget, 1, row, 1, 1)

        self.kernel_entry = Gtk.Entry()
        self.kernel_entry.set_hexpand(True)
        self.kernel_entry.set_text(cfg.get("kernel", ""))
        add_row(0, self.tr("adv.kernel"), self.kernel_entry)

        self.vmlinuz_entry = Gtk.Entry()
        self.vmlinuz_entry.set_hexpand(True)
        self.vmlinuz_entry.set_text(cfg.get("vmlinuz", ""))
        add_row(1, self.tr("adv.vmlinuz"), self.vmlinuz_entry)

        self.initrd_entry = Gtk.Entry()
        self.initrd_entry.set_hexpand(True)
        self.initrd_entry.set_text(cfg.get("initrd", ""))
        add_row(2, self.tr("adv.initrd"), self.initrd_entry)

        self.rootdir_entry = Gtk.Entry()
        self.rootdir_entry.set_hexpand(True)
        self.rootdir_entry.set_text(cfg.get("rootdir", DEFAULT_ROOTDIR))
        add_row(3, self.tr("adv.rootdir"), self.rootdir_entry)

        self.mode_combo = Gtk.ComboBoxText()
        self.mode_combo.append("none", self.tr("adv.mode_none"))
        self.mode_combo.append("iso", self.tr("adv.mode_iso"))
        self.mode_combo.append("pers", self.tr("adv.mode_pers"))
        self.mode_combo.set_active_id(cfg.get("mode", "none"))
        self.mode_combo.connect("changed", self._on_mode_changed)
        add_row(4, self.tr("adv.mode"), self.mode_combo)

        self.home_entry = Gtk.Entry()
        self.home_entry.set_hexpand(True)
        self.home_entry.set_text(cfg.get("home", "") or common.session_home())
        add_row(5, self.tr("adv.home"), self.home_entry)

        self.installer_entry = Gtk.Entry()
        self.installer_entry.set_hexpand(True)
        self.installer_entry.set_text(
            cfg.get("installer_name") or DEFAULT_INSTALLER_NAME
        )
        self.installer_entry.set_tooltip_text(self.tr("adv.installer_hint"))
        add_row(6, self.tr("adv.installer_name"), self.installer_entry)

        icon_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=6)
        self.installer_icon_chooser = self._image_chooser()
        icon_path = cfg.get("installer_icon") or ""
        if icon_path and Path(icon_path).is_file():
            self.installer_icon_chooser.set_filename(icon_path)
        icon_reset = Gtk.Button(label=self.tr("adv.reset"))
        icon_reset.set_tooltip_text(self.tr("adv.installer_icon_hint"))
        icon_reset.connect(
            "clicked", lambda *_: self.installer_icon_chooser.unselect_all()
        )
        icon_box.pack_start(self.installer_icon_chooser, True, True, 0)
        icon_box.pack_start(icon_reset, False, False, 0)
        add_row(7, self.tr("adv.installer_icon"), icon_box)

        boot_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=6)
        self.boot_image_chooser = self._image_chooser(boot=True)
        boot_path = cfg.get("boot_image") or ""
        if boot_path and Path(boot_path).is_file():
            self.boot_image_chooser.set_filename(boot_path)
        boot_system = Gtk.Button(label=self.tr("adv.boot_system"))
        boot_system.set_tooltip_text(self.tr("adv.boot_image_hint"))
        boot_system.connect("clicked", self._on_detect_boot_image)
        boot_reset = Gtk.Button(label=self.tr("adv.reset"))
        boot_reset.connect(
            "clicked", lambda *_: self.boot_image_chooser.unselect_all()
        )
        boot_box.pack_start(self.boot_image_chooser, True, True, 0)
        boot_box.pack_start(boot_system, False, False, 0)
        boot_box.pack_start(boot_reset, False, False, 0)
        add_row(8, self.tr("adv.boot_image"), boot_box)

        area.pack_start(grid, False, False, 0)

        detect = Gtk.Button(label=self.tr("adv.detect"))
        detect.connect("clicked", self._on_detect)
        area.pack_start(detect, False, False, 0)

        self.info = Gtk.Label(xalign=0)
        self.info.set_line_wrap(True)
        self.info.set_markup(
            f"<span size='small'>{GLib.markup_escape_text(self.tr('adv.hint'))}</span>"
        )
        area.pack_start(self.info, False, False, 0)

        self._on_mode_changed()
        self.show_all()

    def tr(self, key: str, **kwargs) -> str:
        return i18n.tr(self.lang, key, **kwargs)

    def _on_mode_changed(self, *_args):
        self.home_entry.set_sensitive((self.mode_combo.get_active_id() or "none") != "none")

    def _on_detect(self, *_args):
        try:
            data = common.detect_kernel()
        except Exception as exc:  # noqa: BLE001
            common.show_error(self, self.tr("adv.title"),
                              self.tr("errors.config_read", detail=exc))
            return
        if data.get("KERNEL"):
            self.kernel_entry.set_text(data["KERNEL"])
        if data.get("VMLINUZ"):
            self.vmlinuz_entry.set_text(data["VMLINUZ"])
        if data.get("INITRD"):
            self.initrd_entry.set_text(data["INITRD"])
        distro = data.get("RPG_DISTRO_NAME") or data.get("RPG_DISTRO_ID") or "?"
        text = self.tr(
            "adv.info",
            distro=distro,
            kernel=data.get("KERNEL", "?"),
            vmlinuz=data.get("VMLINUZ", "?"),
            initrd=data.get("INITRD", "?"),
        )
        self.info.set_markup(
            f"<span size='small'>{GLib.markup_escape_text(text)}</span>"
        )

    def _image_chooser(self, boot: bool = False) -> Gtk.FileChooserButton:
        chooser = Gtk.FileChooserButton(
            title=self.tr("adv.choose_image"),
            action=Gtk.FileChooserAction.OPEN,
        )
        chooser.set_hexpand(True)
        image_filter = Gtk.FileFilter()
        image_filter.set_name(self.tr("adv.images"))
        patterns = ["*.png", "*.jpg", "*.jpeg"]
        if not boot:
            patterns += ["*.svg", "*.webp"]
        for pattern in patterns:
            image_filter.add_pattern(pattern)
        chooser.add_filter(image_filter)
        return chooser

    @staticmethod
    def _chooser_path(chooser) -> str:
        path = chooser.get_filename() or ""
        return path if path and Path(path).is_file() else ""

    def _on_detect_boot_image(self, *_args):
        path = common.detect_grub_background()
        if path:
            self.boot_image_chooser.set_filename(path)
        else:
            common.show_error(
                self, self.tr("adv.boot_image"), self.tr("errors.grub_image")
            )

    def get_config(self) -> dict[str, str]:
        cfg = dict(self.cfg)
        cfg.update(
            kernel=self.kernel_entry.get_text().strip(),
            vmlinuz=self.vmlinuz_entry.get_text().strip(),
            initrd=self.initrd_entry.get_text().strip(),
            rootdir=self.rootdir_entry.get_text().strip(),
            mode=self.mode_combo.get_active_id() or "none",
            home=self.home_entry.get_text().strip(),
            installer_name=(
                self.installer_entry.get_text().strip() or DEFAULT_INSTALLER_NAME
            ),
            installer_icon=self._chooser_path(self.installer_icon_chooser),
            boot_image=self._chooser_path(self.boot_image_chooser),
        )
        return cfg


class LanguageDialog(Gtk.Dialog):
    def __init__(self, parent, current: str, lang: str = "fr"):
        self.lang = lang
        super().__init__(title=self.tr("lang.title"), transient_for=parent, modal=True)
        self.set_default_size(460, 220)
        self.add_button(self.tr("common.cancel"), Gtk.ResponseType.CANCEL)
        self.add_button(self.tr("common.save"), Gtk.ResponseType.OK)
        self.set_default_response(Gtk.ResponseType.OK)
        area = self.get_content_area()
        area.set_border_width(18)
        area.set_spacing(10)
        label = Gtk.Label(xalign=0)
        label.set_markup(
            f"<span size='large' weight='bold'>"
            f"{GLib.markup_escape_text(self.tr('lang.label'))}</span>\n"
            f"{GLib.markup_escape_text(self.tr('lang.hint'))}"
        )
        label.set_line_wrap(True)
        area.pack_start(label, False, False, 0)
        self.combo = Gtk.ComboBoxText()
        for code, name in common.LANG_NAMES.items():
            self.combo.append(code, name)
        self.combo.set_active_id(current if current in common.LANG_NAMES else "fr")
        area.pack_start(self.combo, False, False, 0)
        self.show_all()

    def tr(self, key: str, **kwargs) -> str:
        return i18n.tr(self.lang, key, **kwargs)

    def get_lang(self) -> str:
        return self.combo.get_active_id() or "fr"


class MainWindow(Gtk.ApplicationWindow):
    def __init__(self, app=None):
        super().__init__(application=app) if app else super().__init__()
        self.set_title(f"ResPinGuy {common.read_version()}")
        self.set_default_size(700, 460)
        self.set_size_request(640, 400)
        self.set_position(Gtk.WindowPosition.CENTER)
        self.set_icon_name("respinguy")

        self.build_proc: subprocess.Popen | None = None
        self.build_log: Path | None = None
        self.build_status: Path | None = None
        self.build_log_text = ""
        self.build_running = False
        self.build_cancelled = False
        self.build_cancel_file: Path | None = None
        self.build_fh = None
        self.build_log_offset = 0
        self.build_scrolled: Gtk.ScrolledWindow | None = None
        self.cfg: dict[str, str] = {}
        self.lang = "fr"
        try:
            early_cfg = common.read_config()
            self.lang = early_cfg.get("lang", "fr")
        except Exception:  # noqa: BLE001
            pass
        self.connect("delete-event", self._on_delete)

        header = Gtk.HeaderBar()
        header.set_show_close_button(True)
        header.props.title = "ResPinGuy"
        header.props.subtitle = self.tr("version", version=common.read_version())
        if os.geteuid() == 0:
            header.props.subtitle += f" — {self.tr('admin')}"

        self.gear = Gtk.MenuButton()
        self.gear.set_tooltip_text(self.tr("menu.tooltip"))
        theme = Gtk.IconTheme.get_default()
        if theme is not None and theme.has_icon("emblem-system-symbolic"):
            image = Gtk.Image.new_from_icon_name("emblem-system-symbolic", Gtk.IconSize.BUTTON)
            self.gear.set_image(image)
            self.gear.set_always_show_image(True)
        else:
            self.gear.add(Gtk.Label(label="⚙"))
        self.gear.set_popover(self._build_gear_menu())
        header.pack_start(self.gear)
        self.set_titlebar(header)

        root = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
        self.config_box = self._build_config_page()
        self.build_box = self._build_build_page()
        root.pack_start(self.config_box, False, False, 0)
        root.pack_start(
            Gtk.Separator(orientation=Gtk.Orientation.HORIZONTAL), False, False, 0
        )
        root.pack_start(self.build_box, True, True, 0)
        self.add(root)

        self.show_all()
        self.load_config()
        GLib.idle_add(self._prime_sudo)

    def _prime_sudo(self):
        if os.geteuid() == 0:
            self.status_label.set_markup(
                f"<span foreground='#73ba25'>"
                f"{GLib.markup_escape_text(self.tr('elev.root'))}</span>"
            )
            return False
        state = common.prime_sudo(self, self.lang)
        if state == "pkexec":
            self.status_label.set_markup(
                f"<span foreground='#ffb516'>"
                f"{GLib.markup_escape_text(self.tr('elev.pkexec'))}</span>"
            )
        elif state == "none":
            self.status_label.set_markup(
                f"<span foreground='#ee0000'>"
                f"{GLib.markup_escape_text(self.tr('elev.none'))}</span>"
            )
        elif state == "cancelled":
            self.status_label.set_markup(
                f"<span foreground='#ffb516'>"
                f"{GLib.markup_escape_text(self.tr('elev.cancelled'))}</span>"
            )
        return False

    # ------------------------------------------------------------------ menu

    def tr(self, key: str, **kwargs) -> str:
        return i18n.tr(self.lang, key, **kwargs)

    def _build_gear_menu(self) -> Gtk.Popover:
        popover = Gtk.Popover()
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=2)
        box.set_border_width(6)

        def add(label: str, callback):
            item = Gtk.ModelButton(text=label)
            item.connect("clicked", lambda *_: (popover.popdown(), callback()))
            box.pack_start(item, False, False, 0)

        add(self.tr("menu.advanced"), self.open_advanced)
        add(self.tr("menu.languages"), self.open_languages)
        box.pack_start(
            Gtk.Separator(orientation=Gtk.Orientation.HORIZONTAL), False, False, 4
        )
        add(self.tr("menu.deps"), self.run_dependencies)
        add(self.tr("menu.update"), self.run_update)
        add(self.tr("menu.remove"), self.run_remove)

        box.show_all()
        popover.add(box)
        popover.set_visible(False)
        return popover

    def open_advanced(self):
        cfg = self._collect_config()
        dialog = AdvancedDialog(self, cfg, self.lang)
        response = dialog.run()
        if response == Gtk.ResponseType.OK:
            new_cfg = dialog.get_config()
            new_cfg["name"] = cfg["name"]
            new_cfg["out"] = cfg["out"]
            self.cfg = new_cfg
            self._apply_cfg(new_cfg)
            if self.save_config(False):
                self.status_label.set_markup(
                    f"<span foreground='#73ba25'>{self.tr('adv.saved')}</span>"
                )
        dialog.destroy()

    def open_languages(self):
        current = self.cfg.get("lang", "fr")
        dialog = LanguageDialog(self, current, self.lang)
        changed = False
        if dialog.run() == Gtk.ResponseType.OK:
            new_lang = dialog.get_lang()
            if new_lang != current:
                self.cfg["lang"] = new_lang
                cfg = self._collect_config()
                try:
                    common.write_config(cfg)
                except Exception as exc:  # noqa: BLE001
                    common.show_error(self, self.tr("lang.title"),
                                      self.tr("errors.save", detail=exc))
                else:
                    self.cfg = cfg
                    changed = True
        dialog.destroy()
        if changed:
            self._restart_gui()

    def _restart_gui(self):
        python = sys.executable or "/usr/bin/python3"
        os.execv(python, [python, "-m", "respinguy_gui.main"])

    def _confirm(self, title: str, text: str) -> bool:
        dialog = Gtk.MessageDialog(
            transient_for=self,
            modal=True,
            message_type=Gtk.MessageType.WARNING,
            buttons=Gtk.ButtonsType.YES_NO,
            text=title,
        )
        dialog.format_secondary_text(text)
        response = dialog.run()
        dialog.destroy()
        return response == Gtk.ResponseType.YES

    def run_dependencies(self):
        if not common.elevated_available():
            common.show_error(self, self.tr("deps.title"), self.tr("elev.none"))
            return
        cmd = common.elevated_prefix() + ["/usr/bin/respinguy", "-dep"]

        def done(rc, log_path):
            if rc == 0:
                common.show_info(self, self.tr("deps.title"), self.tr("deps.done"))
            else:
                common.show_error(
                    self, self.tr("deps.title"),
                    self.tr("deps.fail", rc=rc) + "\n\n" + common.tail_text(log_path, 20),
                )

        dialog = ProcessDialog(self, self.tr("deps.title"), cmd, on_done=done,
                               lang=self.lang)
        dialog.run()
        dialog.destroy()

    def run_update(self):
        if not self._confirm(self.tr("update.title"), self.tr("update.confirm")):
            return
        if not common.elevated_available():
            common.show_error(self, self.tr("update.title"), self.tr("elev.none"))
            return
        cmd = common.elevated_prefix() + ["/usr/bin/respinguy", "-up"]

        def done(rc, log_path):
            if rc == 0:
                common.show_info(self, self.tr("update.title"), self.tr("update.done"))
            else:
                common.show_error(
                    self, self.tr("update.title"),
                    self.tr("update.fail", rc=rc) + "\n\n" + common.tail_text(log_path, 20),
                )

        dialog = ProcessDialog(self, self.tr("update.title"), cmd, on_done=done,
                               lang=self.lang)
        dialog.run()
        dialog.destroy()

    def run_remove(self):
        if not self._confirm(self.tr("remove.title"), self.tr("remove.confirm")):
            return
        if not common.elevated_available():
            common.show_error(self, self.tr("remove.title"), self.tr("elev.none"))
            return
        cmd = common.elevated_prefix() + ["env", "RPG_YES=1", "/usr/bin/respinguy", "-rm"]
        self._remove_ok = False

        def done(rc, log_path):
            if rc == 0:
                self._remove_ok = True
            else:
                common.show_error(
                    self, self.tr("remove.title"),
                    self.tr("remove.fail", rc=rc) + "\n\n" + common.tail_text(log_path, 20),
                )

        dialog = ProcessDialog(self, self.tr("remove.title"), cmd, on_done=done,
                               lang=self.lang)
        dialog.run()
        dialog.destroy()
        if self._remove_ok:
            common.show_info(self, self.tr("remove.title"), self.tr("remove.done"))
            self.destroy()

    # ------------------------------------------------------------------ config

    def _build_config_page(self) -> Gtk.Widget:
        outer = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=12)
        outer.set_border_width(24)

        intro = Gtk.Label(xalign=0)
        intro.set_markup(
            f"<span size='large' weight='bold'>"
            f"{GLib.markup_escape_text(self.tr('config.title'))}</span>\n"
            f"{GLib.markup_escape_text(self.tr('config.hint'))}"
        )
        intro.set_line_wrap(True)
        outer.pack_start(intro, False, False, 0)

        grid = Gtk.Grid(column_spacing=14, row_spacing=10)
        grid.set_hexpand(True)

        def add_row(row: int, label: str, widget: Gtk.Widget):
            lab = Gtk.Label(label=label, xalign=0)
            grid.attach(lab, 0, row, 1, 1)
            grid.attach(widget, 1, row, 1, 1)

        self.name_entry = Gtk.Entry()
        self.name_entry.set_hexpand(True)
        self.name_entry.set_text(DEFAULT_NAME)
        add_row(0, self.tr("config.name"), self.name_entry)

        self.out_entry = Gtk.Entry()
        self.out_entry.set_hexpand(True)
        self.out_entry.set_text(DEFAULT_OUT)
        add_row(1, self.tr("config.out"), self.out_entry)

        self.kernel_label = Gtk.Label(xalign=0)
        add_row(2, self.tr("config.kernel"), self.kernel_label)

        self.arch_label = Gtk.Label(xalign=0)
        add_row(3, self.tr("config.arch"), self.arch_label)

        home_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=10)
        self.home_switch = Gtk.Switch()
        self.home_switch.connect("notify::active", self._on_home_switch)
        self.home_state = Gtk.Label(label=self.tr("config.no"), xalign=0)
        home_box.pack_start(self.home_switch, False, False, 0)
        home_box.pack_start(self.home_state, False, False, 0)
        add_row(4, self.tr("config.home"), home_box)

        outer.pack_start(grid, False, False, 0)

        buttons = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=10)
        self.build_now = Gtk.Button(label=self.tr("config.save_build"))
        self.build_now.get_style_context().add_class("suggested-action")
        self.build_now.connect("clicked", lambda *_: self._on_build_clicked())
        self.save_button = Gtk.Button(label=self.tr("config.save"))
        self.save_button.connect("clicked", lambda *_: self.save_config(True))
        self.reset_button = Gtk.Button(label=self.tr("config.reload"))
        self.reset_button.connect("clicked", lambda *_: self.load_config())
        buttons.pack_end(self.build_now, False, False, 0)
        buttons.pack_end(self.save_button, False, False, 0)
        buttons.pack_end(self.reset_button, False, False, 0)
        outer.pack_start(buttons, False, False, 0)

        self.status_label = Gtk.Label(xalign=0)
        outer.pack_start(self.status_label, False, False, 0)
        return outer

    def _on_home_switch(self, switch, _param):
        self.home_state.set_text(self.tr("config.yes") if switch.get_active()
                                 else self.tr("config.no"))

    def _apply_cfg(self, cfg: dict[str, str]):
        self.cfg = cfg
        self.kernel_label.set_text(cfg.get("kernel") or self.tr("build.unknown"))
        self.arch_label.set_text(cfg.get("arch") or platform.machine())
        self.home_switch.set_active(cfg.get("mode", "none") != "none")
        self._on_home_switch(self.home_switch, None)
        self._refresh_summary()

    def load_config(self):
        try:
            cfg = common.read_config()
        except Exception as exc:  # noqa: BLE001
            common.show_error(self, self.tr("config.title"),
                              self.tr("errors.config_read", detail=exc))
            cfg = {}
        self.cfg = cfg
        self.lang = cfg.get("lang", self.lang)
        self.name_entry.set_text(cfg.get("name") or DEFAULT_NAME)
        self.out_entry.set_text(cfg.get("out") or DEFAULT_OUT)
        self.cfg.setdefault("kernel", "")
        self.cfg.setdefault("arch", platform.machine())
        self.cfg.setdefault("vmlinuz", "")
        self.cfg.setdefault("initrd", "")
        self.cfg.setdefault("rootdir", DEFAULT_ROOTDIR)
        self.cfg.setdefault("mode", "none")
        self.cfg.setdefault("home", "")
        self.cfg.setdefault("lang", "fr")
        self.cfg.setdefault("installer_name", DEFAULT_INSTALLER_NAME)
        self.cfg.setdefault("installer_icon", "")
        self.cfg.setdefault("boot_image", "")
        if not self.cfg.get("kernel") or not self.cfg.get("vmlinuz"):
            try:
                data = common.detect_kernel()
            except Exception:  # noqa: BLE001
                data = {}
            for key, src in (("kernel", "KERNEL"), ("vmlinuz", "VMLINUZ"),
                             ("initrd", "INITRD"), ("arch", "ARCH")):
                if not self.cfg.get(key) and data.get(src):
                    self.cfg[key] = data[src]
        self._apply_cfg(self.cfg)
        self.status_label.set_text("")

    def _collect_config(self) -> dict[str, str]:
        cfg = dict(self.cfg)
        cfg["name"] = self.name_entry.get_text().strip() or DEFAULT_NAME
        cfg["out"] = self.out_entry.get_text().strip() or DEFAULT_OUT
        cfg.setdefault("arch", platform.machine())
        cfg.setdefault("rootdir", DEFAULT_ROOTDIR)
        cfg.setdefault("kernel", "")
        cfg.setdefault("vmlinuz", "")
        cfg.setdefault("initrd", "")
        cfg.setdefault("lang", "fr")
        cfg.setdefault("installer_name", DEFAULT_INSTALLER_NAME)
        cfg.setdefault("installer_icon", "")
        cfg.setdefault("boot_image", "")

        old_mode = cfg.get("mode", "none")
        if self.home_switch.get_active():
            cfg["mode"] = "pers" if old_mode == "pers" else "iso"
            cfg["home"] = cfg.get("home") or common.session_home()
        else:
            cfg["mode"] = "none"
            cfg["home"] = ""
        return cfg

    @staticmethod
    def _valid_outdir(path: str) -> bool:
        if not path.startswith("/") or "/../" in f"/{path}/":
            return False
        exact = {
            "/", "/bin", "/boot", "/dev", "/etc", "/home", "/lib", "/lib64",
            "/opt", "/proc", "/root", "/run", "/sbin", "/srv", "/sys",
            "/tmp", "/usr", "/var", "/mnt", "/media",
        }
        if path in exact:
            return False
        for prefix in ("/bin", "/boot", "/dev", "/etc", "/lib", "/lib64",
                       "/proc", "/run", "/sbin", "/sys", "/usr"):
            if path.startswith(prefix + "/"):
                return False
        return True

    def save_config(self, feedback: bool = False) -> bool:
        cfg = self._collect_config()
        if not cfg["name"]:
            common.show_error(self, self.tr("config.title"), self.tr("errors.name"))
            return False
        if "/" in cfg["name"] or "\\" in cfg["name"]:
            common.show_error(self, self.tr("config.title"), self.tr("errors.name_slash"))
            return False
        if not self._valid_outdir(cfg["out"]):
            common.show_error(self, self.tr("config.title"), self.tr("errors.out"))
            return False
        rootdirs = cfg["rootdir"].split()
        if not rootdirs or any("/" in item or item in (".", "..") for item in rootdirs):
            common.show_error(self, self.tr("config.title"), self.tr("errors.rootdir"))
            return False
        if not cfg["kernel"]:
            common.show_error(self, self.tr("config.kernel"), self.tr("errors.kernel"))
            return False
        if not cfg["vmlinuz"] or not Path(cfg["vmlinuz"]).is_file():
            common.show_error(self, self.tr("config.kernel"), self.tr("errors.vmlinuz"))
            return False
        if cfg.get("initrd") and not Path(cfg["initrd"]).is_file():
            common.show_error(self, self.tr("adv.initrd"), self.tr("errors.initrd"))
            return False

        try:
            common.write_config(cfg)
        except Exception as exc:  # noqa: BLE001
            common.show_error(self, self.tr("config.title"),
                              self.tr("errors.save", detail=exc))
            return False
        self.cfg = cfg
        self.status_label.set_markup(
            f"<span foreground='#73ba25'>{self.tr('config.saved')}</span>"
        )
        self._apply_cfg(cfg)
        if feedback:
            common.show_info(self, self.tr("config.title"), self.tr("config.saved"))
        return True

    # ------------------------------------------------------------------ build

    def _build_build_page(self) -> Gtk.Widget:
        outer = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=12)
        outer.set_border_width(24)

        title = Gtk.Label(xalign=0)
        title.set_markup(
            f"<span size='large' weight='bold'>"
            f"{GLib.markup_escape_text(self.tr('build.title'))}</span>\n"
            f"{GLib.markup_escape_text(self.tr('build.hint'))}"
        )
        title.set_line_wrap(True)
        outer.pack_start(title, False, False, 0)

        self.summary_label = Gtk.Label(xalign=0)
        self.summary_label.set_line_wrap(True)
        outer.pack_start(self.summary_label, False, False, 0)

        pct_row = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=12)
        self.build_progress = Gtk.ProgressBar()
        self.build_progress.set_show_text(False)
        self.build_progress.set_hexpand(True)
        pct_row.pack_start(self.build_progress, True, True, 0)
        self.pct_label = Gtk.Label(xalign=1)
        self.pct_label.set_width_chars(6)
        self._set_percent(0)
        pct_row.pack_start(self.pct_label, False, False, 0)
        outer.pack_start(pct_row, False, False, 0)
        self.build_step = Gtk.Label(label=self.tr("build.ready"), xalign=0)
        self.build_step.set_line_wrap(True)
        outer.pack_start(self.build_step, False, False, 0)

        self.build_view = Gtk.TextView()
        self.build_view.set_editable(False)
        self.build_view.set_cursor_visible(False)
        self.build_view.set_monospace(True)
        self.build_buffer = self.build_view.get_buffer()
        self.build_scrolled = Gtk.ScrolledWindow()
        self.build_scrolled.set_hexpand(True)
        self.build_scrolled.set_vexpand(True)
        self.build_scrolled.add(self.build_view)
        outer.pack_start(self.build_scrolled, True, True, 0)
        return outer

    def _scroll_log_end(self) -> bool:
        if self.build_scrolled is None:
            return False
        adj = self.build_scrolled.get_vadjustment()
        adj.set_value(max(0.0, adj.get_upper() - adj.get_page_size()))
        return False

    def _append_log(self):
        """Ajoute uniquement les nouvelles lignes, sans déplacer la vue si
        l'utilisateur a remonté le journal."""
        if not self.build_log or self.build_scrolled is None:
            return
        try:
            with open(self.build_log, "rb") as fh:
                fh.seek(self.build_log_offset)
                data = fh.read()
        except OSError:
            return
        if not data:
            return
        self.build_log_offset += len(data)
        text = data.decode("utf-8", errors="replace")

        adj = self.build_scrolled.get_vadjustment()
        at_bottom = adj.get_value() >= (
            adj.get_upper() - adj.get_page_size() - 8
        )
        self.build_buffer.insert(self.build_buffer.get_end_iter(), text)

        # Limite la mémoire du journal.
        count = self.build_buffer.get_char_count()
        if count > 400000:
            cut = self.build_buffer.get_iter_at_offset(count - 300000)
            self.build_buffer.delete(self.build_buffer.get_start_iter(), cut)

        if at_bottom:
            GLib.idle_add(self._scroll_log_end)

    def _reset_log(self):
        self.build_log_offset = 0
        self.build_buffer.set_text("")
        self.build_log_text = ""

    def _set_percent(self, pct: int):
        pct = max(0, min(100, int(pct)))
        self.build_progress.set_fraction(pct / 100.0)
        self.pct_label.set_markup(
            f"<span size='large' weight='bold' foreground='#73ba25'>{pct} %</span>"
        )

    def _refresh_summary(self):
        cfg = self._collect_config()
        iso = f"{cfg['out']}/{cfg['name']}-{cfg['arch']}.iso"
        mode = self.tr({
            "none": "build.mode_none",
            "iso": "build.mode_iso",
            "pers": "build.mode_pers",
        }.get(cfg.get("mode", "none"), "build.unknown"))
        self.summary_label.set_markup(
            f"<b>{GLib.markup_escape_text(self.tr('build.summary_image'))}</b> "
            f"<tt>{GLib.markup_escape_text(iso)}</tt>\n"
            f"<b>{GLib.markup_escape_text(self.tr('build.summary_kernel'))}</b> "
            f"{GLib.markup_escape_text(cfg.get('kernel') or self.tr('build.unknown'))}  "
            f"<b>{GLib.markup_escape_text(self.tr('build.summary_arch'))}</b> "
            f"{GLib.markup_escape_text(cfg.get('arch') or '?')}\n"
            f"<b>{GLib.markup_escape_text(self.tr('build.summary_content'))}</b> "
            f"{GLib.markup_escape_text(mode)}"
        )

    def _on_build_clicked(self):
        if self.build_running:
            self._cancel_build()
        else:
            self._save_and_build()

    def _cancel_build(self):
        if not self.build_running or self.build_proc is None:
            return
        self.build_cancelled = True
        if self.build_cancel_file is not None:
            try:
                self.build_cancel_file.touch()
            except OSError:
                pass
        self.build_now.set_label(self.tr("config.cancelling"))
        self.build_now.set_sensitive(False)
        self.build_step.set_text(self.tr("build.cancelling"))
        try:
            self.build_proc.terminate()
        except OSError:
            pass

    def _save_and_build(self):
        if not self.save_config(False):
            return
        self.start_build(skip_save=True)

    def start_build(self, skip_save: bool = False):
        if self.build_running:
            return
        if not skip_save and not self.save_config(False):
            return
        if not common.elevated_available():
            common.show_error(self, self.tr("build.title"), self.tr("elev.none"))
            return
        if not common.BUILD_SCRIPT.is_file():
            common.show_error(self, self.tr("build.title"),
                              self.tr("errors.script", path=common.BUILD_SCRIPT))
            return
        stamp = f"{os.getpid()}-{int(time.time())}"
        self.build_log = Path(f"/tmp/respinguy-build-gui-{stamp}.log")
        self.build_status = Path(f"/tmp/respinguy-build-gui-{stamp}.status")
        self.build_cancel_file = Path(f"/tmp/respinguy-build-gui-{stamp}.cancel")
        self.build_cancelled = False
        for path in (self.build_log, self.build_status, self.build_cancel_file):
            try:
                path.unlink(missing_ok=True)
            except OSError:
                pass
        try:
            self.build_status.touch()
            self.build_status.chmod(0o644)
        except OSError:
            pass
        cmd = common.elevated_prefix() + [
            "env", f"RPG_STATUS_FILE={self.build_status}",
            f"RPG_CANCEL_FILE={self.build_cancel_file}",
            "bash", str(common.BUILD_SCRIPT),
        ]
        try:
            fh = open(self.build_log, "wb")
            self.build_fh = fh
            self.build_proc = subprocess.Popen(
                cmd,
                stdin=subprocess.DEVNULL,
                stdout=fh,
                stderr=subprocess.STDOUT,
                close_fds=True,
            )
        except OSError as exc:
            common.show_error(self, self.tr("build.title"),
                              self.tr("errors.launch", detail=exc))
            try:
                if self.build_fh:
                    self.build_fh.close()
            except OSError:
                pass
            self.build_fh = None
            if self.build_cancel_file is not None:
                self.build_cancel_file.unlink(missing_ok=True)
            self._set_building(False)
            return
        self.build_running = True
        self.build_log_text = ""
        self._reset_log()
        self._set_building(True)
        self.build_progress.set_fraction(0.0)
        self._set_percent(0)
        self.build_step.set_text(self.tr("build.starting"))
        GLib.timeout_add(300, self._poll_build)

    def _set_building(self, active: bool):
        for widget in (self.name_entry, self.out_entry, self.home_switch,
                       self.save_button, self.reset_button):
            widget.set_sensitive(not active)
        self.gear.set_sensitive(not active)
        ctx = self.build_now.get_style_context()
        if active:
            self.build_now.set_label(self.tr("config.cancel"))
            ctx.remove_class("suggested-action")
            ctx.add_class("destructive-action")
            self.build_now.set_sensitive(True)
        else:
            self.build_now.set_label(self.tr("config.save_build"))
            ctx.remove_class("destructive-action")
            ctx.add_class("suggested-action")
            self.build_now.set_sensitive(True)

    def _poll_build(self) -> bool:
        if not self.build_running or self.build_proc is None:
            return False
        pct = 0
        msg = self.tr("build.running")
        try:
            if self.build_status and self.build_status.exists():
                lines = self.build_status.read_text(encoding="utf-8", errors="replace").splitlines()
                if lines:
                    parts = lines[0].split("|", 1)
                    if parts[0].strip().isdigit():
                        pct = max(0, min(100, int(parts[0].strip())))
                    if len(parts) > 1 and parts[1].strip():
                        msg = parts[1].strip()
        except OSError:
            pass
        self.build_progress.set_fraction(pct / 100.0)
        self._set_percent(pct)
        self.build_step.set_text(msg)
        self._append_log()
        if self.build_proc.poll() is None:
            return True
        self.build_running = False
        cancelled = self.build_cancelled
        self.build_cancelled = False
        if self.build_cancel_file is not None:
            try:
                self.build_cancel_file.unlink(missing_ok=True)
            except OSError:
                pass
        self._set_building(False)
        try:
            if self.build_fh:
                self.build_fh.close()
        except OSError:
            pass
        self.build_fh = None
        rc = self.build_proc.returncode
        if cancelled:
            self.build_step.set_markup(
                f"<span foreground='#ffb516'>"
                f"{GLib.markup_escape_text(self.tr('build.cancelled'))}</span>"
            )
            common.show_info(self, self.tr("build.cancel_title"),
                             self.tr("build.cancel_body"))
        elif rc == 0:
            self.build_step.set_markup(
                f"<span foreground='#73ba25'>"
                f"{GLib.markup_escape_text(self.tr('build.success'))}</span>"
            )
            cfg = self._collect_config()
            iso = f"{cfg['out']}/{cfg['name']}-{cfg['arch']}.iso"
            common.show_info(self, self.tr("build.done_title"),
                             self.tr("build.done_body", iso=iso))
        else:
            self.build_step.set_markup(
                f"<span foreground='#ee0000'>"
                f"{GLib.markup_escape_text(self.tr('build.failed', rc=rc))}</span>"
            )
            common.open_log(self, self.tr("build.log"), self.build_log, self.lang)
        return False

    def _on_delete(self, *_args):
        if self.build_running:
            if self._confirm(self.tr("build.close_title"), self.tr("build.close_body")):
                self._cancel_build()
                return False
            return True
        return False
