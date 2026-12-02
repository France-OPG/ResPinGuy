#!/usr/bin/env python3
"""Fonctions communes à l'interface graphique ResPinGuy."""

from __future__ import annotations

import atexit
import json
import os
import re
import shlex
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import gi

gi.require_version("Gtk", "3.0")
from gi.repository import Gdk, GLib, Gtk  # noqa: E402

from . import i18n  # noqa: E402

APP_ID = "fr.fopg.respinguy"
APP_NAME = "ResPinGuy"
DEFAULT_INSTALLER_NAME = "Installer l'OS"

FILE_DIR = Path(os.environ.get("RPG_FILE_DIR", "/usr/share/ResPinGuy-File"))
CONF_DIR = Path(os.environ.get("RPG_CONF_DIR", "/usr/share/ResPinGuy-File-Config"))
CONF_FILE = CONF_DIR / "respinguy-config"
CONF_LOCAL = CONF_DIR / "respinguy-config.local"
INSTALLER = FILE_DIR / "respinguy-install"
BUILD_SCRIPT = FILE_DIR / "respinguy-build"

LANG_NAMES = {
    "fr": "Français",
    "en": "English",
    "es": "Español",
    "de": "Deutsch",
    "pt": "Português",
}

COLORS = {
    "bg": "#141414",
    "yellow": "#ffb516",
    "blue": "#1d2f52",
    "green": "#73ba25",
    "red": "#ee0000",
}

CSS = """
window, dialog, messagedialog, .background {
    background-image: none; background-color: #141414; color: #ffb516;
    border: none; box-shadow: none;
}
decoration, window.csd, .csd, window > decoration {
    background-image: none; background-color: #141414;
    border: none; box-shadow: none; border-radius: 0;
}
window > box, window > grid, notebook, notebook > stack, notebook > stack > box,
notebook > stack > box > box, notebook > stack > scrolledwindow,
notebook > stack > scrolledwindow > viewport, notebook > stack > viewport,
notebook > stack > viewport > box, viewport, viewport > box, grid {
    background-image: none; background-color: #141414;
}
headerbar { background-image: none; background-color: #141414; color: #ffb516;
            border: none; border-bottom: 2px solid #1d2f52; box-shadow: none; }
headerbar .title { color: #ffb516; font-weight: bold; }
headerbar button.titlebutton {
    background-image: none; background-color: #1d2f52; color: #ffb516;
    border: none; border-radius: 4px; padding: 4px; box-shadow: none;
}
headerbar button.titlebutton:hover { background-color: #73ba25; color: #141414; }
headerbar button.titlebutton.close { background-color: #ee0000; color: #ffffff; }
headerbar button.titlebutton.close:hover { background-color: #ff3333; color: #ffffff; }
label, check, radio { color: #ffb516; }
button { background-image: none; background-color: #1d2f52; color: #ffb516;
         border: 1px solid #1d2f52; border-radius: 4px; padding: 6px 14px; box-shadow: none; }
button label { color: #ffb516; }
button:hover { background-image: none; background-color: #73ba25; color: #141414; }
button:hover label { color: #141414; }
button:active { background-image: none; background-color: #5a941d; color: #141414; }
button:active label { color: #141414; }
button.suggested-action { background-image: none; background-color: #73ba25; color: #141414; }
button.suggested-action label { color: #141414; }
button.destructive-action { background-image: none; background-color: #ee0000; color: #ffffff; }
button.destructive-action label { color: #ffffff; }
button:disabled { background-image: none; background-color: #111111; color: #6b5a1c; }
button:disabled label { color: #6b5a1c; }
entry, spinbutton, combobox button { background-image: none; background-color: #141414;
        color: #ffb516; border: 1px solid #1d2f52; border-radius: 4px; box-shadow: none; }
entry:focus, combobox button:focus { border-color: #73ba25; }
entry:disabled { background-image: none; background-color: #101010; color: #6b5a1c; }
combobox window, menu, .menu { background-image: none; background-color: #141414; color: #ffb516; border: none; }
popover, popover.background { background-image: none; background-color: #141414; color: #ffb516; border: 1px solid #1d2f52; }
modelbutton { background-image: none; background-color: #141414; color: #ffb516; padding: 6px 10px; }
modelbutton:hover { background-image: none; background-color: #73ba25; color: #141414; }
menuitem:hover { background-image: none; background-color: #73ba25; color: #141414; }
notebook { background-image: none; background-color: #141414; border: none; }
notebook > header, notebook > .header,
notebook > header > tabs, notebook > .header > tabs {
    background-image: none; background-color: #141414; border: none; box-shadow: none;
}
notebook tab, notebook > header > tabs > tab, notebook > .header > tabs > tab {
    background-image: none; background-color: #141414; color: #ffb516;
    border: none; box-shadow: none; padding: 8px 18px;
}
notebook tab:checked, notebook > header > tabs > tab:checked,
notebook > .header > tabs > tab:checked {
    background-image: none; background-color: #1d2f52; color: #ffb516;
    border: none; box-shadow: none;
}
notebook tab:hover, notebook > header > tabs > tab:hover {
    background-image: none; background-color: #1d2f52;
}
frame > border { border: 1px solid #1d2f52; }
scrolledwindow { border: 1px solid #1d2f52; background-image: none; background-color: #141414; box-shadow: none; }
scrolledwindow > viewport { background-image: none; background-color: #141414; }
textview, textview text { background-image: none; background-color: #141414; color: #ffb516; border: none; }
progressbar, progressbar.vertical { background-image: none; background-color: transparent; }
progressbar > trough, progressbar.vertical > trough {
    background-image: none; background-color: #1d2f52;
    border: 1px solid #1d2f52; border-radius: 6px; min-height: 24px;
}
progressbar > trough > progress, progressbar.vertical > trough > progress,
progressbar progress, progressbar.vertical progress {
    background-image: none; background-color: #73ba25;
    border: none; border-radius: 6px; min-height: 24px;
}
progressbar text, progressbar.vertical text {
    color: #ffffff; font-weight: bold; font-size: 110%;
}
assistant .sidebar { background-image: none; background-color: #141414; color: #ffb516; border: none; }
assistant .sidebar label { color: #ffb516; }
.dim-label { color: #b98b18; }
.error-label { color: #ee0000; }
.success-label { color: #73ba25; }
"""


