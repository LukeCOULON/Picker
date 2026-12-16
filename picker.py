import os
import sys
import shutil
import base64
import inspect
import zipfile

IS_WIN = os.name == "nt"
if IS_WIN:
    import msvcrt
else:
    import termios
    import tty

# --- Styles (codes ANSI) -----------------------------------------------
RESET = "\033[0m"
BOLD = "\033[1m"
DIM = "\033[2m"
REV = "\033[7m"
GREEN = "\033[32m"
YELLOW = "\033[33m"
BLUE = "\033[94m"
CYAN = "\033[36m"
GRAY = "\033[90m"
STYLE_NAMES = ("RESET", "BOLD", "DIM", "REV", "GREEN", "YELLOW", "BLUE", "CYAN", "GRAY")


# --- Outils d'affichage (aussi recopiés dans restore.py) ----------------
def get_key():
    if IS_WIN:
        c = msvcrt.getwch()
        if c in ("\x00", "\xe0"):
            c2 = msvcrt.getwch()
            return {"H": "up", "P": "down", "K": "left", "M": "right"}.get(c2, "")
        if c == "\r":
            return "enter"
        if c == "\x1b":
            return "esc"
        if c == "\x03":
            return "q"
        return c.lower()
    fd = sys.stdin.fileno()
    old = termios.tcgetattr(fd)
    try:
        tty.setraw(fd)
        c = os.read(fd, 1).decode("utf-8", "ignore")
        if c == "\x1b":
            import select
            if select.select([fd], [], [], 0.05)[0]:
                c2 = os.read(fd, 1).decode("utf-8", "ignore")
                if c2 in ("[", "O"):
                    c3 = os.read(fd, 1).decode("utf-8", "ignore")
                    return {"A": "up", "B": "down", "C": "right", "D": "left"}.get(c3, "")
                return ""
            return "esc"
        if c in ("\r", "\n"):
            return "enter"
        if c == "\x03":
            return "q"
        return c.lower()
    finally:
        termios.tcsetattr(fd, termios.TCSADRAIN, old)


def clear():
    os.system("cls" if IS_WIN else "clear")


def setup_terminal():
    if IS_WIN:
        os.system("")  # active les couleurs ANSI dans cmd / PowerShell


def fit(s, w):
    if len(s) <= w:
        return s
    return s[: max(0, w - 1)] + "…"


def box_top(label, w):
    text = " %s " % label
    return "┌─" + text + "─" * max(0, w - 1 - len(text)) + "┐"


def cmd_line(key, desc, w):
    if key is None:
        return BOLD + CYAN + fit(" " + desc, w).ljust(w) + RESET
    if not key:
        return " " * w
    desc = desc[: max(0, w - 8)]
    pad = " " * max(0, w - 8 - len(desc))
    return " " + BOLD + YELLOW + key.ljust(6) + RESET + " " + desc + pad


def list_height():
    return max(5, shutil.get_terminal_size((100, 30)).lines - 8)


def draw_screen(title, path_label, path, left_label, rows, cmds, footer):
    cols = shutil.get_terminal_size((100, 30)).columns
    right_w = 32 if cols >= 90 else 26
    left_w = max(20, cols - right_w - 6)
    height = list_height()
    shown = path if len(path) <= cols - 14 else "…" + path[-(cols - 15):]
    out = []
    out.append(BOLD + CYAN + " " + title + RESET)
    out.append(" " + GRAY + path_label + " :" + RESET + " " + BOLD + shown + RESET)
    out.append(CYAN + box_top(left_label, left_w) + RESET + " " + CYAN + box_top("Commandes", right_w) + RESET)
    for i in range(height):
        if i < len(rows):
            text, style = rows[i]
            left = style + fit(" " + text, left_w).ljust(left_w) + RESET
        else:
            left = " " * left_w
        if i < len(cmds):
            right = cmd_line(cmds[i][0], cmds[i][1], right_w)
        else:
            right = " " * right_w
        out.append(CYAN + "│" + RESET + left + CYAN + "│" + RESET + " " + CYAN + "│" + RESET + right + CYAN + "│" + RESET)
    out.append(CYAN + "└" + "─" * left_w + "┘" + RESET + " " + CYAN + "└" + "─" * right_w + "┘" + RESET)
    out.extend(footer)
    sys.stdout.write("\033[H\033[2J" + "\n".join(out) + "\n")
    sys.stdout.flush()


