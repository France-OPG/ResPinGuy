# Journal des modifications

Toutes les modifications notables de ResPinGuy sont consignées ici.
Format inspiré de [Keep a Changelog](https://keepachangelog.com/fr/1.0.0/).
Les entrées les plus récentes sont en haut.

## [0.62] - 2026-12-02

### Ajouté
- Configuration avancée : **icône personnalisée de l'installeur live**
  (PNG/JPEG/SVG) et **image de fond du menu de démarrage**.
- Bouton « GRUB système » pour réutiliser l'image de fond du GRUB installé.
- Memtest86+ dans le menu de démarrage lorsqu'il est présent sur le système.
- Sous-menu « Avancé... » pour les options *no modeset* et *debug* (GRUB et
  ISOLINUX).

### Modifié
- En live, l'application ResPinGuy n'apparaît plus dans le menu démarrer :
  seul l'installateur est visible.
- Installateur graphique et texte : le titre affiche le **nom de l'image**,
  sans numéro de version.
- Le menu de démarrage utilise le nom de l'image et l'image
  `bootimg-rpg.png` par défaut au lieu de l'ancienne `bootimg.png` (supprimée).
- Les gestionnaires de fichiers du live exécutent directement les lanceurs,
  sans demander « script exécutable ».

## [0.61] - 2026-12-02

### Modifié
- README : logo ResPinGuy rétabli avec l'URL à jour du site
  (`ResPinGuy-512.png`).

## [0.60] - 2026-12-02

### Modifié
- README : suppression du logo distant en tête du fichier.

## [0.59] - 2026-12-02

### Modifié
- La fenêtre s'ouvre **centrée** et en **taille minimale** (700 × 460).
- Journal du build : ajout incrémental des lignes, défilement automatique
  uniquement si l'utilisateur est déjà en bas. Remonter dans les logs ne
  provoque plus de saut à chaque nouvelle ligne.
- Progression beaucoup plus précise : pourcentage réel de `mksquashfs` pendant
  la création du squashfs, avancement de la copie de `/etc`, et progression de
  la création de l'ISO calculée sur la taille écrite.

### Ajouté
- Champ **« Nom de l'installeur (live) »** dans la Configuration avancée
  (défaut : `Installer l'OS`).

### Corrigé
- L'icône « Installer l'OS » n'apparaît dans le menu qu'en **mode live**
  (`NoDisplay=true` sur le système installé, entrée visible créée par le live).
- Le nom de l'icône et du raccourci de bureau du live suit la configuration
  avancée.

## [0.58] - 2026-11-30

### Modifié
- Nouveau logo ResPinGuy (`ResPinGuy-BF.png`, fond transparent) intégré dans
  `assets/respinguy.svg`, qui reste le nom d'icône utilisé par les raccourcis
  et l'installateur.

## [0.57] - 2026-11-30

### Modifié
- Barre de progression du build forcée en **vert** (`#73ba25`) avec un fond bleu
  sombre, quel que soit le thème GTK.
- Le pourcentage n'est plus écrit dans la barre : il s'affiche à droite en
  **grand, gras et vert**, pour une meilleure lisibilité.

## [0.56] - 2026-11-30

### Ajouté
- Pendant un build, le bouton principal devient **« Annuler... »** (rouge) et
  permet d'arrêter le build en cours. Le script `respinguy-build` surveille un
  fichier témoin et arrête proprement ses processus enfants.
- Fermer la fenêtre pendant un build propose d'annuler et de quitter.

### Corrigé
- **Traductions de la GUI** : le menu ⚙, les libellés, les messages, les
  dialogues (configuration avancée, langues, dépendances, mise à jour,
  suppression), la progression et le journal suivent désormais la langue
  choisie (fr/en/es/de/pt). L'interface redémarre automatiquement au
  changement de langue.

## [0.55] - 2026-11-30

### Ajouté
- Si le compte n'est pas sudoers et que `pkexec` est disponible, la GUI se
  relance automatiquement en **root** après une seule authentification
  PolicyKit. Le titre indique « administrateur ».
- Si `pkexec` est annulé ou indisponible, la GUI reste en utilisateur et
  bascule sur PolicyKit pour les actions.

## [0.54] - 2026-11-30

### Corrigé
- Compte non sudoers : plus de demande de mot de passe sudo inutile.
  La GUI bascule sur PolicyKit (`pkexec`) et affiche un message clair.
- Détection des groupes d'administration (`sudo`, `wheel`, `admin`) pour
  éviter de demander un mot de passe qui ne peut pas fonctionner.
- En cas d'échec de l'authentification sudo, repli automatique sur `pkexec`
  s'il est disponible.

## [0.53] - 2026-11-30

### Modifié
- Authentification sudo demandée **une seule fois** au lancement de la GUI.
  Un askpass temporaire (supprimé à la fermeture) évite les demandes répétées
  pour les modifications, le build, les dépendances, la mise à jour et la
  suppression.
- Suppression du bouton redondant « Créer l'image ISO » : la page unique
  conserve seulement « Enregistrer et créer l'image ».
- Les champs et le menu sont grisés pendant le build, puis réactivés.

## [0.52] - 2026-11-30

### Corrigé
- Le menu engrenage ne s'ouvre plus automatiquement au lancement : il ne
  s'affiche qu'au clic.
- Configuration et Image ISO réunis sur une seule page, sans onglets.
- Pendant un build, les champs de configuration et le menu sont grisés ;
  ils sont réactivés à la fin.

## [0.51] - 2026-11-30

### Ajouté
- Menu engrenage en haut à gauche de la GUI : configuration avancée, langues,
  dépendances, mise à jour, suppression.
- Page de configuration simplifiée : nom, destination, version du noyau,
  architecture et interrupteur d'inclusion de `/home`.
- Configuration avancée : version du noyau, vmlinuz, initrd, dossiers inclus,
  mode et dossier `/home`, avec détection automatique.
- Détecteur `respinguy-kernel-detect` : distro, noyau, vmlinuz et initrd dans
  `/boot` ou à la racine, chemins manuels pour LFS.
- Utilisation d'un initrd système compatible `dmsquash-live` si disponible,
  sinon génération par dracut.

### Modifié
- dracut devient optionnel dans la vérification des dépendances : le build
  bloque seulement si aucun initrd live utilisable n'est fourni.
- Nom par défaut : `ResPinGuy-Custom`.

## [0.50] - 2026-11-29

### Corrigé
- `respinguy -dep` n'affiche plus deux fois « Vérification des dépendances... ».
- `respinguy -v` est accepté comme `-V` / `--version`.
- `install` ne double plus non plus la ligne de vérification.

## [0.49] - 2026-11-29

### Corrigé
- `respinguy -dep` vérifie d'abord les dépendances et n'installe que si
  nécessaire : plus de « 0 dépendance(s) installée(s) » quand tout est déjà OK.
- `respinguy-app-dep-force-install` affiche « Aucune dépendance à installer. »
  au lieu de « 0 dépendance(s) installée(s) » et ne demande plus de relancer.
- `install` vérifie les dépendances avant de lancer l'installation forcée.

## [0.48] - 2026-11-29

### Corrigé
- `respinguy -g` fonctionne aussi quand on est connecté en root : la GUI est
  relancée avec l'utilisateur de la session graphique (`SUDO_USER`, `loginctl`
  ou `who`), sinon en root avec un avertissement.