def read_version() -> str:
    try:
        text = (FILE_DIR / "VERSION").read_text(encoding="utf-8").strip()
        return text or "0.62"
    except OSError:
        return "0.62"


def session_home() -> str:
    """Dossier personnel de l'utilisateur de session (même si la GUI est root)."""
    return os.environ.get("RPG_SESSION_HOME") or str(Path.home())


def image_name() -> str:
    """Nom de l'image tel que défini dans la configuration."""
    try:
        return read_config().get("name") or "ResPinGuy"
    except Exception:  # noqa: BLE001
        return "ResPinGuy"


INSTALLER_ICON_DIR = Path(os.environ.get("RPG_ICON_DIR", "/var/lib/respinguy"))


def installer_icon_path() -> str:
    """Icône personnalisée de l'installateur, ou chaîne vide si aucune."""
    # 1. Chemin choisi dans la configuration (machine source).
    try:
        chosen = Path(read_config().get("installer_icon") or "")
        if chosen.is_file():
            return str(chosen)
    except Exception:  # noqa: BLE001
        pass
    # 2. Icône copiée dans le live au moment du build.
    try:
        ext = (INSTALLER_ICON_DIR / "installer-icon.ext").read_text(
            encoding="utf-8", errors="ignore"
        ).strip()
        if ext:
            baked = INSTALLER_ICON_DIR / f"installer-icon.{ext}"
            if baked.is_file():
                return str(baked)
    except OSError:
        pass
    return ""


