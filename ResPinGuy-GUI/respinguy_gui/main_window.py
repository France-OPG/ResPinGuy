#!/usr/bin/env python3
"""Fenêtre principale de ResPinGuy (configuration et build)."""

from __future__ import annotations

import os
import platform
import subprocess
import tempfile
import time
from pathlib import Path

import gi

gi.require_version("Gtk", "3.0")
from gi.repository import GLib, Gtk  # noqa: E402

from . import common  # noqa: E402

DEFAULT_NAME = "ResPinGuy-Custom"
DEFAULT_OUT = "/home/ResPinGuy"
DEFAULT_ROOTDIR = "bin boot etc home lib lib64 opt root sbin srv usr var"


class ProcessDialog(Gtk.Dialog):
    """Affiche la sortie d'une commande longue sans bloquer l'interface."""

    def __init__(self, parent, title: str, cmd: list[str], env: dict | None = None,
                 on_done=None):
        super().__init__(title=title, transient_for=parent, modal=True)
        self.set_default_size(900, 560)
        self.close_button = self.add_button("Fermer", Gtk.ResponseType.CLOSE)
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
        self.status = Gtk.Label(label="En cours...", xalign=0)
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
            self.status.set_markup("<span foreground='#73ba25'>Terminé.</span>")
        else:
            self.status.set_markup(f"<span foreground='#ee0000'>Échec (code {self.rc}).</span>")
        if self.on_done:
            self.on_done(self.rc, self.log_path)

    def _on_delete(self, *_args):
        if self.proc is not None and self.proc.poll() is None:
            return True
        return False


