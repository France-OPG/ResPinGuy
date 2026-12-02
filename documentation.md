# ResPinGuy
## Créer une image ISO de son système Linux.
## Documentation Officiel

### Rappel des dépendances :
- git
- wget
- sudo
- bash
- sh
- nano
- uname (avec prise en charge de -r et -m)
- mksquashfs (avec prise en charge de -comp xz, la dépendance est généralement appelée: squashfs-tools)
- dracut (avec prise en charge des modules squash et dmsquash-live)
- xorriso
- grub-mkstandalone ou grub2-mkstandalone (UEFI, recommandé)
- mkfs.vfat (dosfstools) et mcopy (mtools) pour l'UEFI
- parted, unsquashfs, mkfs.ext4, blkid et grub-install (installateur live, obligatoire)


### Installation des dépendances

- `sudo bash install` détecte la distribution et installe automatiquement les
  paquets manquants (apt, dnf, yum, pacman, zypper, emerge).
- Au démarrage, `respinguy` installe automatiquement les dépendances manquantes :
  paquets via le gestionnaire de la distribution, puis compilation depuis les
  sources si nécessaire. Il ne refuse de démarrer que si l'installation échoue
  (contournement : `RPG_SKIP_DEPS=1 respinguy`).
- Les outils de l'installateur (`parted`, `unsquashfs`, `mkfs.ext4`, `blkid`,
  `tar`, `mkfs.vfat`/`mkfs.fat`, `grub-install`, `grub-mkconfig`) sont
  **obligatoires**.
- Sans gestionnaire de paquets (LFS, distributions indépendantes) :
  `sudo /usr/share/ResPinGuy-File/respinguy-deps-source` tente de compiler
  depuis les sources (`zlib`, `xz`, `squashfs-tools`, `xorriso`, `dracut`,
  `e2fsprogs`, `dosfstools`, `mtools`, `parted`). **Expérimental** : nécessite
  un compilateur C, `make`, `tar` et `wget`/`curl`. GRUB n'est pas compilé.

### Dépannage : outils non trouvés

Si `parted`, `mkfs.ext4`, `mkfs.vfat`, `blkid` ou `grub-install` sont signalés
manquants alors qu'ils sont installés, c'est un PATH sans `/usr/sbin`.
Les scripts ResPinGuy forcent désormais un PATH complet. Sur une ancienne
version :

```bash
echo $PATH
sudo env PATH="/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin" respinguy
```

Ou lancez un vrai shell root (`su -`) plutôt que `su`.

### Confort et mode live

- Le build ne demande plus d'appuyer sur Entrée : chaque étape attend 1 seconde.
- Pendant le build, la progression (barre + étape) s'affiche dans l'interface ;
  le script tourne en arrière-plan et le journal est accessible en cas d'erreur.
- Barres de progression colorées pendant le build et l'installation.
- L'installateur utilise une interface whiptail/dialog (même thème) : sélection
  du disque par menu, confirmations, nom de machine et mots de passe, puis
  progression (l'installation tourne en arrière-plan) et journal en cas d'erreur.
- Les commandes demandent automatiquement le mot de passe sudo si l'utilisateur
  est sudoers (plus besoin de lancer un shell root).
- En mode live, `respinguy` sans option affiche seulement les commandes
  d'installation : `install` (texte), `install -g` (graphique) ou
  `respinguy -g`.
- Le live démarre sans mot de passe : autologin du compte principal, mot de
  passe vide et `sudo` sans mot de passe. Ces réglages ne concernent que le
  live ; le `/etc` d'origine est restauré sur le disque installé.


### Interface interactive

La commande `respinguy` ouvre un menu plein écran :

```bash
sudo respinguy
```

Actions disponibles :
- Créer l'image ISO (avec un résumé avant lancement)
- Configuration (nom, dossier de sortie, home, kernel, dossiers inclus)
- Paramètres et info : dépendances, mise à jour, suppression, langue, aide

L'interface utilise `whiptail` (ou `dialog`) lorsqu'il est disponible,
sinon un menu texte simple. Aucune dépendance supplémentaire n'est obligatoire.
L'affichage s'adapte automatiquement à la taille de la fenêtre.

Les réglages choisis dans l'interface sont enregistrés dans
`/usr/share/ResPinGuy-File-Config/respinguy-config.local`.
Ce fichier est prioritaire sur `respinguy-config` et peut être supprimé
pour revenir aux valeurs par défaut (menu Configuration > Réinitialiser).


### Langues

L'interface est disponible en cinq langues :

- français (par défaut)
- anglais
- espagnol
- allemand
- portugais

Changement de langue :

```bash
sudo respinguy --lang
```

ou menu principal > Paramètres et info > Langue.

Le choix est mémorisé dans `/usr/share/ResPinGuy-File-Config/respinguy-config.local`
(`RPG_LANG`). Surcharge ponctuelle :

```bash
sudo -E RPG_LANG=en respinguy
```

Les fichiers de traduction se trouvent dans `/usr/share/ResPinGuy-File/lang/`.
Une clé absente d'une traduction retombe automatiquement sur le français.


### Souris

La souris est prise en charge dans le **menu texte** (`RPG_UI_ENGINE=basic`) :

- clic gauche sur une entrée pour la sélectionner ;
- clic sur la ligne `q)` pour revenir ou quitter.

Pendant l'affichage du menu, le terminal capture la souris (la sélection de texte
à la souris est donc désactivée). Pour la retrouver :