def detect_grub_background() -> str:
    """Cherche l'image de fond utilisée par le GRUB du système."""
    candidates: list[str] = []
    theme = ""

    try:
        default = Path("/etc/default/grub").read_text(
            encoding="utf-8", errors="ignore"
        )
    except OSError:
        default = ""
    for line in default.splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        if line.startswith("GRUB_BACKGROUND="):
            candidates.append(line.split("=", 1)[1].strip().strip("\"'"))
        elif line.startswith("GRUB_THEME="):
            theme = line.split("=", 1)[1].strip().strip("\"'")

    if theme:
        theme_txt = Path(theme) / "theme.txt"
        try:
            content = theme_txt.read_text(encoding="utf-8", errors="ignore")
        except OSError:
            content = ""
        for line in content.splitlines():
            if "desktop-image" not in line:
                continue
            value = line.split(":", 1)[-1].strip().strip("\"'")
            if value:
                candidates.append(str(Path(theme) / value))

    for cfg in (
        "/boot/grub/grub.cfg",
        "/boot/grub2/grub.cfg",
    ):
        try:
            content = Path(cfg).read_text(encoding="utf-8", errors="ignore")
        except OSError:
            continue
        for line in content.splitlines():
            match = re.search(
                r'(?:set\s+)?background_image\s*[= ]\s*"?([^"\s]+)"?', line
            )
            if match:
                candidates.append(match.group(1))

    for base in ("/boot/grub/themes", "/usr/share/grub/themes"):
        try:
            candidates.extend(
                str(path) for path in sorted(Path(base).glob("*/background.*"))
            )
        except OSError:
            pass

    for candidate in candidates:
        try:
            if candidate and Path(candidate).is_file():
                return candidate
        except OSError:
            continue
    return ""


def is_live() -> bool:
    """Vrai si le système courant est le live ResPinGuy."""
    try:
        cmdline = Path("/proc/cmdline").read_text(encoding="utf-8", errors="ignore")
        if "root=live:" in cmdline or "rd.live.image" in cmdline:
            return True
    except OSError:
        pass
    return Path("/run/initramfs/live/LiveOS/squashfs.img").is_file()


def live_dir() -> Path | None:
    for path in ("/run/initramfs/live", "/run/initramfs/livedev", "/mnt/live"):
        base = Path(path)
        if (base / "LiveOS/squashfs.img").is_file():
            return base
    try:
        for line in Path("/proc/mounts").read_text(encoding="utf-8", errors="ignore").splitlines():
            parts = line.split()
            if len(parts) >= 2 and (Path(parts[1]) / "LiveOS/squashfs.img").is_file():
                return Path(parts[1])
    except OSError:
        pass
    return None


def apply_theme() -> None:
    settings = Gtk.Settings.get_default()
    if settings:
        settings.set_property("gtk-application-prefer-dark-theme", True)
    screen = Gdk.Screen.get_default()
    if not screen:
        return
    provider = Gtk.CssProvider()
    provider.load_from_data(CSS.encode("utf-8"))
    Gtk.StyleContext.add_provider_for_screen(
        screen, provider, Gtk.STYLE_PROVIDER_PRIORITY_USER
    )


_SUDO_ASKPASS: Path | None = None
_SUDO_PASSFILE: Path | None = None
_SUDO_TMPDIR: Path | None = None
_SUDO_ATEXIT = False
_NO_SUDO = False


def elevated_prefix() -> list[str]:
    """Commande d'élévation : sudo sans mot de passe, askpass, sinon pkexec."""
    if os.geteuid() == 0:
        return []
    if not _NO_SUDO and sudo_available():
        return ["sudo", "-n"]
    if _SUDO_ASKPASS is not None and os.environ.get("SUDO_ASKPASS"):
        return ["sudo", "-A"]
    if shutil.which("pkexec"):
        return ["pkexec"]
    return []


def elevated_available() -> bool:
    if os.geteuid() == 0:
        return True
    if _SUDO_ASKPASS is not None:
        return True
    if not _NO_SUDO and sudo_available():
        return True
    return bool(shutil.which("pkexec"))


def sudo_available() -> bool:
    if not shutil.which("sudo"):
        return False
    try:
        return subprocess.run(
            ["sudo", "-n", "true"],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            timeout=10,
        ).returncode == 0
    except (OSError, subprocess.TimeoutExpired):
        return False