- `install -g` suit le même chemin.

## [0.47] - 2026-11-29

### Modifié
- Suppression des options `respinguy -b` et `respinguy -c` : la création de
  l'ISO et la configuration passent uniquement par le menu TUI ou la GUI.
- Aide, README et documentation mis à jour en conséquence.

## [0.46] - 2026-11-29

### Modifié
- Commandes unifiées autour de `respinguy` :
  - `respinguy` : menu texte ;
  - `respinguy -g` : interface graphique ;
  - `respinguy -b` : créer l'image ISO ;
  - `respinguy -c` : configuration ;
  - `respinguy -dep` : vérifier/installer les dépendances ;
  - `respinguy -up` : mise à jour ;
  - `respinguy -rm` : suppression ;
  - `respinguy -h` / `-V` : aide / version.
- En live : `install` (texte) et `install -g` (graphique).
- Suppression des commandes séparées `respinguy-g`, `respinguy-config`,
  `respinguy-build`, `respinguy-app-up`, `respinguy-app-dep`,
  `respinguy-app-dep-force-install`, `respinguy-app-rm`, `rpg-install`.

## [0.45] - 2026-11-26

### Corrigé
- Suppression des bordures blanches : fenêtre/décoration, en-tête du notebook
  et zone vide à droite des onglets.