```bash
sudo RPG_UI_ENGINE=basic RPG_NO_MOUSE=1 respinguy
```

`whiptail`/newt ne permet pas d'activer la souris de façon fiable.
`dialog`, s'il est installé, la gère nativement (`RPG_UI_ENGINE=dialog`).


### Compatibilité de démarrage

L'ISO générée est hybride :

- **BIOS** via isolinux ;
- **UEFI** via GRUB (si les outils UEFI sont installés) ;
- démarrage depuis **CD/DVD** ou **clé USB** (écriture avec `dd`).

Le démarrage utilise le **label de l'ISO** (`root=live:CDLABEL=...`) et non
`/dev/sr0` : il fonctionne même si le lecteur n'est pas `sr0`, et depuis une
clé USB.

Réglages de compatibilité appliqués au live :

- `selinux=0` et `apparmor=0` (évite les blocages liés aux labels du système source) ;
- overlayfs pour la couche inscriptible ;
- `/etc/fstab` et `/etc/crypttab` du système source neutralisés ;
- services réseau et plymouth bloquants masqués.

Distributions prévues pour la création : Debian/Ubuntu et dérivés,
Fedora/RHEL/CentOS et dérivés, openSUSE, Arch/Manjaro/CachyOS et dérivés,
Gentoo. LFS fonctionne si `dracut` (module `dmsquash-live`), `squashfs-tools`,
`xorriso`, GRUB EFI, `dosfstools` et `mtools` sont installés.

Limites physiques :

- **Secure Boot** doit être désactivé : le GRUB généré n'est pas signé.
- Les pilotes sont ceux du **noyau du système source**. Un noyau de distribution
  standard couvre la plupart du matériel, mais les pilotes propriétaires
  (NVIDIA, etc.) et certains firmwares doivent être installés sur la source
  avant de créer l'ISO.
- Une ISO créée sur une distribution reste une copie de **cette** distribution ;
  elle ne devient pas une ISO Debian ou Fedora.


### Interface graphique

`respinguy -g` est l'interface graphique (GTK3 + Python/PyGObject) :

- sur un système installé : configuration et création de l'ISO ;
- en live : installateur graphique uniquement (comme la TUI) ;
- une icône « Installer l'OS » est placée sur le bureau du live ; son nom est
  réglable dans la Configuration avancée ; l'application ResPinGuy elle-même
  est masquée du menu démarrer en live ;
- si GTK3/PyGObject est absent, l'interface texte reste disponible.