def user_in_admin_group() -> bool:
    try:
        out = subprocess.run(
            ["id", "-nG"],
            capture_output=True,
            text=True,
            timeout=5,
        ).stdout.lower().split()
    except (OSError, subprocess.TimeoutExpired):
        return False
    return any(group in ("sudo", "wheel", "admin") for group in out)


def sudo_user_state() -> str:
    """État sudo de l'utilisateur : nopass, password, no, missing."""
    if os.geteuid() == 0:
        return "nopass"
    if not user_in_admin_group():
        return "no"
    if sudo_available():
        return "nopass"
    if not shutil.which("sudo"):
        return "missing"
    return "password"


def _ask_password(parent=None, lang: str = "fr") -> str | None:
    dialog = Gtk.Dialog(
        title=i18n.tr(lang, "auth.title"),
        transient_for=parent,
        modal=True,
    )
    dialog.set_default_size(460, 190)
    dialog.add_button(i18n.tr(lang, "common.cancel"), Gtk.ResponseType.CANCEL)
    dialog.add_button(i18n.tr(lang, "auth.validate"), Gtk.ResponseType.OK)
    dialog.set_default_response(Gtk.ResponseType.OK)
    area = dialog.get_content_area()
    area.set_border_width(16)
    area.set_spacing(10)
    label = Gtk.Label(xalign=0)
    label.set_markup(
        f"<b>{GLib.markup_escape_text(i18n.tr(lang, 'auth.label'))}</b>\n"
        f"{GLib.markup_escape_text(i18n.tr(lang, 'auth.hint'))}"
    )
    label.set_line_wrap(True)
    area.pack_start(label, False, False, 0)
    entry = Gtk.Entry()
    entry.set_visibility(False)
    entry.set_input_purpose(Gtk.InputPurpose.PASSWORD)
    entry.set_activates_default(True)
    entry.set_placeholder_text(i18n.tr(lang, "auth.placeholder"))
    area.pack_start(entry, False, False, 0)
    dialog.show_all()
    response = dialog.run()
    password = entry.get_text()
    dialog.destroy()
    if response != Gtk.ResponseType.OK:
        return None
    return password


def should_relaunch_as_root() -> bool:
    """Vrai si le compte n'est pas sudoers mais peut passer par pkexec."""
    if os.environ.get("RPG_NO_ROOT_RELAUNCH") == "1":
        return False
    if os.geteuid() == 0 or is_live():
        return False
    if not shutil.which("pkexec"):
        return False
    if not os.environ.get("DISPLAY"):
        # Sans X11/XWayland, une application root ne peut pas se connecter
        # au compositeur Wayland de l'utilisateur.
        return False
    return sudo_user_state() in ("no", "missing")


def relaunch_as_root() -> int:
    """Relance la GUI en root via pkexec. Retourne le code de sortie."""
    if os.geteuid() == 0:
        return 0
    pkexec = shutil.which("pkexec")
    if not pkexec:
        return 1
    python = sys.executable or "/usr/bin/python3"
    env_bin = shutil.which("env") or "/usr/bin/env"
    gui_dir = str(Path(__file__).resolve().parent.parent)
    envs = [f"PYTHONPATH={gui_dir}", "RPG_GUI_ROOT=1", "GDK_BACKEND=x11"]
    for key in (
        "DISPLAY", "XAUTHORITY", "XDG_RUNTIME_DIR",
        "DBUS_SESSION_BUS_ADDRESS", "LANG", "LC_ALL", "XDG_CURRENT_DESKTOP",
        "RPG_FILE_DIR", "RPG_CONF_DIR",
    ):
        value = os.environ.get(key)
        if value:
            envs.append(f"{key}={value}")
    home = os.environ.get("HOME", "/root")
    root_home = "/root"
    envs.extend([
        f"HOME={root_home}",
        f"RPG_SESSION_HOME={home}",
        f"XDG_CONFIG_HOME={root_home}/.config",
        f"XDG_CACHE_HOME={root_home}/.cache",
        f"XDG_DATA_HOME={root_home}/.local/share",
    ])
    if not os.environ.get("XAUTHORITY"):
        xauth = Path(home) / ".Xauthority"
        if xauth.is_file():
            envs.append(f"XAUTHORITY={xauth}")
    cmd = [pkexec, env_bin, *envs, python, "-m", "respinguy_gui.main"]
    try:
        return subprocess.run(cmd).returncode
    except OSError:
        return 1