- Onglets et champs sans bordure claire parasite ; thème plus propre.

## [0.44] - 2026-11-26

### Modifié
- Thème : le noir passe à `#141414` (interface graphique, écrans TUI et icône).

### Corrigé
- Live : une seule icône « Installer ResPinGuy » est créée sur le bureau.
  L'icône « ResPinGuy » ajoutée automatiquement est retirée ; l'icône ajoutée
  manuellement par l'utilisateur est conservée.
- LXDE/PCManFM : `quick_exec=1` pour lancer directement les raccourcis, sans la
  boîte « Le fichier texte … semble être un script exécutable ».

## [0.43] - 2026-11-26

### Corrigé
- Thème GTK : fond noir appliqué à tout le contenu (fenêtre, notebook, stack,
  viewport, champs et zones de texte), boutons et libellés lisibles.
- Page « Créer l'image ISO » : titre et consigne explicites.

## [0.42] - 2026-11-26

### Corrigé
- Icônes du bureau du live : fichiers `.desktop` ASCII minimaux, `Exec` via
  `/bin/bash` et un lanceur dédié, nettoyage des BOM/CRLF et permissions 0755.
- Création des deux icônes « ResPinGuy » et « Installer ResPinGuy ».
- Le lanceur graphique affiche un message clair si `respinguy-g` ou GTK3 est
  absent, au lieu d'une erreur « entrée de bureau invalide ».

## [0.41] - 2026-11-26

### Ajouté
- Interface graphique `respinguy-g` (GTK3 + Python/PyGObject) :
  - installateur graphique en live : disques, options, confirmation,
    progression, journal et redémarrage ;
  - fenêtre de configuration et de build sur système installé ;
  - icône « Installer ResPinGuy » sur le bureau du live ;
  - thème ResPinGuy (noir/jaune/bleu/vert/rouge) ;
  - fallback vers l'interface texte si GTK3/PyGObject est absent.
- Dépendances graphiques optionnelles (PyGObject + GTK3) installées
  automatiquement sur un système avec bureau.
- Lanceurs `.desktop`, icône SVG et commande `respinguy-g`.

### Modifié
- L'installateur accepte `RPG_LOG` et `RPG_STATUS` pour être piloté par l'interface
  graphique.

## [0.40] - 2026-11-26

### Ajouté
- Build intégré à l'interface : le script tourne en arrière-plan, la progression
  (barre + étape) s'affiche dans la TUI, et le journal est accessible en cas
  d'erreur.
- Installateur avec interface whiptail/dialog (même thème) : sélection du disque
  par menu, confirmations, nom de machine et mots de passe, puis progression
  dans l'interface (l'installation tourne en arrière-plan) et journal
  consultable en cas d'erreur.
- En live, la commande `install` lance l'installateur (aussi disponible en
  shell interactif via bash/zsh). `respinguy-install` n'est plus installé ;
  `rpg-install` reste comme raccourci.

### Modifié
- L'installateur n'utilise plus un `tee` global (compatible whiptail) ; les
  sorties des commandes longues vont dans le journal.
- Hors live, `install` reste la commande système (coreutils) : le wrapper
  `/usr/local/bin/install` ne détourne l'installation que dans le live.

## [0.39] - 2026-11-25

### Ajouté
- Build sans appuyer sur Entrée : les pauses sont remplacées par une attente
  d'une seconde.
- Barres de progression colorées (même palette) pendant le build et
  l'installateur, avec les étapes et les pourcentages.
- Auto-sudo : `respinguy` et ses commandes demandent directement le mot de passe
  sudo au lieu d'exiger un shell root.
- Mode live : seule l'installation est autorisée. Nouvelle commande
  `rpg-install` (et fonction `install` dans le shell du live).