# --- Logique du sélecteur ---------------------------------------------
def list_dir(path):
    try:
        names = os.listdir(path)
    except OSError:
        return []
    names.sort(key=lambda n: (not os.path.isdir(os.path.join(path, n)), n.lower()))
    return names


def collect(paths):
    files = set()
    for p in paths:
        if os.path.isdir(p):
            for root, _, names in os.walk(p):
                for n in names:
                    files.add(os.path.join(root, n))
        elif os.path.isfile(p):
            files.add(p)
    return sorted(files)


RESTORE_HEADER = r'''import os
import sys
import shutil
import base64
import zipfile

IS_WIN = os.name == "nt"
if IS_WIN:
    import msvcrt
else:
    import termios
    import tty

'''

RESTORE_BODY = r'''DEST_CMDS = [
    (None, "Navigation"),
    ("↑ ↓", "bouger"),
    ("Entrée", "ouvrir le dossier"),
    ("Échap", "dossier parent"),
    ("", ""),
    (None, "Destination"),
    ("A", "choisir ce dossier"),
    ("N", "nouveau dossier"),
    ("", ""),
    (None, "Actions"),
    ("Q", "quitter"),
]

FILES_CMDS = [
    (None, "Navigation"),
    ("↑ ↓", "bouger"),
    ("", ""),
    (None, "Sélection"),
    ("A", "exclure / inclure"),
    ("T", "tout / rien"),
    ("", ""),
    (None, "Actions"),
    ("G", "restaurer"),
    ("Z", "créer un zip"),
    ("B", "changer de dossier"),
    ("Q", "quitter"),
]


def dir_list(path):
    try:
        names = [n for n in os.listdir(path) if os.path.isdir(os.path.join(path, n))]
    except OSError:
        return []
    return sorted(names, key=str.lower)


def choose_destination(cwd):
    cursor = 0
    message = ""
    while True:
        names = dir_list(cwd)
        cursor = max(0, min(cursor, len(names) - 1))
        height = list_height()
        start = cursor - height + 1 if cursor >= height else 0
        rows = []
        for i in range(start, min(len(names), start + height)):
            style = BOLD + BLUE
            if i == cursor:
                style = REV + style
            rows.append(("%s %s/" % ("▸" if i == cursor else " ", names[i]), style))
        if not names:
            rows.append(("(aucun sous-dossier)", GRAY))
        footer = [
            " " + GRAY + "Choisis où restaurer les fichiers, puis appuie sur A." + RESET,
            " " + YELLOW + message + RESET,
        ]
        draw_screen("RESTAURATION - destination", "Dossier", cwd, "Dossiers", rows, DEST_CMDS, footer)
        message = ""
        key = get_key()
        if key == "up":
            cursor -= 1
        elif key == "down":
            cursor += 1
        elif key == "enter":
            if names:
                cwd = os.path.join(cwd, names[cursor])
                cursor = 0
        elif key == "esc":
            parent = os.path.dirname(cwd)
            if parent != cwd:
                cwd = parent
                cursor = 0
        elif key == "a":
            return cwd
        elif key == "n":
            name = input("Nom du nouveau dossier : ").strip()
            if name:
                new = os.path.join(cwd, name)
                try:
                    os.makedirs(new, exist_ok=True)
                    cwd = new
                    cursor = 0
                except OSError as e:
                    message = "impossible de créer le dossier : %s" % e
        elif key == "q":
            return None


def make_zip(dest, keys, included):
    out = os.path.join(dest, "restauration.zip")
    count = 0
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as zf:
        for rel in keys:
            if rel in included:
                zf.writestr(rel, base64.b64decode(FILES[rel]))
                count += 1
    return out, count


def choose_files(dest, keys):
    included = set(keys)
    cursor = 0
    message = ""
    while True:
        cursor = max(0, min(cursor, len(keys) - 1))
        height = list_height()
        start = cursor - height + 1 if cursor >= height else 0
        rows = []
        for i in range(start, min(len(keys), start + height)):
            rel = keys[i]
            on = rel in included
            exists = os.path.exists(os.path.join(dest, *rel.split("/")))
            note = "  (existe déjà)" if exists and on else ""
            text = "%s [%s] %s%s" % ("▸" if i == cursor else " ", "x" if on else " ", rel, note)
            if not on:
                style = GRAY
            elif exists:
                style = YELLOW
            else:
                style = GREEN
            if i == cursor:
                style = REV + style
            rows.append((text, style))
        footer = [
            " " + BOLD + GREEN + "%d / %d fichier(s) à restaurer" % (len(included), len(keys)) + RESET
            + GRAY + "   [x] = restauré, [ ] = exclu" + RESET,
            " " + YELLOW + message + RESET,
        ]
        draw_screen("RESTAURATION - fichiers", "Destination", dest, "Fichiers", rows, FILES_CMDS, footer)
        message = ""
        key = get_key()
        if key == "up":
            cursor -= 1
        elif key == "down":
            cursor += 1
        elif key in ("a", " "):
            rel = keys[cursor]
            if rel in included:
                included.remove(rel)
            else:
                included.add(rel)
        elif key == "t":
            if len(included) == len(keys):
                included.clear()
            else:
                included = set(keys)
        elif key == "z":
            if included:
                try:
                    out, n = make_zip(dest, keys, included)
                    message = "zip créé : %s (%d fichier(s))" % (out, n)
                except OSError as e:
                    message = "impossible de créer le zip : %s" % e
            else:
                message = "rien à zipper (tout est exclu)"
        elif key == "g":
            if included:
                return "go", included
            message = "tout est exclu, rien à restaurer"
        elif key == "b":
            return "back", None
        elif key == "q":
            return "quit", None


def restore(dest, keys, included):
    count = 0
    for rel in keys:
        if rel not in included:
            continue
        path = os.path.join(dest, *rel.split("/"))
        folder = os.path.dirname(path)
        if folder:
            os.makedirs(folder, exist_ok=True)
        with open(path, "wb") as f:
            f.write(base64.b64decode(FILES[rel]))
        print("créé :", path)
        count += 1
    return count


def main():
    setup_terminal()
    if not FILES:
        print("Aucun fichier à restaurer.")
        return
    keys = sorted(FILES)
    dest = os.getcwd()
    while True:
        dest = choose_destination(dest)
        if dest is None:
            break
        action, included = choose_files(dest, keys)
        if action == "back":
            continue
        if action == "quit":
            break
        clear()
        n = restore(dest, keys, included)
        print()
        print("%d fichier(s) restauré(s) dans %s" % (n, dest))
        input("Appuie sur Entrée pour quitter...")
        break
    clear()


if __name__ == "__main__":
    main()
'''