def prime_sudo(parent=None, lang: str = "fr") -> str:
    """Prépare l'élévation. Retourne sudo, pkexec, none ou cancelled."""
    global _SUDO_ASKPASS, _SUDO_PASSFILE, _SUDO_TMPDIR, _SUDO_ATEXIT, _NO_SUDO

    # Après un redémarrage de l'interface (changement de langue), réutilise
    # l'askpass déjà préparé par le processus précédent.
    if _SUDO_ASKPASS is None:
        env_askpass = os.environ.get("SUDO_ASKPASS")
        if env_askpass and Path(env_askpass).is_file():
            _SUDO_ASKPASS = Path(env_askpass)
            _SUDO_TMPDIR = _SUDO_ASKPASS.parent
            passfile = _SUDO_TMPDIR / "pass"
            if passfile.is_file():
                _SUDO_PASSFILE = passfile
            if not _SUDO_ATEXIT:
                atexit.register(cleanup_sudo)
                _SUDO_ATEXIT = True

    if _NO_SUDO:
        return "pkexec" if shutil.which("pkexec") else "none"
    if sudo_available():
        return "sudo"
    if _SUDO_ASKPASS is not None and os.environ.get("SUDO_ASKPASS"):
        return "sudo"
    if not shutil.which("sudo"):
        _NO_SUDO = True
        return "pkexec" if shutil.which("pkexec") else "none"

    state = sudo_user_state()
    if state == "no":
        _NO_SUDO = True
        return "pkexec" if shutil.which("pkexec") else "none"
    if state == "nopass":
        return "sudo"

    password = _ask_password(parent, lang)
    if password is None:
        if shutil.which("pkexec"):
            _NO_SUDO = True
            return "pkexec"
        return "cancelled"
    if not password:
        show_error(parent, i18n.tr(lang, "auth.title"), i18n.tr(lang, "auth.empty"))
        if shutil.which("pkexec"):
            _NO_SUDO = True
            return "pkexec"
        return "cancelled"

    runtime = os.environ.get("XDG_RUNTIME_DIR") or tempfile.gettempdir()
    try:
        tmpdir = Path(tempfile.mkdtemp(prefix="respinguy-sudo-", dir=runtime))
    except OSError:
        tmpdir = Path(tempfile.mkdtemp(prefix="respinguy-sudo-"))
    try:
        tmpdir.chmod(0o700)
        passfile = tmpdir / "pass"
        passfile.write_text(password + "\n", encoding="utf-8")
        passfile.chmod(0o600)
        script = tmpdir / "askpass.sh"
        script.write_text(
            "#!/bin/sh\ncat " + shlex.quote(str(passfile)) + "\n",
            encoding="utf-8",
        )
        script.chmod(0o700)
    except OSError as exc:
        shutil.rmtree(tmpdir, ignore_errors=True)
        if shutil.which("pkexec"):
            _NO_SUDO = True
            return "pkexec"
        show_error(parent, i18n.tr(lang, "auth.title"), i18n.tr(lang, "auth.prep_fail", detail=exc))
        return "cancelled"

    _SUDO_TMPDIR = tmpdir
    _SUDO_PASSFILE = passfile
    _SUDO_ASKPASS = script
    os.environ["SUDO_ASKPASS"] = str(script)
    if not _SUDO_ATEXIT:
        atexit.register(cleanup_sudo)
        _SUDO_ATEXIT = True

    try:
        proc = subprocess.run(
            ["sudo", "-A", "-v"],
            capture_output=True,
            text=True,
            timeout=20,
        )
    except (OSError, subprocess.TimeoutExpired) as exc:
        cleanup_sudo()
        if shutil.which("pkexec"):
            _NO_SUDO = True
            return "pkexec"
        show_error(parent, i18n.tr(lang, "auth.title"), i18n.tr(lang, "auth.failed", detail=exc))
        return "cancelled"
    if proc.returncode != 0:
        detail = (proc.stderr or proc.stdout or "").strip()
        cleanup_sudo()
        if shutil.which("pkexec"):
            _NO_SUDO = True
            return "pkexec"
        show_error(
            parent,
            i18n.tr(lang, "auth.title"),
            i18n.tr(lang, "auth.refused", detail=detail),
        )
        return "cancelled"
    return "sudo"