- Live sans mot de passe : autologin du compte principal, mot de passe vide et
  `sudo` sans mot de passe (live uniquement ; le `/etc` d'origine est restauré
  à l'installation).

## [0.38] - 2026-11-25

### Corrigé
- PATH complet forcé dans tous les scripts : les outils de `/usr/sbin`
  (`parted`, `mkfs.ext4`, `mkfs.vfat`, `blkid`, `grub-install`) sont maintenant
  détectés même si le shell root n'a pas `/usr/sbin` dans son PATH.
- Installation de `grub-common` (`grub-install`/`grub-mkconfig`) ajoutée à
  l'installation automatique.

## [0.37] - 2026-11-25

### Modifié
- `respinguy` installe automatiquement les dépendances manquantes **au
  démarrage** : paquets via le gestionnaire de la distribution, puis compilation
  depuis les sources si nécessaire. Il ne refuse de démarrer que si
  l'installation échoue.

## [0.36] - 2026-11-25

### Modifié
- Les outils de l'installateur (`parted`, `unsquashfs`, `mkfs.ext4`, `blkid`,
  `tar`, `mkfs.vfat`/`mkfs.fat`, `grub-install`, `grub-mkconfig`) sont désormais
  **obligatoires** : `respinguy` refuse de démarrer s'ils manquent.