def generate(paths, base, out_name="restore.py"):
    entries = []
    for f in collect(paths):
        if os.path.abspath(f) == os.path.abspath(out_name):
            continue
        rel = os.path.relpath(f, base).replace(os.sep, "/")
        with open(f, "rb") as fh:
            data = fh.read()
        entries.append((rel, base64.b64encode(data).decode()))
    with open(out_name, "w", encoding="utf-8") as out:
        out.write(RESTORE_HEADER)
        for name in STYLE_NAMES:
            out.write("%s = %r\n" % (name, globals()[name]))
        out.write("\n\n")
        for fn in (get_key, clear, setup_terminal, fit, box_top, cmd_line, list_height, draw_screen):
            out.write(inspect.getsource(fn) + "\n\n")
        out.write("FILES = {\n")
        for rel, b64 in entries:
            out.write("    %r: %r,\n" % (rel, b64))
        out.write("}\n\n\n")
        out.write(RESTORE_BODY)
    return len(entries)


def make_zip(paths, base, out_name="selection.zip"):
    out_abs = os.path.abspath(out_name)
    count = 0
    with zipfile.ZipFile(out_name, "w", zipfile.ZIP_DEFLATED) as zf:
        for f in collect(paths):
            if os.path.abspath(f) == out_abs:
                continue
            zf.write(f, os.path.relpath(f, base).replace(os.sep, "/"))
            count += 1
    return count


