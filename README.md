# ResPinGuy
## Créer une image ISO de son système Linux.

![ResPinGuy](https://respinguy.fopg.fr/logo-img-theme/logo/ResPinGuy-512.png)

### Dépendances

- git
- wget
- sudo
- bash
- sh
- nano
- uname (avec prise en charge de `-r` et `-m`)
- mksquashfs (squashfs-tools)
- dracut (modules `squash` et `dmsquash-live`)
- xorriso
- grub-mkstandalone ou grub2-mkstandalone (UEFI, recommandé)
- mkfs.vfat (dosfstools) et mcopy (mtools) pour l'UEFI
- parted, unsquashfs, mkfs.ext4, blkid et grub-install (installateur live)

### Installation

Depuis le dépôt :

```bash
git clone https://github.com/France-OPG/ResPinGuy.git
cd ResPinGuy
sudo bash install
```

Ou avec le script du site :

```bash
wget respinguy.fopg.fr/ftp/file/rpg-ins && sudo bash rpg-ins
```

### Commandes

Toutes les actions passent par la commande `respinguy`. Elle demande
automatiquement `sudo` si nécessaire.

| Commande | Rôle |
|---|---|
| `respinguy` | Menu texte (TUI) |
| `respinguy -g` | Interface graphique |
| `respinguy -dep` | Vérifier et installer les dépendances |
| `respinguy -up` | Mettre à jour ResPinGuy |
| `respinguy -rm` | Supprimer ResPinGuy |
| `respinguy -h` | Aide |
| `respinguy -v, -V` | Version |

Les options longues sont aussi disponibles : `--gui`, `--deps`, `--update`,
`--remove`, `--help`.

### Interface graphique

`respinguy -g` ouvre la GUI (GTK3). La page d'accueil reste simple :

- nom de l'image et dossier de destination ;
- version du noyau et architecture (affichage) ;
- interrupteur pour inclure les fichiers utilisateur `/home` ;
- bouton « Enregistrer et créer l'image ».

Le menu **⚙** en haut à gauche donne accès à la configuration avancée
(noyau, vmlinuz, initrd, dossiers inclus, mode `/home`), aux langues, aux
dépendances, à la mise à jour et à la suppression.

### En live

| Commande | Rôle |
|---|---|
| `install` | Installer le système (texte) |
| `install -g` | Installer le système (graphique) |

L'icône **Installer ResPinGuy** du bureau lance directement l'interface
graphique. Hors live, `install` reste la commande système standard.

### Documentation

[Documentation](https://github.com/France-OPG/ResPinGuy/blob/main/documentation.md)

&copy; 2023 [ResPinGuy](https://respinguy.fopg.fr/)
