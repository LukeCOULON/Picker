# picker

**English** | [Français](#français)

---

## English

A tiny, dependency-free terminal tool (Windows, Linux, macOS) that lets you browse your folders, tick files and folders, and then either:

- generate a **single self-contained Python script** (`restore.py`) that recreates every selected file when run, or
- pack the selection into a **zip archive**.

The generated `restore.py` has its own terminal interface: you pick the destination folder, exclude any files you don't want, and restore (or zip) the rest.

### Requirements

- Python 3.6 or newer
- No external packages
- A terminal with ANSI colour support (Windows Terminal, PowerShell, cmd on Windows 10+, any Linux/macOS terminal)

### Quick start

1. Save the script as `picker.py`.
2. Open a terminal in the folder you want to start from.
3. Run:

   ```
   python picker.py
   ```

Paths are stored relative to the folder where you launched the program, so launch it at the root of what you want to capture.

### Controls — picker

| Key | Action |
| --- | --- |
| Up / Down | Move in the list |
| Enter | Open the folder under the cursor |
| Esc | Go to the parent folder |
| A or Space | Tick / untick the item under the cursor |
| T | Tick everything in the current folder (press again to untick) |
| N | Create a new folder in the current folder |
| G | Generate `restore.py` from the selection |
| Z | Create `selection.zip` from the selection |
| Q | Quit |

Ticking a folder includes all of its contents.

### Controls — restore.py

**Step 1 — destination folder**

| Key | Action |
| --- | --- |
| Up / Down | Move in the list |
| Enter | Open the folder under the cursor |
| Esc | Go to the parent folder |
| A | Choose the current folder as destination |
| N | Create a new folder |
| Q | Quit |

**Step 2 — files**

| Key | Action |
| --- | --- |
| Up / Down | Move in the list |
| A or Space | Exclude / include the file |
| T | Include all / exclude all |
| G | Restore the included files |
| Z | Create `restauration.zip` in the destination folder with the included files |
| B | Go back and change the destination folder |
| Q | Quit |

Files that already exist in the destination are highlighted and will be overwritten.

### Good to know

- Files are stored inside `restore.py` encoded in base64, so binary files work too. The script is about 33% larger than the files it contains, so avoid selecting very large files.
- `restore.py` and `selection.zip` are written in the folder where `picker.py` was launched, and are never included in themselves.
- Regenerate `restore.py` after updating `picker.py`: an old `restore.py` keeps its old interface.
- Staying inside the starting folder (or below) is recommended. Going above it produces relative paths containing `..`.

---

## Français

Un petit outil en terminal, sans dépendance (Windows, Linux, macOS), qui permet de parcourir tes dossiers, de cocher des fichiers et des dossiers, puis soit de :

- générer **un seul script Python autonome** (`restore.py`) qui recrée tous les fichiers sélectionnés quand on l'exécute, soit de
- regrouper la sélection dans une **archive zip**.

Le `restore.py` généré a sa propre interface : tu choisis le dossier de destination, tu exclus les fichiers que tu ne veux pas, puis tu restaures (ou tu zippes) le reste.

### Prérequis

- Python 3.6 ou plus récent
- Aucun paquet externe
- Un terminal qui gère les couleurs ANSI (Windows Terminal, PowerShell, cmd sous Windows 10+, tout terminal Linux/macOS)

### Démarrage rapide

1. Enregistre le script sous le nom `picker.py`.
2. Ouvre un terminal dans le dossier de départ.
3. Lance :

   ```
   python picker.py
   ```

Les chemins sont enregistrés relativement au dossier où tu as lancé le programme : lance-le à la racine de ce que tu veux capturer.

### Commandes — picker

| Touche | Action |
| --- | --- |
| Haut / Bas | Se déplacer dans la liste |
| Entrée | Ouvrir le dossier sous le curseur |
| Échap | Remonter au dossier parent |
| A ou Espace | Cocher / décocher l'élément sous le curseur |
| T | Tout cocher dans le dossier courant (encore une fois pour tout décocher) |
| N | Créer un nouveau dossier dans le dossier courant |
| G | Générer `restore.py` à partir de la sélection |
| Z | Créer `selection.zip` à partir de la sélection |
| Q | Quitter |

Cocher un dossier inclut tout son contenu.

### Commandes — restore.py

**Étape 1 — dossier de destination**

| Touche | Action |
| --- | --- |
| Haut / Bas | Se déplacer dans la liste |
| Entrée | Ouvrir le dossier sous le curseur |
| Échap | Remonter au dossier parent |
| A | Choisir le dossier courant comme destination |
| N | Créer un nouveau dossier |
| Q | Quitter |

**Étape 2 — fichiers**

| Touche | Action |
| --- | --- |
| Haut / Bas | Se déplacer dans la liste |
| A ou Espace | Exclure / inclure le fichier |
| T | Tout inclure / tout exclure |
| G | Restaurer les fichiers inclus |
| Z | Créer `restauration.zip` dans le dossier de destination avec les fichiers inclus |
| B | Revenir en arrière pour changer le dossier de destination |
| Q | Quitter |

Les fichiers qui existent déjà dans la destination sont mis en évidence et seront écrasés.

### Bon à savoir

- Les fichiers sont stockés dans `restore.py` encodés en base64, donc les fichiers binaires fonctionnent aussi. Le script est environ 33 % plus gros que les fichiers qu'il contient : évite de sélectionner de très gros fichiers.
- `restore.py` et `selection.zip` sont écrits dans le dossier où `picker.py` a été lancé, et ne s'incluent jamais eux-mêmes.
- Régénère `restore.py` après avoir mis à jour `picker.py` : un ancien `restore.py` garde son ancienne interface.
- Il vaut mieux rester dans le dossier de départ (ou en dessous). Remonter plus haut produit des chemins relatifs contenant `..`.
