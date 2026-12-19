#!/usr/bin/env bash
# Install the native Linux packages the way a user would and run what they installed.
#
#   bash packaging/check_linux_packages.sh <version>
#
# <version> is the version in data/leapp_config.json (2026.4.6-dev), which is
# what `aleapp --version` must print. Run on an Ubuntu GitHub runner after
# `build.py linux-packages`, from the repository root: the .deb is installed on the runner
# with apt, and the .rpm with dnf inside a Fedora container, because a package can build
# cleanly and still not start once installed. Both are removed again afterwards.
set -euo pipefail

VERSION="${1:?usage: check_linux_packages.sh <version>}"
WANT="ALEAPP $VERSION"

shopt -s nullglob
debs=(dist/aleapp_*.deb)
rpms=(dist/aleapp-*.rpm)
if [ "${#debs[@]}" -ne 1 ] || [ "${#rpms[@]}" -ne 1 ]; then
  echo "::error::expected one .deb and one .rpm in dist/, found ${#debs[@]} and ${#rpms[@]}"
  exit 1
fi
DEB="${debs[0]}"
RPM="${rpms[0]}"

# The artifact count the folder build reports. Each installed package must load as many:
# a package that lost a file can still start and pass its own self-check with fewer.
selfcheck_count() {
  sed -n 's/^selfcheck passed: \([0-9][0-9]*\) artifacts.*/\1/p' | tail -n 1
}
WANT_ARTIFACTS="$(xvfb-run -a dist/ALEAPP/aleapp --selfcheck </dev/null | selfcheck_count)"
if [ -z "$WANT_ARTIFACTS" ]; then
  echo "::error::the folder build's self-check reported no artifact count"
  exit 1
fi
echo "==> the folder build loads $WANT_ARTIFACTS artifacts"

echo "==> $DEB"
dpkg-deb --info "$DEB"
tmp="$(mktemp -d)"
dpkg-deb --extract "$DEB" "$tmp"
desktop-file-validate "$tmp/usr/share/applications/aleapp.desktop"
rm -rf "$tmp"

sudo apt-get install -y -q "./$DEB" </dev/null
got="$(aleapp --version)"
[ "$(readlink -f "$(command -v aleapp)")" = /usr/lib/aleapp/aleapp ] || {
  echo "::error::aleapp on PATH is not /usr/lib/aleapp/aleapp"; exit 1; }
if [ "$got" != "$WANT" ]; then
  echo "::error::the installed .deb reports '$got', expected '$WANT'"
  exit 1
fi
# --selfcheck loads the window and every artifact, which --version never touches.
loaded="$(xvfb-run -a aleapp --selfcheck </dev/null | selfcheck_count)"
if [ "$loaded" != "$WANT_ARTIFACTS" ]; then
  echo "::error::the installed .deb loads '$loaded' artifacts, the folder build $WANT_ARTIFACTS"
  exit 1
fi
echo "==> the installed .deb reports '$got' and loads all $loaded artifacts"
sudo apt-get remove -y -q aleapp </dev/null
if [ -e /usr/lib/aleapp ] || [ -e /usr/bin/aleapp ]; then
  echo "::error::removing the .deb left files behind"
  exit 1
fi

echo "==> $RPM"
rpm -qip "$RPM"
# The bundled libraries must not be advertised to dnf as provided by this package.
if rpm -qp --provides "$RPM" | grep -F '.so'; then
  echo "::error::the .rpm lists shared libraries under Provides"
  exit 1
fi
docker run --rm -v "$PWD/dist:/pkgs:ro" -e WANT="$WANT" -e RPM="$(basename "$RPM")" \
  -e WANT_ARTIFACTS="$WANT_ARTIFACTS" \
  fedora:45@sha256:a7d72ba2745b100a3351087472e5ee7b2450af7cf331e7673007e3817612839c bash -euo pipefail -c '
    cat /etc/fedora-release
    # The bare image has no fonts, which Tk needs for --selfcheck; a Fedora desktop has them.
    # A Fedora mirror can stall for half an hour. Each try ends after six minutes, or when
    # a download falls below 64 KiB/s for a minute, and the next starts with fresh lists.
    # Naming packages, never paths, keeps dnf from fetching the large file lists.
    installed=no
    for try in 1 2 3; do
      if timeout 360 dnf install -y -q --setopt=timeout=60 --setopt=minrate=65536 \
          --setopt=retries=3 xorg-x11-server-Xvfb fontconfig dejavu-sans-fonts "/pkgs/$RPM"; then
        installed=yes
        break
      fi
      echo "dnf install failed or ran out of time (try $try of 3)" >&2
      dnf clean all -q || true
    done
    if [ "$installed" != yes ]; then
      echo "::error::dnf could not install the .rpm in three tries"
      exit 1
    fi
    got="$(aleapp --version)"
    if [ "$got" != "$WANT" ]; then
      echo "::error::the installed .rpm reports [$got], expected [$WANT]"
      exit 1
    fi
    loaded="$(xvfb-run -a aleapp --selfcheck | sed -n "s/^selfcheck passed: \([0-9][0-9]*\) artifacts.*/\1/p" | tail -n 1)"
    if [ "$loaded" != "$WANT_ARTIFACTS" ]; then
      echo "::error::the installed .rpm loads [$loaded] artifacts, the folder build $WANT_ARTIFACTS"
      exit 1
    fi
    echo "==> the installed .rpm reports [$got] and loads all $loaded artifacts"
    dnf remove -y -q aleapp
    if [ -e /usr/lib/aleapp ] || [ -e /usr/bin/aleapp ]; then
      echo "::error::removing the .rpm left files behind"
      exit 1
    fi
  ' </dev/null
