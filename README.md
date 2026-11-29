# ResPinGuy
## Créer une image ISO de son système Linux.

![ResPinGuy](https://respinguy.fopg.fr/logo-img-theme/logo/ResPinGuy-BF.png)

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
| `respinguy -b` | Créer l'image ISO |
| `respinguy -c` | Modifier la configuration |
| `respinguy -dep` | Vérifier et installer les dépendances |
| `respinguy -up` | Mettre à jour ResPinGuy |
| `respinguy -rm` | Supprimer ResPinGuy |
| `respinguy -h` | Aide |
| `respinguy -V` | Version |

Les options longues sont aussi disponibles : `--gui`, `--build`, `--config`,
`--deps`, `--update`, `--remove`, `--help`.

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