def cleanup_sudo() -> None:
    global _SUDO_ASKPASS, _SUDO_PASSFILE, _SUDO_TMPDIR
    for path in (_SUDO_ASKPASS, _SUDO_PASSFILE):
        try:
            if path is not None:
                path.unlink(missing_ok=True)
        except OSError:
            pass
    if _SUDO_TMPDIR is not None:
        shutil.rmtree(_SUDO_TMPDIR, ignore_errors=True)
    os.environ.pop("SUDO_ASKPASS", None)
    _SUDO_ASKPASS = None
    _SUDO_PASSFILE = None
    _SUDO_TMPDIR = None


def run_capture(cmd: list[str], timeout: int = 10) -> tuple[int, str, str]:
    try:
        proc = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=timeout,
            errors="replace",
        )
        return proc.returncode, proc.stdout, proc.stderr
    except (OSError, subprocess.TimeoutExpired) as exc:
        return 1, "", str(exc)


def read_config() -> dict[str, str]:
    script = r"""
export RPG_SOFT=1
. "$1" >/dev/null 2>&1
printf '%s\0' \
  "${RPGBUILDNAME-}" "${RPGHOME-}" "${KERNEL-}" "${ARCH-}" "${VMLINUZ-}" "${INITRD-}" \
  "${ROOTDIR-}" "${RPGCONFIGUSER-}" "${RPGCONFIGUSERPERS-}" "${HOME-}" "${RPG_LANG-}" \
  "${RPG_INSTALLER_NAME-}" "${RPG_INSTALLER_ICON-}" "${RPG_BOOT_IMAGE-}"
"""
    rc, out, err = run_capture(["bash", "-c", script, "bash", str(CONF_FILE)])
    values = out.split("\0")
    if rc != 0 or len(values) < 14:
        raise RuntimeError(err.strip() or "Impossible de lire la configuration.")
    keys = [
        "name", "out", "kernel", "arch", "vmlinuz", "initrd", "rootdir",
        "config_user", "config_pers", "home", "lang", "installer_name",
        "installer_icon", "boot_image",
    ]
    cfg = dict(zip(keys, values[:14]))
    if cfg["config_pers"]:
        cfg["mode"] = "pers"
    elif cfg["config_user"]:
        cfg["mode"] = "iso"
    else:
        cfg["mode"] = "none"
    if cfg["mode"] == "none":
        cfg["home"] = ""
    if cfg["lang"] not in LANG_NAMES:
        cfg["lang"] = "fr"
    if not cfg.get("installer_name"):
        cfg["installer_name"] = DEFAULT_INSTALLER_NAME
    return cfg


def detect_kernel() -> dict[str, str]:
    """Détecte le noyau et l'initrd via respinguy-kernel-detect."""
    helper = FILE_DIR / "respinguy-kernel-detect"
    rc, out, err = run_capture(["bash", str(helper)], timeout=20)
    if rc != 0:
        raise RuntimeError(err.strip() or "Détection du noyau impossible.")
    values: dict[str, str] = {}
    for line in out.splitlines():
        if "=" not in line:
            continue
        key, raw = line.split("=", 1)
        try:
            parts = shlex.split(raw)
        except ValueError:
            parts = [raw]
        values[key] = parts[0] if parts else ""
    return values


