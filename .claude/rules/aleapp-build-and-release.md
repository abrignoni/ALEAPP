# Build and release

One driver, `packaging/build.py`, on every platform, in two phases so a signed build is
possible. It replaced six PyInstaller specs, one per program and platform, each with its own
hand-kept list of hidden imports and its own copy of the version. It is iLEAPP's driver
(abrignoni/iLEAPP#2298 and the fixes after it), with mister_skinnylegs, which iLEAPP does
not ship.

    python packaging/build.py exe               phase 1: dist/ALEAPP/ holding aleapp; on macOS also dist/ALEAPP.app
    python packaging/build.py exe --onefile     phase 1: dist/aleapp, a single file; no installer from this
    python packaging/build.py smoke             run what phase 1 built (xvfb-run on Linux)
    python packaging/build.py installer         phase 2: Windows dist/ALEAPP-Setup-<v>.exe, macOS dist/ALEAPP-<v>.dmg,
                                                Linux dist/ALEAPP-<v>.AppImage
    python packaging/build.py installer --sign-tool NAME
                                                Windows: Inno Setup signs the installer and the uninstaller
    python packaging/build.py linux-packages    Linux: dist/aleapp_<v>_<arch>.deb and dist/aleapp-<v>-1.<arch>.rpm
                                                around dist/ALEAPP/ (dpkg-deb, rpmbuild)
    python packaging/build.py all               both phases, unsigned; refuses --sign-tool and --onefile
    python packaging/build.py verify PATH ...   a signature is present and valid; --subject checks the signer

## One executable, the window or the command line

The spec builds `packaging/entrypoint.py`, not `aleapp.py` or `aleappGUI.py`, which stay the
way to run from source. The result is one executable, `aleapp`, and there is no `aleappGUI`
in a build. Started without arguments, as a double-click, the Start menu or the Finder
start it, it opens the window. Given arguments it is the command line, exactly as before,
so tools that run `aleapp -t fs -i ... -o ...` see no change. Where no window can open
(Linux with no display, as over SSH) it prints the command line's help.

It is a console program. On Windows its manifest asks for no console of its own
(`consoleAllocationPolicy` `detached`, added by `windows_manifest()` in `build.py`), so a
double-click opens only the window; started from a terminal it uses that terminal. Windows
reads that from 11 24H2 (build 26100) on. Older versions open a console, which
`hide_console="hide-early"` hides, except that a Windows Terminal window is at most
minimized. With no console Python sets `sys.stdout` and `sys.stderr` to `None`, so
`entrypoint.py` points them at the null device before anything else is imported. On macOS it
is the bundle's own executable, `ALEAPP.app/Contents/MacOS/aleapp`. `console=True` makes
PyInstaller mark the bundle `LSBackgroundOnly`, which leaves the window without a Dock icon
or menu bar, so the spec sets it back to false.

The bundle identifier is `org.leapps.ALEAPP`. It replaced `4n6.brigs.ALEAPP`, the earlier
GUI bundle's, so macOS treats the two as different apps: permissions granted to the old
one, Full Disk Access included, have to be granted again.

`scripts/lavafuncs.py` records `leapp_mode` from the script name from source and, in a
build, from whether a `*leappGUI` module was loaded, which only the window's path does.
That file is shared across the LEAPPs; the line is iLEAPP's, kept identical.

## mister_skinnylegs

The browser artifacts (`browserArtifactsViaMisterSkinnylegs.py`) run mister_skinnylegs'
plugins, and it finds them with `PLUGIN_PATH.glob("*_plugin.py")` beside its own package.
So the spec ships `mister_skinnylegs.plugins` as files (`collect_data_files`, with the
`.py` files) and names every submodule as a hidden import, so what the plugins import is
bundled too.

Phase 1 installs `packaging/requirements-build.txt`, then runs
`admin/scripts/install_requirements.py`, which CI's install steps also use: `requirements.txt`
without its mister_skinnylegs line, then `requirements-msl-lock.txt` with `--no-deps`, then a
refusal of any Brotli older than 1.2.1. mister_skinnylegs declares its `ccl_*` readers as
unversioned git URLs, so without the lock a build would carry whatever their master was that
day, and a broken push there (ccl_mozilla_reader, 2026-10-27) failed every plain install until it
was fixed. The
lock is installed without resolving the readers, so their own metadata cannot pull a
different Brotli or zstd in. Bumping mister_skinnylegs means
bumping both files; a test checks they name the same repository.

If mister_skinnylegs does not import, the artifact empties its own `__artifacts_v2__`, so
its 28 artifacts disappear quietly rather than failing. `smoke` catches that through the
artifact count. It also catches a missing plugin file, which the count cannot see, by
comparing the plugins installed with those in the bundle.

## What goes into the bundle

Decided in `build.py`, which the spec loads, so it is tested without running PyInstaller
(`admin/test/scripts/test_packaging_build.py`, which also exec's the spec with PyInstaller
stubbed out).

- `scripts/`, `leapp_functions/`, `assets/` and `data/` ship as files, without `__pycache__`.
  `leapp_functions` reads `data/leapp_config.json` (name, version, description) as soon as
  it is imported.
- **Every artifact module is also a hidden import.** What it still cannot follow is a module
  imported by a name built at run time, and an artifact whose file name is not a valid
  module name, which ships and loads but is not analysed.
- `google.protobuf`, `PIL` and `Crypto` are still collected whole, and the short list of
  imports the six old specs carried is kept in `FIXED_HIDDEN_IMPORTS`.

## Signing goes between the phases

Sign `aleapp.exe` in `dist/ALEAPP/`, or codesign `dist/ALEAPP.app`, after phase 1 and before
phase 2, or the installer ships an unsigned executable inside a signed wrapper. `all`
refuses `--sign-tool` for exactly that reason. `verify` is the last step before anything is
uploaded.

On Windows, `release.yml` signs with Azure Artifact Signing, not with `--sign-tool`, in a
job of its own: Azure's signing action does not run on Windows on ARM, so one x64 job signs
the executables of both architectures. Windows releases ship only the single-file
`dist/aleapp.exe`, so that is the one file signed for each.
Signing appends to the executable and the single file finds its archive by reading from its
end, so `check-windows` runs each signed file on its own architecture: `--version` and
`--selfcheck` have to answer as they did unsigned, and a run over an empty extraction has
to write a report. The whole `smoke` runs before signing only. `build.py installer
--sign-tool` still works on Windows for a local build; releases do not use it.

## What the driver guarantees

The version is read from `data/leapp_config.json` and passed to the spec and to
Inno Setup; `installer.iss` refuses to compile without it. Windows and macOS take only
numbers there, so `2026.4.1-dev` becomes `2026.4.1` in those fields. `ONEFILE` reaches the
spec through `ALEAPP_ONEFILE`. PyInstaller and dmgbuild are pinned in
`packaging/requirements-build.txt`. Every artifact is asserted to exist after the step
that makes it. `--clean` removes `build/` and the driver's own output in `dist/`, never the
rest of `dist/`.

`dist/aleapp` and `dist/ALEAPP/` are the same path on a case-insensitive file system, the
default on macOS, and PyInstaller's `--noconfirm` deletes whatever is there. The driver
refuses to build one layout over the other; `--clean` is the explicit way.

## What `smoke` checks

`--version` against `data/leapp_config.json`; a run over an empty extraction; a run over
the NTFS raw fixture, whose log has to show the walk; the mister_skinnylegs plugins in the
bundle (read from the archive inside the executable for `--onefile`); and
`aleapp --selfcheck`, which takes the window's path, starts Tk, loads the images from
`assets/` and every artifact, then exits before drawing a window, and whose artifact count
has to match the source's. On Linux it also starts `aleapp` with no arguments and no
display, which must print the command line's help. On macOS all of it runs against the
`.app`.

On Windows `smoke` also starts the build the way Explorer does, with
`packaging/windows_start.py` run by `pythonw.exe`: the parent has no console, and the build
is given no output handles. Within 180 seconds the build's own window has to open, stay open
and, on build 26100 or later, be alone: no terminal window, and no console for one to show.
Older versions ignore the manifest setting, so there `smoke` prints `SKIP` for the terminal
and checks only the window. The window that is shown transparent for a moment to measure the
screen, and hidden again while the program loads, does not count. `smoke` then closes the
window and ends only what it started: the helper, the build and the build's child are in one
Windows job, which ends with the helper. The other checks capture output, so none of them
can see either failure: without `give_output_somewhere_to_go()` no window opens, and without
the manifest setting the build has a console. That console is the steadier sign of the two:
on GitHub's `windows-latest` a terminal window opened for it, on `windows-11-arm` none was
seen. Terminals opened for other programs are not counted.

Measured on 2026-09-29, macOS arm64, Python 3.14.7, PyInstaller 6.22.3: phase 1 in 42 s,
`smoke` in 7 s, 1,293 artifacts loaded by the build and from source (28 of them
mister_skinnylegs'), a 101 MB bundle, a 47 MB disk image, and a 44 MB `--onefile`
executable.

## What is and is not wired up

Windows (x64 and ARM64): releases ship only a `--onefile` build, zipped alone as the
portable download so it keeps the name `aleapp.exe` that the docs and calling tools use.
There is no installer since 2026-10-10: it was a second file to sign, as well as the
folder build inside it. The cost is that the single file
unpacks itself to `%TEMP%` on every start, so it is slower to start and blocked where
AppLocker or WDAC forbid running programs from `%TEMP%`; the footer sends those users to
the source. Rehearsals dispatched by hand are signed too; `test_builds.yml` signs
nothing. The portable zip used to hold the folder
build, whose `_internal` directory confused users. The Inno Setup script and
`build.py installer` remain for local builds, the installer on ARM64 installing only on
ARM64. macOS (Apple silicon and Intel): `.app` and `.dmg`, laid out by
dmgbuild from `packaging/dmg_settings.py` on `packaging/dmg_background.png` (960x540; the
settings place the icons either side of its arrow). The background of 2026-10-01 moved the
arrow 44 points right, to a centre at x=479, and the icons with it, from (260, 290) and
(610, 290) to (304, 290) and (654, 290); a test finds the arrow and requires the icons to
straddle it. `dmg_background@2x.png` beside it, at
exactly 1920x1080, is what a Retina screen shows; dmgbuild joins the two with `tiffutil
-cathidpicheck`, which refuses a pair that is not exactly 1x and 2x. Export both from the
source artwork; upscaling the 1x brings the blur back. Linux (x64 and ARM64): the folder
build and an AppImage, made by appimagetool 1.9.1 with the type2 runtime 20251108, both
pinned by digest in `build.py`. Linux builds are made on Ubuntu 22.04 for its glibc 2.35.
`test_builds.yml` builds and smoke-tests all six legs weekly, on dispatch, and on pull
requests that touch packaging or the requirements.

`release.yml` runs the same steps when a `v*` tag is pushed, refuses a tag that is not
`v` + the `version` in `data/leapp_config.json`, names the assets `ALEAPP-<version>-<platform>-<arch>` (portable.zip
on Windows, .dmg on macOS, .AppImage, .deb and .rpm on Linux; no Linux .tar.gz), gathers them
in `release-assets/` (never `assets/`, which holds the window's images), adds
`SHA256SUMS.txt`, and creates a **draft** release. `.github/release-footer.md` is appended
to the notes. macOS is signed with a Developer ID, smoke-tested again as signed, notarised
and stapled, using the `MACOS_CERT_P12`, `MACOS_CERT_PASSWORD`, `MACOS_SIGN_IDENTITY`,
`MACOS_TEAM_ID`, `MACOS_NOTARY_KEY`, `MACOS_NOTARY_KEY_ID` and `MACOS_NOTARY_ISSUER_ID`
secrets. A tag refuses to publish without them, checked before building; a dispatched
rehearsal builds unsigned.

Windows is signed with the owner's Azure account: signing account `leappsigning`,
certificate profile `leapps-public`, publisher Alexis Brignoni. `sign-windows` signs in with
GitHub's own OpenID Connect token, so there is no stored key. Azure accepts only the subject
`repo:abrignoni/ALEAPP:environment:signing`, so renaming the repository or the environment
stops signing. The `signing` environment admits `main` and `v*` tags, and holds
`AZURE_CLIENT_ID`, `AZURE_TENANT_ID` and `AZURE_SUBSCRIPTION_ID`. `AZURE_SIGNING_ACCOUNT`,
`AZURE_SIGNING_ENDPOINT` and `AZURE_SIGNING_PROFILE` are repository variables, because a
job's `if` is read before its environment. A tag refuses to build without
`AZURE_SIGNING_ACCOUNT`, since the footer says Windows is signed. A rehearsal without it
leaves the zips as `unsigned-*`, and the release takes `assets-*` only. The release also needs
`check-windows` to have passed, so a failed signing never leaves a draft without Windows. To rehearse from
another branch, add the branch to the environment first and remove it afterwards.

Certificates last three days and Azure renews them by itself, so the timestamp is what
keeps a signature good, and `check-windows` fails a signature without one. The identity
behind them has to be renewed in the Azure portal before 13 December 2027.

Anyone with write access can push a `v*` tag, and so sign. The owner can restrict who
creates those tags with a ruleset, or require a reviewer on the `signing` environment.

These names replaced the per-program downloads (`aleappGUI-v*-Windows_x86_64.zip` and the
like). Tools that run `aleapp` from a release are told in the footer what changed for them:
the Windows zip holds one file and there is no Windows installer, the macOS executable
needs its folder, and `aleappGUI` is gone.

## Native Linux packages

`build.py linux-packages` wraps the folder build each Linux leg made, unchanged: it goes to
`/usr/lib/aleapp/`, `/usr/bin/aleapp` is a relative symlink, plus the AppImage's `.desktop`
entry, the icon and the licence. No Depends or Requires: the build carries its libraries,
and its glibc floor is stated in the footer. A `-dev` version becomes `~dev` in both.

rpmbuild strips ELF files, makes a debuginfo package and scans for automatic Requires and
Provides by default. A CI build of 2026-11-07 (abrignoni/ALEAPP#1885) ran `brp-strip` over
the bundle and listed bundled libraries such as `libX11.so.6` under Provides. The spec turns
all of that off (`AutoReqProv: no`, `debug_package`, `__os_install_post`, `_build_id_links`),
and `packaging/check_linux_packages.sh` fails a `.rpm` that lists any `.so` under Provides.

In both workflows the packages are their own `linux-packages` job, fed the folder build as a
tar (an artifact zip drops the executable bit and the symlinks). The check script installs
the `.deb` on the Ubuntu 22.04 runner with apt and the `.rpm` with dnf in a Fedora 45
container pinned by digest, requires `aleapp --version` to match, runs `aleapp --selfcheck`
under `xvfb-run` and requires it to load as many artifacts as the folder build's own
self-check, and removes both. The dnf install gets three tries of at most six minutes each, gives up on a download
slower than 64 KiB/s for a minute, and names packages, never paths, so dnf does not fetch
Fedora's large file lists: on 19 December 2026 a slow mirror held three x64 runs in dnf
until the job's 30-minute limit, where a normal install takes about a minute. In `release.yml` the release job needs
`linux-packages` but runs when only the three build jobs and `check-windows` succeeded and
the run was not cancelled, with a warning. The builds are one job per system, so signing and
the packages do not wait for the Macs. The steps that hand the folder build over may fail
without failing `build-linux`, so
a packaging failure leaves the two files out and never stops a release; the upload runs
only when the tar step succeeded. `build_deb()` and `build_rpm()` write to a `.partial`
file and swap it in once complete, so a failed rebuild leaves the previous package.