class AdvancedDialog(Gtk.Dialog):
    """Noyau, initrd, dossiers et gestion avancée de /home."""

    def __init__(self, parent, cfg: dict[str, str]):
        super().__init__(title="Configuration avancée", transient_for=parent, modal=True)
        self.set_default_size(820, 600)
        self.add_button("Annuler", Gtk.ResponseType.CANCEL)
        self.add_button("Enregistrer", Gtk.ResponseType.OK)
        self.set_default_response(Gtk.ResponseType.OK)
        self.cfg = dict(cfg)

        area = self.get_content_area()
        area.set_border_width(18)
        area.set_spacing(10)

        intro = Gtk.Label(xalign=0)
        intro.set_markup(
            "<span size='large' weight='bold'>Configuration avancée</span>\n"
            "Noyau, initrd, dossiers inclus et gestion de /home."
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
        add_row(0, "Version du noyau", self.kernel_entry)

        self.vmlinuz_entry = Gtk.Entry()
        self.vmlinuz_entry.set_hexpand(True)
        self.vmlinuz_entry.set_text(cfg.get("vmlinuz", ""))
        add_row(1, "Image du noyau (vmlinuz)", self.vmlinuz_entry)

        self.initrd_entry = Gtk.Entry()
        self.initrd_entry.set_hexpand(True)
        self.initrd_entry.set_text(cfg.get("initrd", ""))
        add_row(2, "Initrd", self.initrd_entry)

        self.rootdir_entry = Gtk.Entry()
        self.rootdir_entry.set_hexpand(True)
        self.rootdir_entry.set_text(cfg.get("rootdir", DEFAULT_ROOTDIR))
        add_row(3, "Dossiers inclus", self.rootdir_entry)

        self.mode_combo = Gtk.ComboBoxText()
        self.mode_combo.append("none", "Aucun")
        self.mode_combo.append("iso", "Fichiers utilisateur (ISO)")
        self.mode_combo.append("pers", "Fichiers utilisateur + persistance")
        self.mode_combo.set_active_id(cfg.get("mode", "none"))
        self.mode_combo.connect("changed", self._on_mode_changed)
        add_row(4, "Mode /home", self.mode_combo)

        self.home_entry = Gtk.Entry()
        self.home_entry.set_hexpand(True)
        self.home_entry.set_text(cfg.get("home", "") or str(Path.home()))
        add_row(5, "Dossier /home à inclure", self.home_entry)

        area.pack_start(grid, False, False, 0)

        detect = Gtk.Button(label="Détecter automatiquement le noyau et l'initrd")
        detect.connect("clicked", self._on_detect)
        area.pack_start(detect, False, False, 0)

        self.info = Gtk.Label(xalign=0)
        self.info.set_line_wrap(True)
        self.info.set_markup(
            "<span size='small'>La détection utilise /etc/os-release et les chemins "
            "courants (/boot, /).</span>"
        )
        area.pack_start(self.info, False, False, 0)

        self._on_mode_changed()
        self.show_all()

    def _on_mode_changed(self, *_args):
        self.home_entry.set_sensitive((self.mode_combo.get_active_id() or "none") != "none")

    def _on_detect(self, *_args):
        try:
            data = common.detect_kernel()
        except Exception as exc:  # noqa: BLE001
            common.show_error(self, "Détection", f"Détection impossible :\n{exc}")
            return
        if data.get("KERNEL"):
            self.kernel_entry.set_text(data["KERNEL"])
        if data.get("VMLINUZ"):
            self.vmlinuz_entry.set_text(data["VMLINUZ"])
        if data.get("INITRD"):
            self.initrd_entry.set_text(data["INITRD"])
        distro = data.get("RPG_DISTRO_NAME") or data.get("RPG_DISTRO_ID") or "inconnue"
        self.info.set_markup(
            f"<span size='small'>Distribution : {GLib.markup_escape_text(distro)}  ·  "
            f"Kernel : {GLib.markup_escape_text(data.get('KERNEL', '?'))}<br/>"
            f"vmlinuz : <tt>{GLib.markup_escape_text(data.get('VMLINUZ', 'introuvable'))}</tt><br/>"
            f"initrd : <tt>{GLib.markup_escape_text(data.get('INITRD', 'introuvable'))}</tt></span>"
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
        )
        return cfg


class LanguageDialog(Gtk.Dialog):
    def __init__(self, parent, current: str):
        super().__init__(title="Langues", transient_for=parent, modal=True)
        self.set_default_size(460, 220)
        self.add_button("Annuler", Gtk.ResponseType.CANCEL)
        self.add_button("Enregistrer", Gtk.ResponseType.OK)
        self.set_default_response(Gtk.ResponseType.OK)
        area = self.get_content_area()
        area.set_border_width(18)
        area.set_spacing(10)
        label = Gtk.Label(xalign=0)
        label.set_markup(
            "<span size='large' weight='bold'>Langue de l'interface texte</span>\n"
            "La langue de la GUI reste le français pour l'instant."
        )
        label.set_line_wrap(True)
        area.pack_start(label, False, False, 0)
        self.combo = Gtk.ComboBoxText()
        for code, name in common.LANG_NAMES.items():
            self.combo.append(code, name)
        self.combo.set_active_id(current if current in common.LANG_NAMES else "fr")
        area.pack_start(self.combo, False, False, 0)
        self.show_all()

    def get_lang(self) -> str:
        return self.combo.get_active_id() or "fr"


class MainWindow(Gtk.ApplicationWindow):
    def __init__(self, app=None):
        super().__init__(application=app) if app else super().__init__()
        self.set_title(f"ResPinGuy {common.read_version()}")
        self.set_default_size(960, 720)
        self.set_icon_name("respinguy")

        self.build_proc: subprocess.Popen | None = None
        self.build_log: Path | None = None
        self.build_status: Path | None = None
        self.build_log_text = ""
        self.build_running = False
        self.build_fh = None
        self.cfg: dict[str, str] = {}
        self.connect("delete-event", self._on_delete)

        header = Gtk.HeaderBar()
        header.set_show_close_button(True)
        header.props.title = "ResPinGuy"
        header.props.subtitle = f"Version {common.read_version()}"
        if os.geteuid() == 0:
            header.props.subtitle += " — administrateur"

        self.gear = Gtk.MenuButton()
        self.gear.set_tooltip_text("Menu ResPinGuy")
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
                "<span foreground='#73ba25'>Interface lancée en administrateur (root).</span>"
            )
            return False
        state = common.prime_sudo(self)
        if state == "pkexec":
            self.status_label.set_markup(
                "<span foreground='#ffb516'>Authentification sudo indisponible : "
                "actions via PolicyKit (pkexec). Une confirmation peut être demandée "
                "à chaque action.</span>"
            )
        elif state == "none":
            self.status_label.set_markup(
                "<span foreground='#ee0000'>Aucun droit d'administration "
                "(sudo/pkexec indisponible).</span>"
            )
        elif state == "cancelled":
            self.status_label.set_markup(
                "<span foreground='#ffb516'>Authentification annulée : "
                "certaines actions échoueront.</span>"
            )
        return False

    # ------------------------------------------------------------------ menu

    def _build_gear_menu(self) -> Gtk.Popover:
        popover = Gtk.Popover()
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=2)
        box.set_border_width(6)

        def add(label: str, callback):
            item = Gtk.ModelButton(text=label)
            item.connect("clicked", lambda *_: (popover.popdown(), callback()))
            box.pack_start(item, False, False, 0)

        add("Configuration avancée", self.open_advanced)
        add("Langues", self.open_languages)
        box.pack_start(
            Gtk.Separator(orientation=Gtk.Orientation.HORIZONTAL), False, False, 4
        )
        add("Vérifier / installer les dépendances", self.run_dependencies)
        add("Mettre à jour ResPinGuy", self.run_update)
        add("Supprimer ResPinGuy", self.run_remove)

        box.show_all()
        popover.add(box)
        popover.set_visible(False)
        return popover

    def open_advanced(self):
        cfg = self._collect_config()
        dialog = AdvancedDialog(self, cfg)
        response = dialog.run()
        if response == Gtk.ResponseType.OK:
            new_cfg = dialog.get_config()
            new_cfg["name"] = cfg["name"]
            new_cfg["out"] = cfg["out"]
            self.cfg = new_cfg
            self._apply_cfg(new_cfg)
            if self.save_config(False):
                self.status_label.set_markup(
                    "<span foreground='#73ba25'>Configuration avancée enregistrée.</span>"
                )
        dialog.destroy()

    def open_languages(self):
        current = self.cfg.get("lang", "fr")
        dialog = LanguageDialog(self, current)
        if dialog.run() == Gtk.ResponseType.OK:
            self.cfg["lang"] = dialog.get_lang()
            cfg = self._collect_config()
            try:
                common.write_config(cfg)
            except Exception as exc:  # noqa: BLE001
                common.show_error(self, "Langues", f"Impossible d'enregistrer :\n{exc}")
            else:
                self.cfg = cfg
                self.status_label.set_markup(
                    "<span foreground='#73ba25'>Langue enregistrée.</span>"
                )
        dialog.destroy()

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
            common.show_error(self, "Dépendances", "sudo/pkexec est indisponible.")
            return
        cmd = common.elevated_prefix() + ["/usr/bin/respinguy", "-dep"]

        def done(rc, log_path):
            if rc == 0:
                common.show_info(self, "Dépendances", "Vérification terminée. Consultez le journal si besoin.")
            else:
                common.show_error(self, "Dépendances", f"Échec (code {rc}).\n\n{common.tail_text(log_path, 20)}")

        dialog = ProcessDialog(self, "Dépendances", cmd, on_done=done)
        dialog.run()
        dialog.destroy()

    def run_update(self):
        if not self._confirm("Mettre à jour ResPinGuy", "La mise à jour télécharge la dernière version depuis GitHub."):
            return
        if not common.elevated_available():
            common.show_error(self, "Mise à jour", "sudo/pkexec est indisponible.")
            return
        cmd = common.elevated_prefix() + ["/usr/bin/respinguy", "-up"]

        def done(rc, log_path):
            if rc == 0:
                common.show_info(self, "Mise à jour", "Mise à jour terminée.\nRelancez : respinguy -g")
            else:
                common.show_error(self, "Mise à jour", f"Échec (code {rc}).\n\n{common.tail_text(log_path, 20)}")

        dialog = ProcessDialog(self, "Mise à jour", cmd, on_done=done)
        dialog.run()
        dialog.destroy()

    def run_remove(self):
        if not self._confirm(
            "Supprimer ResPinGuy",
            "Cette action supprime les commandes, la configuration et les fichiers ResPinGuy.",
        ):
            return
        if not common.elevated_available():
            common.show_error(self, "Suppression", "sudo/pkexec est indisponible.")
            return
        cmd = common.elevated_prefix() + ["env", "RPG_YES=1", "/usr/bin/respinguy", "-rm"]
        self._remove_ok = False

        def done(rc, log_path):
            if rc == 0:
                self._remove_ok = True
            else:
                common.show_error(self, "Suppression", f"Échec (code {rc}).\n\n{common.tail_text(log_path, 20)}")

        dialog = ProcessDialog(self, "Suppression", cmd, on_done=done)
        dialog.run()
        dialog.destroy()
        if self._remove_ok:
            common.show_info(self, "Suppression", "ResPinGuy a été supprimé.")
            self.destroy()

    # ------------------------------------------------------------------ config

    def _build_config_page(self) -> Gtk.Widget:
        outer = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=12)
        outer.set_border_width(24)

        intro = Gtk.Label(xalign=0)
        intro.set_markup(
            "<span size='large' weight='bold'>Configuration de l'image</span>\n"
            "Les options avancées sont dans le menu ⚙ en haut à gauche."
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
        add_row(0, "Nom de l'image", self.name_entry)

        self.out_entry = Gtk.Entry()
        self.out_entry.set_hexpand(True)
        self.out_entry.set_text(DEFAULT_OUT)
        add_row(1, "Dossier de destination", self.out_entry)

        self.kernel_label = Gtk.Label(xalign=0)
        add_row(2, "Version du noyau", self.kernel_label)

        self.arch_label = Gtk.Label(xalign=0)
        add_row(3, "Architecture", self.arch_label)

        home_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=10)
        self.home_switch = Gtk.Switch()
        self.home_switch.connect("notify::active", self._on_home_switch)
        self.home_state = Gtk.Label(label="Non", xalign=0)
        home_box.pack_start(self.home_switch, False, False, 0)
        home_box.pack_start(self.home_state, False, False, 0)
        add_row(4, "Ajouter les fichiers utilisateur (/home/*) dans l'image", home_box)

        outer.pack_start(grid, False, False, 0)

        buttons = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=10)
        build_now = Gtk.Button(label="Enregistrer et créer l'image")
        build_now.get_style_context().add_class("suggested-action")
        build_now.connect("clicked", lambda *_: self._save_and_build())
        save = Gtk.Button(label="Enregistrer")
        save.connect("clicked", lambda *_: self.save_config(True))
        reset = Gtk.Button(label="Recharger")
        reset.connect("clicked", lambda *_: self.load_config())
        buttons.pack_end(build_now, False, False, 0)
        buttons.pack_end(save, False, False, 0)
        buttons.pack_end(reset, False, False, 0)
        outer.pack_start(buttons, False, False, 0)

        self.status_label = Gtk.Label(xalign=0)
        outer.pack_start(self.status_label, False, False, 0)
        return outer

    def _on_home_switch(self, switch, _param):
        self.home_state.set_text("Oui" if switch.get_active() else "Non")

    def _apply_cfg(self, cfg: dict[str, str]):
        self.cfg = cfg
        self.kernel_label.set_text(cfg.get("kernel") or "Inconnu")
        self.arch_label.set_text(cfg.get("arch") or platform.machine())
        self.home_switch.set_active(cfg.get("mode", "none") != "none")
        self._on_home_switch(self.home_switch, None)
        self._refresh_summary()

    def load_config(self):
        try:
            cfg = common.read_config()
        except Exception as exc:  # noqa: BLE001
            common.show_error(self, "Configuration", f"Impossible de lire la configuration :\n{exc}")
            cfg = {}
        self.cfg = cfg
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

        old_mode = cfg.get("mode", "none")
        if self.home_switch.get_active():
            cfg["mode"] = "pers" if old_mode == "pers" else "iso"
            cfg["home"] = cfg.get("home") or str(Path.home())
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
            common.show_error(self, "Configuration", "Le nom de l'image est obligatoire.")
            return False
        if "/" in cfg["name"] or "\\" in cfg["name"]:
            common.show_error(self, "Configuration", "Le nom de l'image ne doit pas contenir de / ou de \\.")
            return False
        if not self._valid_outdir(cfg["out"]):
            common.show_error(
                self,
                "Configuration",
                "Dossier de destination invalide.\n\n"
                "Le build efface ce dossier : choisissez un dossier dédié,\n"
                "par exemple /home/votre_nom/ResPinGuy.",
            )
            return False
        rootdirs = cfg["rootdir"].split()
        if not rootdirs or any("/" in item or item in (".", "..") for item in rootdirs):
            common.show_error(
                self,
                "Configuration",
                "La liste des dossiers inclus est invalide.\n\n"
                "Utilisez des noms simples séparés par des espaces :\n"
                "bin boot etc home lib opt root usr var",
            )
            return False
        if not cfg["kernel"]:
            common.show_error(
                self,
                "Noyau",
                "La version du noyau est vide.\n\n"
                "Ouvrez le menu ⚙ → Configuration avancée et lancez la détection.",
            )
            return False
        if not cfg["vmlinuz"] or not Path(cfg["vmlinuz"]).is_file():
            common.show_error(
                self,
                "Noyau",
                "L'image du noyau (vmlinuz) est introuvable.\n\n"
                "Ouvrez le menu ⚙ → Configuration avancée, lancez la détection\n"
                "ou saisissez le chemin manuellement.",
            )
            return False
        if cfg.get("initrd") and not Path(cfg["initrd"]).is_file():
            common.show_error(
                self,
                "Initrd",
                "Le chemin de l'initrd est introuvable.\n\n"
                "Corrigez-le dans Configuration avancée ou laissez-le vide\n"
                "pour que dracut le génère.",
            )
            return False

        try:
            common.write_config(cfg)
        except Exception as exc:  # noqa: BLE001
            common.show_error(self, "Configuration", f"Impossible d'enregistrer :\n{exc}")
            return False
        self.cfg = cfg
        self.status_label.set_markup(
            "<span foreground='#73ba25'>Configuration enregistrée.</span>"
        )
        self._apply_cfg(cfg)
        if feedback:
            common.show_info(self, "Configuration", "La configuration a été enregistrée.")
        return True

    # ------------------------------------------------------------------ build

    def _build_build_page(self) -> Gtk.Widget:
        outer = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=12)
        outer.set_border_width(24)

        title = Gtk.Label(xalign=0)
        title.set_markup(
            "<span size='large' weight='bold'>Progression et journal</span>\n"
            "Le build se lance avec le bouton « Enregistrer et créer l'image »."
        )
        title.set_line_wrap(True)
        outer.pack_start(title, False, False, 0)

        self.summary_label = Gtk.Label(xalign=0)
        self.summary_label.set_line_wrap(True)
        outer.pack_start(self.summary_label, False, False, 0)

        self.build_progress = Gtk.ProgressBar()
        self.build_progress.set_show_text(True)
        outer.pack_start(self.build_progress, False, False, 0)
        self.build_step = Gtk.Label(label="Prêt.", xalign=0)
        self.build_step.set_line_wrap(True)
        outer.pack_start(self.build_step, False, False, 0)

        self.build_view = Gtk.TextView()
        self.build_view.set_editable(False)
        self.build_view.set_monospace(True)
        self.build_buffer = self.build_view.get_buffer()
        scrolled = Gtk.ScrolledWindow()
        scrolled.set_hexpand(True)
        scrolled.set_vexpand(True)
        scrolled.add(self.build_view)
        outer.pack_start(scrolled, True, True, 0)
        return outer

    def _refresh_summary(self):
        cfg = self._collect_config()
        iso = f"{cfg['out']}/{cfg['name']}-{cfg['arch']}.iso"
        mode = {"none": "sans /home", "iso": "avec /home", "pers": "avec /home + persistance"}.get(
            cfg.get("mode", "none"), "?"
        )
        self.summary_label.set_markup(
            f"<b>Image :</b> <tt>{GLib.markup_escape_text(iso)}</tt>\n"
            f"<b>Noyau :</b> {GLib.markup_escape_text(cfg.get('kernel') or 'inconnu')}  "
            f"<b>Architecture :</b> {GLib.markup_escape_text(cfg.get('arch') or '?')}\n"
            f"<b>Contenu :</b> {mode}"
        )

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
            common.show_error(self, "Build", "sudo ou pkexec est indisponible.")
            return
        if not common.BUILD_SCRIPT.is_file():
            common.show_error(self, "Build", f"Script introuvable : {common.BUILD_SCRIPT}")
            return
        stamp = f"{os.getpid()}-{int(time.time())}"
        self.build_log = Path(f"/tmp/respinguy-build-gui-{stamp}.log")
        self.build_status = Path(f"/tmp/respinguy-build-gui-{stamp}.status")
        for path in (self.build_log, self.build_status):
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
            common.show_error(self, "Build", f"Impossible de lancer le build :\n{exc}")
            try:
                if self.build_fh:
                    self.build_fh.close()
            except OSError:
                pass
            self.build_fh = None
            self._set_building(False)
            return
        self.build_running = True
        self.build_log_text = ""
        self._set_building(True)
        self.build_progress.set_fraction(0.0)
        self.build_progress.set_text("0 %")
        self.build_step.set_text("Démarrage du build...")
        GLib.timeout_add(300, self._poll_build)

    def _set_building(self, active: bool):
        self.config_box.set_sensitive(not active)
        self.gear.set_sensitive(not active)

    def _poll_build(self) -> bool:
        if not self.build_running or self.build_proc is None:
            return False
        pct = 0
        msg = "Build en cours..."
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
        self.build_progress.set_text(f"{pct} %")
        self.build_step.set_text(msg)
        if self.build_log:
            text = common.tail_text(self.build_log, 200)
            if text != self.build_log_text:
                self.build_log_text = text
                self.build_buffer.set_text(text)
                end = self.build_buffer.get_end_iter()
                self.build_view.scroll_to_iter(end, 0.0, False, 0.0, 1.0)
        if self.build_proc.poll() is None:
            return True
        self.build_running = False
        self._set_building(False)
        try:
            if self.build_fh:
                self.build_fh.close()
        except OSError:
            pass
        self.build_fh = None
        rc = self.build_proc.returncode
        if rc == 0:
            self.build_step.set_markup("<span foreground='#73ba25'>Build terminé avec succès.</span>")
            cfg = self._collect_config()
            iso = f"{cfg['out']}/{cfg['name']}-{cfg['arch']}.iso"
            common.show_info(self, "Build terminé", f"L'image ISO a été créée :\n\n{iso}")
        else:
            self.build_step.set_markup(f"<span foreground='#ee0000'>Build échoué (code {rc}).</span>")
            common.open_log(self, "Journal du build", self.build_log)
        return False

    def _on_delete(self, *_args):
        if self.build_running:
            common.show_info(
                self,
                "Build en cours",
                "La création de l'ISO est en cours.\nAttendez la fin avant de fermer.",
            )
            return True
        return False