def _shell_quote(value: str) -> str:
    return shlex.quote(value or "")


def write_config(cfg: dict[str, str]) -> None:
    lines = [
        "# ResPinGuy - réglages de l'interface graphique",
        "# Ce fichier est prioritaire sur respinguy-config.",
        "# Le supprimer rétablit les valeurs par défaut.",
        "",
        f"RPGBUILDNAME={_shell_quote(cfg.get('name', ''))}",
        f"RPGHOME={_shell_quote(cfg.get('out', ''))}",
        f"RPG_LANG={_shell_quote(cfg.get('lang', 'fr'))}",
        f"RPG_INSTALLER_NAME={_shell_quote(cfg.get('installer_name') or DEFAULT_INSTALLER_NAME)}",
    ]
    mode = cfg.get("mode", "none")
    if mode == "iso":
        lines.append("RPGCONFIGUSER=1")
    elif mode == "pers":
        lines.append("RPGCONFIGUSERPERS=1")
    if mode != "none" and cfg.get("home"):
        lines.append(f"HOME={_shell_quote(cfg['home'])}")
    for key, var in (("kernel", "KERNEL"), ("vmlinuz", "VMLINUZ"),
                     ("initrd", "INITRD"), ("rootdir", "ROOTDIR")):
        value = cfg.get(key, "").strip()
        if value:
            lines.append(f"{var}={_shell_quote(value)}")
    for key, var in (("installer_icon", "RPG_INSTALLER_ICON"),
                     ("boot_image", "RPG_BOOT_IMAGE")):
        value = cfg.get(key, "").strip()
        if value:
            lines.append(f"{var}={_shell_quote(value)}")
    data = "\n".join(lines) + "\n"

    with tempfile.NamedTemporaryFile("w", encoding="utf-8", delete=False) as tmp:
        tmp.write(data)
        tmp_path = Path(tmp.name)
    try:
        rc, _, err = run_capture(["bash", "-n", str(tmp_path)])
        if rc != 0:
            raise RuntimeError(f"Configuration invalide : {err}")
        write_root_file(CONF_LOCAL, data)
    finally:
        tmp_path.unlink(missing_ok=True)


def write_root_file(path: Path, data: str) -> None:
    path = Path(path)
    if path.exists() and os.access(path, os.W_OK):
        path.write_text(data, encoding="utf-8")
        return
    if not path.exists() and os.access(path.parent, os.W_OK):
        path.write_text(data, encoding="utf-8")
        return

    with tempfile.NamedTemporaryFile("w", encoding="utf-8", delete=False) as tmp:
        tmp.write(data)
        tmp_path = Path(tmp.name)
    try:
        prefix = elevated_prefix()
        if not prefix:
            raise RuntimeError("sudo/pkexec est introuvable : impossible d'écrire la configuration.")
        cmd = prefix + [
            "sh", "-c",
            "cp -- {src} {dst} && chmod 644 {dst}".format(
                src=shlex.quote(str(tmp_path)),
                dst=shlex.quote(str(path)),
            ),
        ]
        proc = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            errors="replace",
        )
        if proc.returncode != 0:
            raise RuntimeError(proc.stderr.strip() or "Échec de l'écriture (élévation).")
    finally:
        tmp_path.unlink(missing_ok=True)