PICKER_CMDS = [
    (None, "Navigation"),
    ("↑ ↓", "bouger"),
    ("Entrée", "ouvrir le dossier"),
    ("Échap", "dossier parent"),
    ("", ""),
    (None, "Sélection"),
    ("A", "cocher / décocher"),
    ("T", "tout cocher"),
    ("", ""),
    (None, "Actions"),
    ("N", "nouveau dossier"),
    ("G", "générer restore.py"),
    ("Z", "créer un zip"),
    ("Q", "quitter"),
]


def main():
    setup_terminal()
    base = os.getcwd()
    cwd = base
    cursor = 0
    selected = set()
    message = ""
    while True:
        names = list_dir(cwd)
        cursor = max(0, min(cursor, len(names) - 1))
        height = list_height()
        start = cursor - height + 1 if cursor >= height else 0
        rows = []
        for i in range(start, min(len(names), start + height)):
            full = os.path.join(cwd, names[i])
            is_dir = os.path.isdir(full)
            checked = full in selected
            text = "%s [%s] %s%s" % (
                "▸" if i == cursor else " ",
                "x" if checked else " ",
                names[i],
                "/" if is_dir else "",
            )
            style = BOLD + BLUE if is_dir else ""
            if checked:
                style = BOLD + GREEN
            if i == cursor:
                style = REV + style
            rows.append((text, style))
        if not names:
            rows.append(("(dossier vide)", GRAY))
        footer = [
            " " + BOLD + GREEN + "%d sélectionné(s)" % len(selected) + RESET,
            " " + YELLOW + message + RESET,
        ]
        draw_screen("PICKER - sélection de fichiers", "Dossier", cwd, "Dossiers", rows, PICKER_CMDS, footer)
        message = ""
        key = get_key()
        if key == "up":
            cursor -= 1
        elif key == "down":
            cursor += 1
        elif key == "enter":
            if names:
                full = os.path.join(cwd, names[cursor])
                if os.path.isdir(full):
                    cwd = full
                    cursor = 0
        elif key == "esc":
            parent = os.path.dirname(cwd)
            if parent != cwd:
                cwd = parent
                cursor = 0
        elif key in ("a", " "):
            if names:
                full = os.path.join(cwd, names[cursor])
                if full in selected:
                    selected.remove(full)
                else:
                    selected.add(full)
        elif key == "t":
            fulls = [os.path.join(cwd, n) for n in names]
            if fulls and all(f in selected for f in fulls):
                for f in fulls:
                    selected.discard(f)
            else:
                selected.update(fulls)
        elif key == "n":
            name = input("Nom du nouveau dossier : ").strip()
            if name:
                try:
                    os.makedirs(os.path.join(cwd, name), exist_ok=True)
                    message = "dossier créé : %s" % name
                    first = name.replace("\\", "/").split("/")[0]
                    refreshed = list_dir(cwd)
                    if first in refreshed:
                        cursor = refreshed.index(first)
                except OSError as e:
                    message = "impossible de créer le dossier : %s" % e
        elif key == "g":
            if selected:
                n = generate(sorted(selected), base)
                message = "restore.py créé avec %d fichier(s)" % n
            else:
                message = "rien de sélectionné"
        elif key == "z":
            if selected:
                n = make_zip(sorted(selected), base)
                message = "selection.zip créé avec %d fichier(s)" % n
            else:
                message = "rien de sélectionné"
        elif key == "q":
            clear()
            break


if __name__ == "__main__":
    main()
