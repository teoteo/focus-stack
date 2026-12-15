#!/bin/sh
# Installs Focus Stack for the current user (no administrator rights needed, except for the USB rules).
#
#   ./install.sh               install or update
#   ./install.sh --no-udev     do not install the USB access rules
#   ./install.sh --uninstall   remove the program (settings and photos stay)
set -eu

SRC="$(dirname "$(readlink -f "$0")")"
DATA="${XDG_DATA_HOME:-$HOME/.local/share}"
DEST="$DATA/focus-stack"
DESKTOP="$DATA/applications/focus-stack.desktop"
ICON="$DATA/icons/hicolor/512x512/apps/focus-stack.png"
BIN="$HOME/.local/bin/focus-stack"
RULES=/etc/udev/rules.d/70-focus-stack.rules

as_root() {
  if [ "$(id -u)" = 0 ]; then "$@"
  elif command -v sudo >/dev/null 2>&1; then sudo "$@"
  else return 1; fi
}
refresh() {
  if command -v update-desktop-database >/dev/null 2>&1; then update-desktop-database -q "$DATA/applications" || true; fi
  if command -v gtk-update-icon-cache >/dev/null 2>&1; then gtk-update-icon-cache -q -t "$DATA/icons/hicolor" 2>/dev/null || true; fi
}
# Asks a running Focus Stack to quit: it is the only thing that frees the focuser's port properly.
stop_running() {
  if [ -x "$DEST/python/bin/python3" ]; then
    "$DEST/python/bin/python3" - "$1" <<'PY' || exit 1
import json, os, sys, time, urllib.request as u
B = "http://localhost:" + os.environ.get("FOCUSSTACK_PORT", "8765")
try:
    s = json.load(u.urlopen(B + "/api/state", timeout=2))
except Exception:
    sys.exit(0)
if s["sequence"]["state"] in ("running", "paused", "stopping"):
    sys.exit("Focus Stack is shooting a stack: wait until it ends, then run this again.")
print("Closing the running Focus Stack…")
r = u.Request(B + "/api/shutdown", b"{}", {"X-FocusStack": "1", "Content-Type": "application/json"})
pid = json.load(u.urlopen(r, timeout=5))["pid"]
for _ in range(60):
    try:
        os.kill(pid, 0)
    except OSError:
        break
    time.sleep(0.25)
PY
  fi
}

UDEV=1
for a in "$@"; do
  case "$a" in
    --no-udev) UDEV=0 ;;
    --uninstall)
      stop_running uninstall
      rm -rf "$DEST" "$DESKTOP" "$ICON"
      if [ -L "$BIN" ]; then rm -f "$BIN"; fi
      if [ -f "$RULES" ]; then
        echo "Removing the USB access rules (administrator password needed)…"
        as_root rm -f "$RULES" || echo "Could not remove $RULES"
      fi
      refresh
      echo "Focus Stack removed. Settings are still in ${XDG_CONFIG_HOME:-$HOME/.config}/focus-stack"
      exit 0 ;;
    *) echo "Unknown option: $a" >&2; exit 2 ;;
  esac
done

if [ ! -x "$SRC/focus-stack" ] || [ ! -d "$SRC/python" ]; then
  echo "Run install.sh from the folder extracted from the Focus Stack archive." >&2; exit 1
fi
if [ "$SRC" = "$DEST" ]; then echo "Focus Stack is already installed here." >&2; exit 1; fi
if ! "$SRC/python/bin/python3" -c "" 2>/dev/null; then
  echo "This package is for another processor (this computer: $(uname -m)), or the system is too old (glibc)." >&2; exit 1
fi

stop_running install
mkdir -p "$DATA/applications" "$(dirname "$ICON")" "$(dirname "$BIN")"
rm -rf "$DEST.new"
cp -a "$SRC" "$DEST.new"
rm -rf "$DEST"
mv "$DEST.new" "$DEST"
sed "s|@EXEC@|\"$DEST/focus-stack\"|" "$SRC/share/focus-stack.desktop" > "$DESKTOP"
cp "$SRC/share/focus-stack.png" "$ICON"
ln -sf "$DEST/focus-stack" "$BIN"
refresh

if [ $UDEV = 1 ] && ! cmp -s "$SRC/share/70-focus-stack.rules" "$RULES" 2>/dev/null; then
  echo "Installing the USB access rules for the focuser and the camera (administrator password needed)…"
  if as_root install -D -m 644 "$SRC/share/70-focus-stack.rules" "$RULES"; then
    as_root udevadm control --reload 2>/dev/null || true
    as_root udevadm trigger --subsystem-match=usb --subsystem-match=tty 2>/dev/null || true
  else
    echo "Rules not installed. You can do it later:"
    echo "  sudo cp $DEST/share/70-focus-stack.rules /etc/udev/rules.d/ && sudo udevadm control --reload"
    echo "and then plug the USB cables in again."
  fi
fi

echo
echo "Focus Stack $(cat "$DEST/app/VERSION") installed. Open it from the applications menu, or run: $BIN"