- Les outils UEFI de build (`grub-mkstandalone`, modules GRUB EFI, `mcopy`)
  restent optionnels (ISO BIOS uniquement s'ils manquent).

## [0.35] - 2026-11-25

### Ajouté
- `install` installe automatiquement les dépendances via le gestionnaire de
  paquets détecté (apt, dnf, yum, pacman, zypper, emerge).
- `respinguy` refuse de démarrer si une dépendance obligatoire manque.
  Contournement : `RPG_SKIP_DEPS=1 respinguy`.
- `respinguy-deps-source` : compilation des outils essentiels depuis les
  sources pour LFS / distributions sans gestionnaire de paquets (expérimental,
  GRUB exclu).

### Modifié
- Vérification des modules dracut `squash` et `dmsquash-live`.
- `respinguy-app-dep-force-install` installe aussi `e2fsprogs` et `whiptail`.

## [0.34] - 2026-11-24

### Modifié
- Détection UEFI : accepte `mkfs.fat` quand `mkfs.vfat` n'existe pas
  (certaines installations de `dosfstools` ne fournissent que ce nom).
- L'installateur accepte également `mkfs.fat`/`mkfs.vfat`.

## [0.33] - 2026-11-24

### Modifié
- Le build et la vérification des dépendances indiquent précisément quel outil
  UEFI manque (`grub-mkstandalone`, modules GRUB EFI, `mkfs.vfat`, `mcopy`).
- Le menu des dépendances propose l'installation automatique aussi quand seuls
  les outils optionnels (UEFI, installateur) manquent.

## [0.32] - 2026-11-24

### Ajouté
- Numéro de version affiché en haut à droite de l'interface (au format `0.32`).
- Fichier `ResPinGuy-File/VERSION` : source unique du numéro de version.

## [0.31] - 2026-11-23

### Ajouté
- Interface texte (TUI) lancée par `respinguy` : accueil, build, configuration,
  dépendances, mise à jour, suppression, aide.
- Interface multilingue : français (par défaut), anglais, espagnol, allemand,
  portugais. Choix via le menu principal ou `respinguy --lang`, mémorisé dans
  `respinguy-config.local` (`RPG_LANG`). Traductions dans `ResPinGuy-File/lang/`.
- Interface adaptative : la hauteur et la largeur des écrans sont recalculées
  à chaque affichage, y compris après un redimensionnement du terminal.
- Palette de l'interface :
  fond noir, texte jaune `#ffb516`, cadre bleu `#1d2f52`.
  Sélection : texte jaune sur fond vert `#73ba25`.
  Boutons Valider/Quitter : texte jaune sur fond rouge `#ee0000`.
  « ResPinGuy » est affiché à gauche.
  Thème whiptail (couleurs terminal approchantes) et équivalent ANSI truecolor
  exact pour le menu texte.
- Redimensionnement : le menu texte détecte la taille toutes les 250 ms et se
  redessine immédiatement. Les écrans whiptail reprennent la nouvelle taille
  au prochain écran (limite de newt). `RPG_UI_ENGINE=basic` force le menu texte.
- Thème « danger » (rouge) pour les actions destructives et les erreurs.
- Souris dans le menu texte : clic gauche pour sélectionner une entrée, clic
  sur `q)` pour revenir. Désactivable avec `RPG_NO_MOUSE=1`.
- ISO hybrides **BIOS + UEFI** (GRUB EFI) quand les outils UEFI sont présents.
- Démarrage par **label ISO** (`root=live:CDLABEL=...`) : CD/DVD et clé USB,
  sans dépendre de `/dev/sr0`.
- Réglages de compatibilité live : `selinux=0`, `apparmor=0`, overlayfs,
  `/etc/crypttab` neutralisé.
- Détection des outils UEFI (`grub-mkstandalone`/`grub2-mkstandalone`,
  `dosfstools`, `mtools`) avec repli BIOS s'ils sont absents.
- Installateur live (`respinguy-install` + entrée TUI) : disque entier, GPT/MBR,
  ext4, GRUB, restauration du `/etc` d'origine, initramfs, mots de passe.
- `respinguy-build` : archive `LiveOS/etc-original.tar` pour l'installateur et
  exclusion de `/boot/efi` du squashfs.
- Accès direct : `respinguy --build`, `--config`, `--deps`, `--help`.
- Moteur d'affichage : `whiptail`, sinon `dialog`, sinon menu texte simple
  (aucune nouvelle dépendance obligatoire).
- Fichier `respinguy-config.local` : réglages enregistrés par l'interface,
  prioritaires sur `respinguy-config`.
- Migration automatique des anciennes configurations : ajout de deux lignes de
  compatibilité, sans écraser la configuration existante.
- `.gitattributes` : fins de ligne LF forcées (développement sous Windows).
- Section « Interface interactive » dans la documentation.

### Modifié
- `respinguy-build` : menus BIOS et UEFI générés avec le label ISO ; xorriso
  produit une image hybride (El Torito EFI + GPT) quand l'UEFI est disponible.
- Accueil simplifié : dépendances, mise à jour, suppression, langue et aide
  sont regroupées dans un sous-menu « Paramètres et info ».
- `ResPinGuy-File/respinguy` : la simple liste d'aide est remplacée par la TUI.
- `ResPinGuy-CMD/respinguy` : transmet les arguments à la TUI.
- `ResPinGuy-CMD/respinguy-config` : ouvre la page Configuration de la TUI.
- `ResPinGuy-File-Config/respinguy-config` : détection du kernel factorisée,
  prise en charge des surcharges locales, vérification de
  `RPGCONFIGUSER` / `RPGCONFIGUSERPERS`.
- `install`, `ResPinGuy-File/respinguy-app-up`, `ResPinGuy-File/respinguy-app-rm` :
  7 commandes au lieu de 6.
- `ResPinGuy-File/respinguy-app-up` : supprime `/tmp/ResPinGuy` avant le clone.

### Corrigé
- Le dossier `/etc` du live était injecté depuis un dossier temporaire dont le
  nom n'était pas `etc` : le squashfs n'avait donc pas de `/etc` et le live ne
  pouvait pas démarrer. Le dossier temporaire est maintenant créé sous un chemin
  se terminant par `/etc`.
- `respinguy-config` éditait `respinguy-app-dep-force-install` au lieu du
  fichier de configuration.
- `respinguy-app-dep-force-install` n'était pas installée dans `/usr/bin`.
- `respinguy-app-up` échouait si `/tmp/ResPinGuy` existait déjà.
- Le dossier de sortie du build est maintenant validé : les dossiers système
  sont refusés, car le build exécute `rm -rf "$RPGHOME"`.

### Supprimé
- Mention « The Kompiler » retirée du README, de la documentation et de
  l'interface (nom du projet : ResPinGuy).

### Sécurité
- `update` et `remove` utilisent `exec` : le script courant ne continue pas à
  être lu pendant que ses fichiers sont remplacés ou supprimés.
