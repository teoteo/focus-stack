#!/usr/bin/env bash
# Pacchetti di Focus Stack per Linux: FocusStack-<versione>-linux-<arch>.tar.gz e focus-stack_<versione>_<arch>.deb
# in build/dist/. Si esegue su Linux, sull'architettura di destinazione (x86_64 o aarch64): di solito lo fa GitHub
# Actions (.github/workflows/linux.yml) su Ubuntu 22.04, la cui glibc 2.35 è la più vecchia supportata.
#
#   packaging/linux/build.sh <FocusStack-X.Y.Z.zip della release per Mac>
#
# Firmware e guida con le schermate non stanno in git (li prepara build_release.sh sul Mac): si prendono dallo zip
# per Mac, così i due sistemi hanno gli stessi identici file.
# Servono: curl, python3, g++, make; dpkg-deb per il .deb (se manca si crea solo l'archivio).
set -euo pipefail
cd "$(dirname "$0")/../.."
ROOT="$PWD"
MAC_ZIP="$(readlink -f "${1:?uso: packaging/linux/build.sh <zip per Mac>}")"
VERSION="$(tr -d '[:space:]' < VERSION)"
PY_VERSION=3.12.15
PBS_TAG=20261003
GPHOTO=2.6.4
ARCH="$(uname -m)"
case "$ARCH" in
  x86_64) DEB_ARCH=amd64 ;;
  aarch64) DEB_ARCH=arm64 ;;
  *) echo "Architettura non prevista: $ARCH" >&2; exit 1 ;;
esac

CACHE="$ROOT/build/cache"; STAGE="$ROOT/build/stage-linux"; DIST="$ROOT/build/dist"
APP="$STAGE/focus-stack"
rm -rf "$STAGE"; mkdir -p "$CACHE" "$DIST" "$APP/share"
echo "== Focus Stack $VERSION per Linux $ARCH"

# ---------- codice, guida e firmware ----------
mkdir -p "$APP/app/firmware"
cp -a backend web run.py VERSION "$APP/app/"
mkdir "$STAGE/mac"
python3 - "$MAC_ZIP" "$STAGE/mac" <<'PY'   # solo firmware e guida; con Python, perché unzip non c'è dappertutto
import sys, zipfile
src, dest = sys.argv[1:]
with zipfile.ZipFile(src) as z:
    pre = ("Focus Stack.app/Contents/Resources/app/firmware/", "Focus Stack.app/Contents/Resources/app/web/guide/")
    z.extractall(dest, [n for n in z.namelist() if n.startswith(pre) and ".." not in n])
PY
MAC_APP="$STAGE/mac/Focus Stack.app/Contents/Resources/app"
cp -a "$MAC_APP/firmware/build" "$APP/app/firmware/build"
rm -rf "$APP/app/web/guide"
cp -a "$MAC_APP/web/guide" "$APP/app/web/guide"
[ -s "$APP/app/firmware/build/firmware.hex" ] && [ -s "$APP/app/web/guide/en.html" ]

# ---------- fs-rawstat ----------
[ -f third_party/LibRaw/Makefile.dist ] || git submodule update --init third_party/LibRaw
python3 tools/rawstat/build.py --out "$APP/app/bin" | tail -1

# ---------- Python e librerie ----------
TARBALL="cpython-$PY_VERSION+$PBS_TAG-$ARCH-unknown-linux-gnu-install_only_stripped.tar.gz"
if [ ! -f "$CACHE/$TARBALL" ]; then
  curl -fsSL --retry 3 -o "$CACHE/$TARBALL.part" \
    "https://github.com/astral-sh/python-build-standalone/releases/download/$PBS_TAG/$TARBALL"
  mv "$CACHE/$TARBALL.part" "$CACHE/$TARBALL"
fi
mkdir "$APP/python"
tar -xzf "$CACHE/$TARBALL" -C "$APP/python" --strip-components 1
"$APP/python/bin/python3" -m pip install --quiet --disable-pip-version-check --no-cache-dir --only-binary=:all: \
  fastapi uvicorn websockets pyserial pillow segno "gphoto2==$GPHOTO"