Les actions privilégiées utilisent `sudo` (live, sans mot de passe) ou `pkexec`
(système installé, avec l'agent PolicyKit du bureau).

Si vous êtes connecté en root, `respinguy -g` relance la GUI avec l'utilisateur
de la session graphique (`SUDO_USER`, `loginctl` ou `who`).

Le mot de passe sudo est demandé **une seule fois** au lancement de la GUI.
L'authentification temporaire est supprimée à la fermeture ; le build et les
autres actions ne redemandent plus le mot de passe.

Si le compte n'est pas sudoers, la GUI se relance automatiquement en **root**
via PolicyKit (`pkexec`), après une seule authentification. Le titre indique
« administrateur ». Si `pkexec` est annulé ou indisponible, elle reste en
utilisateur et bascule sur `pkexec` pour les actions.

Pour que l'interface graphique soit présente dans le live, installez les
dépendances GTK3/PyGObject sur la machine source avant de construire l'ISO
(`install` le fait automatiquement si un bureau est détecté).

La première version de la GUI est en français ; les traductions sont désormais
disponibles en 5 langues (fr/en/es/de/pt), y compris le menu ⚙ et les
dialogues. Le changement de langue redémarre automatiquement l'interface.

Dépendances : `python3-gi` et `gir1.2-gtk-3.0` (Debian/Ubuntu),
`python3-gobject` + `gtk3` (Fedora, openSUSE), `python-gobject` + `gtk3`
(Arch), `dev-python/pygobject` + `x11-libs/gtk+:3` (Gentoo).

#### Page de configuration

La page par défaut est unique : configuration et création de l'image au même
endroit. Les champs sont grisés pendant le build. Le bouton principal devient
**« Annuler... »** (rouge) pendant un build et permet de l'arrêter. Le menu ⚙
ne s'ouvre qu'au clic.

Elle reste volontairement simple :

- nom de l'image (par défaut `ResPinGuy-Custom`) ;
- dossier de destination (par défaut `/home/ResPinGuy`) ;
- version du noyau (affichage seul) ;
- architecture (affichage seul) ;
- interrupteur « Ajouter les fichiers utilisateur (/home/*) dans l'image ».

Les champs techniques sont dans **Configuration avancée**.

#### Menu engrenage

Le bouton engrenage en haut à gauche ouvre :

- Configuration avancée ;
- Langues ;
- Vérifier / installer les dépendances ;
- Mettre à jour ResPinGuy ;
- Supprimer ResPinGuy.

#### Configuration avancée et détection

La configuration avancée permet de régler :

- la version du noyau ;
- le chemin de `vmlinuz` ;
- le chemin de l'initrd ;
- les dossiers inclus dans le squashfs ;
- le mode `/home` (aucun, ISO, persistance) et le dossier à inclure ;
- le nom de l'installeur affiché dans le live (défaut : `Installer l'OS`) ;
- l'icône personnalisée de l'installeur (PNG, JPEG ou SVG) ;
- l'image de fond du menu de démarrage : image ResPinGuy par défaut
  (`bootimg-rpg.png`), image du GRUB système ou fichier personnalisé.

Le bouton de détection utilise `respinguy-kernel-detect` : il lit
`/etc/os-release` et cherche le noyau et l'initrd dans `/boot` ou à la racine,
selon la distribution (Debian, Fedora, Arch, openSUSE, Gentoo, Alpine, Void,
LFS/inconnue). Les chemins restent modifiables à la main.

Le build utilise l'initrd fourni s'il contient `dmsquash-live` ; sinon il le
génère avec dracut. Il s'arrête si le noyau, l'architecture ou un initrd live
utilisable manquent.

Les menus de démarrage (GRUB UEFI et ISOLINUX) affichent le nom de l'image.
Les options *no modeset* et *debug* sont regroupées dans un sous-menu
« Avancé... ». Memtest86+ est ajouté automatiquement s'il est installé.

### Installateur (live uniquement)

Depuis le live, `install` lance l'installateur texte et `install -g`
l'installateur graphique (ou l'icône « Installer l'OS » du bureau et du menu).
Hors live, l'icône est masquée du menu et `install` reste la commande système
standard (coreutils) : le détournement n'agit qu'en mode live.

- Lancement uniquement si le système a démarré en live (`root=live:` / `rd.live.image`).
- Prérequis obligatoires : `parted`, `unsquashfs`, `mkfs.ext4`, `blkid`, `tar`,
  `mkfs.vfat`/`mkfs.fat`, GRUB (`grub-install`, `grub-mkconfig`).
- Efface **tout le disque** sélectionné, après double confirmation.
- GPT + ESP (UEFI) ou MBR (BIOS), racine **ext4**.
- Copie le rootfs du squashfs, restaure le `/etc` d'origine (archive
  `LiveOS/etc-original.tar`), régénère le fstab, GRUB et l'initramfs.
- Mots de passe root/utilisateur au choix.
- Secure Boot doit rester désactivé.

Limites du MVP : pas de dual boot, pas de btrfs/LVM/RAID/chiffrement, GRUB
uniquement, et on installe la distribution du live (ce n'est pas un installateur
Debian/Fedora générique).

L'ISO doit être reconstruite avec cette version : l'archive `/etc` et le script
d'installation sont ajoutés au build.


### Commandes

Toutes les actions passent par `respinguy`. La commande demande automatiquement
`sudo` si nécessaire.

| Commande | Rôle |
|---|---|
| `respinguy` | Menu texte (TUI) |
| `respinguy -g` | Interface graphique |
| `respinguy -dep` | Vérifier et installer les dépendances |
| `respinguy -up` | Mettre à jour ResPinGuy |
| `respinguy -rm` | Supprimer ResPinGuy |
| `respinguy -h` | Aide |
| `respinguy -v, -V` | Version |
| `install` | Installer le système (live, texte) |
| `install -g` | Installer le système (live, graphique) |

Les options longues sont aussi disponibles : `--gui`, `--deps`, `--update`,
`--remove`, `--help`.

En live, `respinguy` sans `-g` affiche uniquement les commandes d'installation ;
`respinguy -g` ouvre l'installateur graphique.

&copy; 2023 [ResPinGuy](https://respinguy.fopg.fr/)