def list_disks() -> tuple[list[dict], str]:
    rc, out, err = run_capture(
        ["lsblk", "-J", "-dpno", "NAME,SIZE,MODEL,TYPE"], timeout=15
    )
    rows: list[dict] = []
    if rc == 0:
        try:
            data = json.loads(out)
            for dev in data.get("blockdevices", []):
                rows.append({
                    "name": dev.get("name") or "",
                    "size": (dev.get("size") or "").strip(),
                    "model": (dev.get("model") or "").strip(),
                    "type": dev.get("type") or "",
                })
        except json.JSONDecodeError:
            rows = []
    if not rows:
        # Anciennes versions de lsblk : sortie texte
        rc, out, err = run_capture(
            ["lsblk", "-dpno", "NAME,SIZE,MODEL,TYPE"], timeout=15
        )
        if rc != 0:
            raise RuntimeError(err.strip() or "lsblk a échoué.")
        for line in out.splitlines():
            parts = line.split(None, 3)
            if len(parts) < 2:
                continue
            rest = parts[3].split() if len(parts) > 3 else []
            rows.append({
                "name": parts[0],
                "size": parts[1],
                "model": " ".join(rest[:-1]),
                "type": rest[-1] if rest else "",
            })

    live = live_disk()
    disks = []
    for dev in rows:
        name = dev.get("name") or ""
        dtype = dev.get("type") or ""
        if not name.startswith("/dev/") or (dtype and dtype != "disk"):
            continue
        if any(name.startswith(p) for p in (
            "/dev/loop", "/dev/sr", "/dev/zram", "/dev/ram", "/dev/dm-", "/dev/md"
        )):
            continue
        if live and name == live:
            continue
        disks.append({
            "name": name,
            "size": (dev.get("size") or "").strip(),
            "model": (dev.get("model") or "").strip(),
        })
    disks.sort(key=lambda d: d["name"])
    return disks, live or ""


def live_disk() -> str:
    base = live_dir()
    if not base:
        return ""
    rc, out, _ = run_capture(["findmnt", "-n", "-o", "SOURCE", str(base)])
    source = out.strip().splitlines()[0] if rc == 0 and out.strip() else ""
    if not source:
        try:
            for line in Path("/proc/mounts").read_text(encoding="utf-8", errors="ignore").splitlines():
                parts = line.split()
                if len(parts) >= 2 and parts[1] == str(base):
                    source = parts[0]
                    break
        except OSError:
            pass
    if not source.startswith("/dev/"):
        return ""
    rc, out, _ = run_capture(["lsblk", "-n", "-o", "PKNAME", source])
    pk = out.strip().splitlines()[0] if rc == 0 and out.strip() else ""
    return f"/dev/{pk}" if pk else source


def tail_text(path: Path, lines: int = 200) -> str:
    try:
        path = Path(path)
        size = path.stat().st_size
        with path.open("rb") as fh:
            if size > 256 * 1024:
                fh.seek(size - 256 * 1024)
            data = fh.read()
        content = data.decode("utf-8", errors="replace")
    except OSError:
        return ""
    return "\n".join(content.splitlines()[-lines:])


def show_error(parent, title: str, text: str) -> None:
    dialog = Gtk.MessageDialog(
        transient_for=parent,
        modal=True,
        message_type=Gtk.MessageType.ERROR,
        buttons=Gtk.ButtonsType.CLOSE,
        text=title,
    )
    dialog.format_secondary_text(text)
    dialog.run()
    dialog.destroy()


def show_info(parent, title: str, text: str) -> None:
    dialog = Gtk.MessageDialog(
        transient_for=parent,
        modal=True,
        message_type=Gtk.MessageType.INFO,
        buttons=Gtk.ButtonsType.CLOSE,
        text=title,
    )
    dialog.format_secondary_text(text)
    dialog.run()
    dialog.destroy()


def show_text(parent, title: str, text: str, lang: str = "fr") -> None:
    dialog = Gtk.Dialog(title=title, transient_for=parent, modal=True)
    dialog.set_default_size(900, 560)
    dialog.add_button(i18n.tr(lang, "common.close"), Gtk.ResponseType.CLOSE)
    area = dialog.get_content_area()
    view = Gtk.TextView()
    view.set_editable(False)
    view.set_monospace(True)
    view.get_buffer().set_text(text or i18n.tr(lang, "common.empty_log"))
    scrolled = Gtk.ScrolledWindow()
    scrolled.set_hexpand(True)
    scrolled.set_vexpand(True)
    scrolled.add(view)
    area.pack_start(scrolled, True, True, 0)
    dialog.show_all()
    dialog.run()
    dialog.destroy()


def open_log(parent, title: str, path: Path, lang: str = "fr") -> None:
    show_text(parent, title, tail_text(path, 2000), lang)