PYLIB="$APP/python/lib/python3.12"
rm -rf "$PYLIB"/{test,idlelib,tkinter,turtledemo,ensurepip} "$APP/python"/lib/{tcl,tk,itcl,thread}* \
       "$PYLIB"/site-packages/pip* "$APP/python"/{include,share}
# gli script di pip (uvicorn, fastapi…) contengono il percorso di questa cartella: non servono
find "$APP/python/bin" -type f ! -name "python3*" -delete
find "$APP" -name __pycache__ -type d -prune -exec rm -rf {} +

# ---------- avvio, icona, regole USB, licenza ----------
cp packaging/linux/focus-stack packaging/linux/install.sh "$APP/"
cp packaging/linux/focus-stack.desktop packaging/linux/70-focus-stack.rules "$APP/share/"
cp web/icon-512.png "$APP/share/focus-stack.png"
cp LICENSE "$APP/"
chmod 755 "$APP/focus-stack" "$APP/install.sh"
chmod -R u+rwX,go+rX,go-w "$APP"

# ---------- archivio: si installa nella home e si aggiorna da solo ----------
echo archive > "$APP/package-type"
tar -C "$STAGE" --owner=0 --group=0 --numeric-owner -czf "$DIST/FocusStack-$VERSION-linux-$ARCH.tar.gz" focus-stack

# ---------- .deb: Ubuntu, Debian, Mint, Raspberry Pi OS ----------
if ! command -v dpkg-deb >/dev/null 2>&1; then
  echo "== dpkg-deb non c'è (Arch, Fedora…): solo l'archivio"
  ls -lh "$DIST"/*linux*
  exit 0
fi
DEB="$STAGE/deb"
mkdir -p "$DEB/DEBIAN" "$DEB/opt" "$DEB/usr/bin" "$DEB/usr/share/applications" "$DEB/usr/lib/udev/rules.d" \
         "$DEB/usr/share/icons/hicolor/512x512/apps" "$DEB/usr/share/doc/focus-stack"
cp -a "$APP" "$DEB/opt/focus-stack"
echo deb > "$DEB/opt/focus-stack/package-type"
rm "$DEB/opt/focus-stack/install.sh"
ln -s /opt/focus-stack/focus-stack "$DEB/usr/bin/focus-stack"
sed "s|@EXEC@|focus-stack|" packaging/linux/focus-stack.desktop > "$DEB/usr/share/applications/focus-stack.desktop"
cp packaging/linux/70-focus-stack.rules "$DEB/usr/lib/udev/rules.d/"
cp web/icon-512.png "$DEB/usr/share/icons/hicolor/512x512/apps/focus-stack.png"
cp LICENSE "$DEB/usr/share/doc/focus-stack/copyright"
cat > "$DEB/DEBIAN/control" <<CONTROL
Package: focus-stack
Version: $VERSION
Architecture: $DEB_ARCH
Maintainer: teoteo <teoteo@users.noreply.github.com>
Installed-Size: $(du -sk "$DEB/opt" | cut -f1)
Depends: libc6 (>= 2.35)
Recommends: xdg-utils, zenity | kdialog
Section: graphics
Priority: optional
Homepage: https://github.com/teoteo/focus-stack
Description: Focus stacking with a myFocuserPro2 focuser and a camera
 Moves a myFocuserPro2 stepper focuser and triggers a Nikon, Canon or Sony
 camera to shoot focus stacks at the microscope or in macro photography.
 The interface opens in the web browser; nothing is exposed on the network.
CONTROL
for s in postinst postrm; do
  cat > "$DEB/DEBIAN/$s" <<'SCRIPT'
#!/bin/sh
set -e
if command -v udevadm >/dev/null 2>&1; then
  udevadm control --reload || true
  udevadm trigger --subsystem-match=usb --subsystem-match=tty || true
fi
exit 0
SCRIPT
  chmod 755 "$DEB/DEBIAN/$s"
done
dpkg-deb --root-owner-group -Zxz --build "$DEB" "$DIST/focus-stack_${VERSION}_${DEB_ARCH}.deb" >/dev/null
ls -lh "$DIST"/*linux* "$DIST"/*.deb
