"""Build ALEAPP for the machine this runs on, in two phases so a signed build is possible.

    python packaging/build.py exe                 phase 1: PyInstaller -> dist/ALEAPP/ (one folder);
                                                  on macOS also dist/ALEAPP.app
    python packaging/build.py exe --onefile       phase 1: dist/aleapp[.exe], a single executable
                                                  (no installer from this)
    python packaging/build.py smoke [--onefile]   run what phase 1 built: --version, a run
                                                  over an empty extraction and over a raw image, the
                                                  bundled mister_skinnylegs plugins, and the window's
                                                  --selfcheck; on
                                                  Windows also a double-click's start, which opens
                                                  the window for a few seconds
    python packaging/build.py installer           phase 2: Windows -> dist/ALEAPP-Setup-<version>.exe (Inno Setup);
                                                  macOS -> dist/ALEAPP-<version>.dmg around dist/ALEAPP.app (dmgbuild);
                                                  Linux -> dist/ALEAPP-<version>.AppImage (appimagetool)
    python packaging/build.py linux-packages      Linux: dist/aleapp_<version>_<arch>.deb and
                                                  dist/aleapp-<version>-1.<arch>.rpm around dist/ALEAPP/
                                                  (dpkg-deb, rpmbuild)
    python packaging/build.py installer --sign-tool NAME
                                                  phase 2, with Inno Setup signing the installer and the
                                                  uninstaller using the Sign Tool configured under NAME
    python packaging/build.py all                 both phases in one go, for unsigned local builds
    python packaging/build.py verify PATH ...     assert a code signature is present and valid
                                                  (Authenticode on Windows, codesign on macOS);
                                                  --subject TEXT also requires the signer to match

One executable, aleapp, is both programs: packaging/entrypoint.py opens the window without arguments
and is the command line with some, so tools running `aleapp -t fs -i ... -o ...` see no change.

Sign dist/ALEAPP/aleapp.exe, or codesign dist/ALEAPP.app, between the two phases, or the installer
carries an unsigned executable inside a signed wrapper: `all` refuses --sign-tool for that reason.

The version is read from data/leapp_config.json, so nothing is imported, and handed to the spec
and to Inno Setup, so neither can report a different version from the app; their Windows and macOS
version fields take only its numbers (no -dev). ONEFILE reaches the spec through ALEAPP_ONEFILE; a
build never edits the spec. Phase 1 installs packaging/requirements-build.txt (PyInstaller pinned),
then requirements.txt and requirements-msl-lock.txt through install_requirements.py, as CI does: a
build carries the tested mister_skinnylegs chain, never what its unversioned dependencies resolve to
that day, and refuses a Brotli older than 1.2.1.

What goes into the bundle is decided here rather than in packaging/aleapp.spec, which loads this
file and only wires the answers into PyInstaller, so it can be tested without running a build: the
data trees, mister_skinnylegs' plugins, and every artifact module as a hidden import.
"""

from __future__ import annotations

import argparse
import gzip
import hashlib
import http.client
import json
import os
import platform
import re
import shutil
import ssl
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import importlib.util

ROOT = Path(__file__).resolve().parent.parent
PACKAGING = ROOT / "packaging"
SPEC = PACKAGING / "aleapp.spec"
ENTRYPOINT = PACKAGING / "entrypoint.py"
REQUIREMENTS = ROOT / "requirements.txt"
BUILD_REQUIREMENTS = PACKAGING / "requirements-build.txt"
MSL_LOCK = ROOT / "requirements-msl-lock.txt"
INSTALL_SCRIPT = ROOT / "admin" / "scripts" / "install_requirements.py"
ISS = PACKAGING / "installer.iss"
WINDOWS_START = PACKAGING / "windows_start.py"
ICO = PACKAGING / "aleapp.ico"
ICNS = ROOT / "assets" / "icon.icns"
ICON_PNG = ROOT / "assets" / "icon.png"
DMG_SETTINGS = PACKAGING / "dmg_settings.py"
DMG_BACKGROUND = PACKAGING / "dmg_background.png"
DIST = ROOT / "dist"
BUILD = ROOT / "build"


def _load_licenses():
    """packaging/licenses.py, loaded by path: the spec loads this file the same way, so
    packaging/ is not on sys.path."""
    spec = importlib.util.spec_from_file_location("leapp_licenses", PACKAGING / "licenses.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


licenses = _load_licenses()
APP = "ALEAPP"
EXE = "aleapp"
# PyInstaller's default, named so the smoke test and the spec agree on where the
# one-folder build keeps everything but the executable.
CONTENTS = "_internal"
BUNDLE_ID = "org.leapps.ALEAPP"
PUBLISHER = "Alexis Brignoni"
COPYRIGHT = "Result of a collaborative effort in the DFIR community."
# Debian requires an email address in Maintainer. This one delivers nowhere; issues go to HOMEPAGE.
MAINTAINER_EMAIL = "abrignoni@users.noreply.github.com"
HOMEPAGE = "https://github.com/abrignoni/ALEAPP"
# The native Linux packages (.deb and .rpm) wrap the same one-folder build the AppImage
# wraps: the folder goes to /usr/lib/aleapp/, /usr/bin/aleapp is a relative symlink to
# its executable, and the .desktop entry, icon and licence go where desktops and package
# managers look for them. Nothing is rebuilt per distribution.
LINUX_PKG = "aleapp"
LINUX_DESCRIPTION = (
    "ALEAPP parses Android extractions and writes an HTML report with TSV, timeline, "
    "KML and LAVA output. One executable, aleapp, opens the window when started "
    "without arguments and is the command line when given some."
)
RAW_FIXTURE = ROOT / "admin" / "test" / "data" / "raw_images" / "ntfs-fixture.img.gz"
ISCC_DEFAULT = r"C:\Program Files (x86)\Inno Setup 6\ISCC.exe"

# mister_skinnylegs finds its plugins with PLUGIN_PATH.glob("*_plugin.py") beside its own
# package, so they must exist as source files in the bundle; imported from the archive
# alone they are invisible to it, and every browser artifact then finds no plugin.
MSL_PACKAGE = "mister_skinnylegs"
MSL_PLUGINS = f"{MSL_PACKAGE}.plugins"
MSL_PLUGIN_GLOB = "*_plugin.py"

# Folders shipped as files beside the executable. The plugin loader reads the artifacts
# from scripts/artifacts as source, the report copies scripts/_elements, and the window
# loads its images from assets/. leapp_functions/ is imported by the artifacts, and reads
# data/leapp_config.json (the tool's name, its palette, its input types) when imported.
DATA_TREES = ("scripts", "leapp_functions", "assets", "data")
# Never shipped: bytecode caches from the build machine, and Finder metadata.
DATA_EXCLUDED_DIRS = {"__pycache__"}
DATA_EXCLUDED_SUFFIXES = (".pyc", ".pyo")
DATA_EXCLUDED_NAMES = {".DS_Store"}

# Imports that the analysis of the artifacts below does not reach, carried over from the
# six specs this replaced. google.protobuf, PIL, Crypto and mister_skinnylegs are
# collected whole in the spec, because that needs PyInstaller.
FIXED_HIDDEN_IMPORTS = (
    "bcrypt",
    "bencoding",
    "bs4",
    "Crypto.Cipher.AES",
    "Crypto.Util.Padding",
    "fitdecode",
    "html.parser",
    "msgpack",  # imported by the zip seeker only when it opens a CLBX zip
    "polyline",
    "sqlcipher3",
    "uuid",
    "xmltodict",
    "zoneinfo",
    "heicreader",
)

# appimagetool and the AppImage runtime it prepends, pinned to releases and checked
# against these digests before anything runs. Both were downloaded and hashed
# independently, and match the digests GitHub publishes for the release assets. Without
# --runtime-file, appimagetool fetches the runtime's latest continuous build itself.
APPIMAGETOOL_URL = "https://github.com/AppImage/appimagetool/releases/download/1.9.1/appimagetool-{arch}.AppImage"
APPIMAGE_RUNTIME_URL = "https://github.com/AppImage/type2-runtime/releases/download/20251108/runtime-{arch}"
APPIMAGE_DIGESTS = {
    "x86_64": {
        "appimagetool": "ed4ce84f0d9caff66f50bcca6ff6f35aae54ce8135408b3fa33abfc3cb384eb0",
        "runtime": "2fca8b443c92510f1483a883f60061ad09b46b978b2631c807cd873a47ec260d",
    },
    "aarch64": {
        "appimagetool": "f0837e7448a0c1e4e650a93bb3e85802546e60654ef287576f46c71c126a9158",
        "runtime": "00cbdfcf917cc6c0ff6d3347d59e0ca1f7f45a6df1a428a0d6d8a78664d87444",
    },
}


def read_config(field: str) -> str:
    """A text field of data/leapp_config.json, read so that nothing is imported."""
    try:
        value = json.loads((ROOT / "data" / "leapp_config.json").read_text(encoding="utf-8"))[field]
    except (OSError, ValueError, KeyError, TypeError):
        value = None
    if not isinstance(value, str) or not value:
        sys.exit(f"build: could not find {field} in data/leapp_config.json")
    return value


def read_version() -> str:
    """The version string from data/leapp_config.json."""
    return read_config("version")


def numeric_version(version: str) -> str:
    """The leading numbers of a version, '2026.4.1' from '2026.4.1-dev', for the fields
    Windows and macOS accept only numbers in. At most four, as Windows allows."""
    m = re.match(r"\d+(?:\.\d+){0,3}", version)
    if not m:
        sys.exit(f"build: version {version!r} does not start with a number")
    return m.group(0)


def windows_version_fields(version: str) -> dict:
    """What the spec writes into the Windows executable's version resource."""
    numbers = tuple(int(part) for part in numeric_version(version).split("."))
    numbers = (numbers + (0, 0, 0, 0))[:4]
    return {
        "numbers": numbers,
        "strings": {
            "CompanyName": PUBLISHER,
            "FileDescription": APP,
            "FileVersion": version,
            "InternalName": APP,
            "LegalCopyright": COPYRIGHT,
            "OriginalFilename": exe_name(EXE, windows=True),
            "ProductName": APP,
            "ProductVersion": version,
        },
    }


CONSOLE_POLICY = ('<consoleAllocationPolicy xmlns="http://schemas.microsoft.com/SMI/2024/WindowsSettings">'
                  'detached</consoleAllocationPolicy>')


def windows_manifest(base: bytes) -> str:
    """PyInstaller's own application manifest with the console allocation policy added.

    Windows gives a console program a console of its own when it did not inherit one. With
    this policy, read by Windows 11 24H2 (build 26100) and later, it does not, so opening
    the window from Explorer leaves no terminal behind. Started from a terminal the program
    still uses that terminal, and the shell still waits for its exit code.
    https://learn.microsoft.com/en-us/windows/console/console-allocation-policy
    """
    text = base.decode("utf-8")
    end = "</windowsSettings>"
    if text.count(end) != 1:
        sys.exit("PyInstaller's application manifest no longer has exactly one windowsSettings "
                 "element; windows_manifest() in packaging/build.py has to be adapted.")
    return text.replace(end, CONSOLE_POLICY + end)


def exe_name(stem: str, windows: bool | None = None) -> str:
    windows = sys.platform == "win32" if windows is None else windows
    return f"{stem}.exe" if windows else stem


def macos_app() -> Path:
    return DIST / f"{APP}.app"


def output(onefile: bool) -> Path:
    """The executable phase 1 leaves for the platform's release to ship.

    On macOS the one-folder build is also at dist/ALEAPP/, but what ships is the bundle
    around it, whose layout differs, so the bundle's executable is the one to check.
    """
    if onefile:
        return DIST / exe_name(EXE)
    if sys.platform == "darwin":
        return macos_app() / "Contents" / "MacOS" / EXE
    return DIST / APP / exe_name(EXE)


def bundled_root() -> Path:
    """sys._MEIPASS of a one-folder build: where its data files are at run time."""
    if sys.platform == "darwin":
        return macos_app() / "Contents" / "Frameworks"
    return DIST / APP / CONTENTS


def bundled_data_dir() -> Path:
    """Where a one-folder build keeps its data files: sys._MEIPASS at run time."""
    if sys.platform == "darwin":
        return macos_app() / "Contents" / "Resources"
    return DIST / APP / CONTENTS


def run(cmd: list[str], **kwargs) -> None:
    print("==>", " ".join(str(part) for part in cmd), flush=True)
    result = subprocess.run(cmd, check=False, **kwargs)
    if result.returncode != 0:
        sys.exit(f"build: '{cmd[0]}' exited {result.returncode}")


def assert_artifact(path: Path, what: str) -> None:
    """A build that exits 0 can still leave no usable output. Check the file, not the code."""
    if not path.is_file():
        sys.exit(f"build: {what} not produced at {path}")
    print(f"==> {what}: {path} ({path.stat().st_size:,} bytes)", flush=True)


# -- what goes into the bundle, read by packaging/aleapp.spec ----------------------------

def _tree(source: Path, dest: str) -> list[tuple[str, str]]:
    """Every file under source as (file, folder in the bundle), without caches or Finder files."""
    entries = []
    for folder, dirs, files in os.walk(source):
        dirs[:] = sorted(d for d in dirs if d not in DATA_EXCLUDED_DIRS)
        rel = Path(folder).relative_to(source)
        for name in sorted(files):
            if name in DATA_EXCLUDED_NAMES or name.endswith(DATA_EXCLUDED_SUFFIXES):
                continue
            entries.append((str(Path(folder) / name), (Path(dest) / rel).as_posix()))
    return entries


def bundle_datas() -> list[tuple[str, str]]:
    """The data trees. mister_skinnylegs' plugins are added by the spec, which needs
    PyInstaller to find the installed package."""
    entries = []
    for tree in DATA_TREES:
        entries += _tree(ROOT / tree, tree)
    # The third-party licence texts, in LICENSES/ inside every build (packaging/licenses.py).
    entries += licenses.bundle_datas()
    return entries


def artifact_modules() -> list[str]:
    """Every artifact module, named as PyInstaller can analyse it.

    The plugin loader reads the artifacts from source files at run time, so PyInstaller
    never sees what they import, and before this every such import had to be listed by
    hand in six specs. Naming each artifact as a hidden import makes PyInstaller follow
    its imports instead. A file whose name is not a valid module name cannot be named
    this way; it still ships as source and loads, but what it imports has to be bundled
    because something else imports it too.
    """
    stems = sorted(p.stem for p in (ROOT / "scripts" / "artifacts").glob("*.py"))
    return [f"scripts.artifacts.{stem}" for stem in stems
            if stem.isidentifier() and stem != "__init__"]


def hidden_imports() -> list[str]:
    return list(FIXED_HIDDEN_IMPORTS) + artifact_modules()


# -- phase 1 -----------------------------------------------------------------------------

def clean() -> None:
    """Remove build/ and what phase 1 put in dist/, and nothing else that dist/ holds."""
    for target in (BUILD, DIST / APP, macos_app(), output(onefile=True)):
        if target.is_symlink() or target.is_file():
            print(f"==> removing {target}", flush=True)
            target.unlink()
        elif target.is_dir():
            print(f"==> removing {target}", flush=True)
            shutil.rmtree(target)


def refuse_collision(onefile: bool) -> None:
    """Stop a build from silently destroying the other layout's output.

    The one-folder build is dist/ALEAPP/ and the one-file build dist/aleapp, and on a
    case-insensitive file system, the default on macOS, those are the same path.
    PyInstaller's --noconfirm removes whatever is there without a word; GLEAPP measured a
    --onefile build replacing a 1,257-file folder build that way, exit 0. In the signing
    workflow that folder can be the signed build waiting for phase 2. --clean is the
    explicit way to discard it.
    """
    single = DIST / exe_name(EXE)
    folder = DIST / APP
    if onefile and single.is_dir():
        sys.exit(f"build: {single} is an existing one-folder build and a --onefile build at "
                 "that name would delete it; pass --clean to discard it, or move it first")
    if not onefile and folder.is_file():
        sys.exit(f"build: {folder} is an existing one-file build sitting where the folder "
                 "build must go; pass --clean to discard it, or move it first")


def install_commands(python: str) -> list[list[str]]:
    """The pip runs phase 1 makes, in order.

    mister_skinnylegs declares its ccl_* readers as unversioned git URLs, so
    requirements.txt alone resolves them to whatever their master is that day, and pip
    refuses a pin of them in requirements.txt as a conflicting URL. INSTALL_SCRIPT
    installs requirements.txt without its mister_skinnylegs line and then the lock with
    --no-deps, which never resolves those URLs, and refuses a Brotli older than 1.2.1.
    """
    options = ["-q", "--disable-pip-version-check"]
    return [[python, "-m", "pip", "install"] + options + ["-r", str(BUILD_REQUIREMENTS)],
            [python, str(INSTALL_SCRIPT)] + options]


def build_exe(onefile: bool, clean_first: bool) -> Path:
    if clean_first:
        clean()
    refuse_collision(onefile)
    for cmd in install_commands(sys.executable):
        run(cmd)
    # heicreader is pinned by requirements.txt and LICENSES/ carries its licence texts.
    licenses.check()
    env = dict(os.environ, ALEAPP_ONEFILE="1" if onefile else "0")
    run([sys.executable, "-m", "PyInstaller", str(SPEC), "--noconfirm",
         "--distpath", str(DIST), "--workpath", str(BUILD)], env=env)
    if sys.platform == "darwin" and not onefile:
        assert_artifact(DIST / APP / EXE, "one-folder executable")
    out = output(onefile)
    assert_artifact(out, "executable")
    # The program is MIT: refuse to ship a file named like a GPL video codec, whatever brought it in.
    if onefile:
        licenses.refuse_gpl_codecs(_onefile_members(out))
    else:
        licenses.refuse_gpl_codecs(p.name for p in DIST.rglob("*") if p.is_file())
    return out


# -- phase 2 -----------------------------------------------------------------------------

def find_iscc() -> str:
    found = shutil.which("iscc") or shutil.which("ISCC")
    if found:
        return found
    if Path(ISCC_DEFAULT).is_file():
        return ISCC_DEFAULT
    sys.exit("build: Inno Setup (ISCC.exe) not found on PATH or at the default install "
             "location; get it from https://jrsoftware.org/isdl.php")


def build_installer(sign_tool: str | None) -> Path:
    if sign_tool and sys.platform != "win32":
        sys.exit("build: --sign-tool is an Inno Setup concept, for Windows only; on macOS "
                 "sign the bundle with codesign after 'exe', then run 'installer' for the "
                 "disk image")
    if sys.platform == "win32":
        return _build_inno(sign_tool)
    if sys.platform == "darwin":
        return _build_dmg()
    if sys.platform.startswith("linux"):
        return _build_appimage()
    sys.exit(f"build: no installer is wired up for {sys.platform}")


def _build_inno(sign_tool: str | None) -> Path:
    folder = DIST / APP
    exe = folder / exe_name(EXE, windows=True)
    if not exe.is_file():
        sys.exit(f"build: {exe} not found; run 'exe' first, the one-folder build rather "
                 f"than --onefile, because the installer packages {folder}")
    version = read_version()
    cmd = [find_iscc(), f"/DAppVer={version}", f"/DAppVerNumeric={numeric_version(version)}"]
    # An ARM64 build installs only on ARM64 Windows; x64compatible would also let an x64
    # machine install it, where it cannot run.
    if platform.machine().lower() in ("arm64", "aarch64"):
        cmd.append("/DAppArm64")
    if sign_tool:
        cmd.append(f"/DSignToolName={sign_tool}")
    cmd.append(str(ISS))
    run(cmd)
    out = DIST / f"{APP}-Setup-{version}.exe"
    assert_artifact(out, "installer")
    return out


def _build_dmg() -> Path:
    """A compressed disk image around the .app phase 1 produced, laid out by dmgbuild: the
    app and an Applications link either side of the arrow on packaging/dmg_background.png,
    so installing is one drag."""
    app = macos_app()
    if not app.is_dir():
        sys.exit(f"build: {app} not found; run 'exe' first, the one-folder build, which "
                 "produces the bundle on macOS")
    try:
        # macOS only, in packaging/requirements-build.txt, which phase 1 installs.
        import dmgbuild  # pylint: disable=import-outside-toplevel,import-error
    except ImportError:
        sys.exit("build: dmgbuild is missing; pip install -r packaging/requirements-build.txt "
                 "installs it on macOS")
    version = read_version()
    out = DIST / f"{APP}-{version}.dmg"
    if out.exists():
        out.unlink()
    print(f"==> dmgbuild -s {DMG_SETTINGS.relative_to(ROOT)} {APP} {out}", flush=True)
    dmgbuild.build_dmg(str(out), APP, settings_file=str(DMG_SETTINGS),
                       defines={"app": str(app), "icon": str(ICNS),
                                "background": str(DMG_BACKGROUND)})
    run(["hdiutil", "verify", str(out)])
    assert_artifact(out, "disk image")
    return out


def appimage_arch(machine: str | None = None) -> str:
    """The architecture name AppImage tooling uses for this machine."""
    machine = (machine or platform.machine()).lower()
    if machine in ("x86_64", "amd64"):
        return "x86_64"
    if machine in ("aarch64", "arm64"):
        return "aarch64"
    sys.exit(f"build: no pinned AppImage tooling for {machine}")


def appimage_desktop_entry() -> str:
    """The .desktop file an AppImage must carry. Started from it there are no arguments,
    so it opens the window; Terminal=false because nothing is printed to one."""
    return "\n".join((
        "[Desktop Entry]",
        "Type=Application",
        f"Name={APP}",
        f"Comment={read_config('description')}",
        f"Exec={EXE}",
        f"Icon={EXE}",
        "Terminal=false",
        "Categories=Utility;",
        "",
    ))


def make_appdir(folder: Path, appdir: Path) -> Path:
    """Lay the one-folder build out as an AppDir.

    The folder goes to usr/bin/ whole, and AppRun is a link to the executable in it.
    PyInstaller's bootloader finds its _internal/ folder from /proc/self/exe, which is the
    link's target, so the link needs no wrapper script.
    """
    if appdir.exists():
        shutil.rmtree(appdir)
    shutil.copytree(folder, appdir / "usr" / "bin", symlinks=True)
    (appdir / "AppRun").symlink_to(Path("usr") / "bin" / EXE)
    (appdir / f"{EXE}.desktop").write_text(appimage_desktop_entry(), encoding="utf-8")
    shutil.copyfile(ICON_PNG, appdir / f"{EXE}.png")
    (appdir / ".DirIcon").symlink_to(f"{EXE}.png")
    return appdir


def _ssl_context() -> ssl.SSLContext:
    """A verifying context that also works on a python.org install without its CA store.
    Verification is never disabled."""
    try:
        import certifi  # pylint: disable=import-outside-toplevel
    except ImportError:
        return ssl.create_default_context()
    return ssl.create_default_context(cafile=certifi.where())


# Pauses before each new try of a download, 3 minutes 40 seconds in all. GitHub's release
# downloads have failed in CI with HTTP 618 "jwt:expired" from the signed link they redirect
# to, and a new request a little later gets a new link.
DOWNLOAD_PAUSES = (10, 30, 60, 120)
DOWNLOAD_TIMEOUT = 120


def download_worth_retrying(error: BaseException) -> bool:
    """Whether a failed download might work on another try.

    A server error, a rate limit, a timeout or a connection that dropped or was cut short
    might. A client error such as 404, or a certificate the context refuses, will not.
    """
    if isinstance(error, urllib.error.HTTPError):
        return error.code >= 500 or error.code in (408, 429)
    if isinstance(error, ssl.SSLCertVerificationError) or isinstance(
            getattr(error, "reason", None), ssl.SSLCertVerificationError):
        return False
    return True


def fetch_verified(url: str, dest: Path, sha256: str) -> Path:
    """Download url to dest unless a copy with the pinned digest is already there.

    The digest is checked either way, so a cached file that changed is never run. A download
    that fails, or whose digest does not match, is tried again after each of DOWNLOAD_PAUSES;
    nothing is written until one matches.
    """
    if not (dest.is_file() and hashlib.sha256(dest.read_bytes()).hexdigest() == sha256):
        print(f"==> fetching {url}", flush=True)
        for pause in (*DOWNLOAD_PAUSES, None):
            try:
                with urllib.request.urlopen(url, context=_ssl_context(),  # nosec B310 - pinned https URL
                                            timeout=DOWNLOAD_TIMEOUT) as response:
                    data = response.read()
            except (OSError, http.client.HTTPException) as error:
                if pause is None or not download_worth_retrying(error):
                    sys.exit(f"build: could not download {url}: {error}")
                print(f"    download failed ({error}); trying again in {pause} s", flush=True)
            else:
                actual = hashlib.sha256(data).hexdigest()
                if actual == sha256:
                    dest.parent.mkdir(parents=True, exist_ok=True)
                    dest.write_bytes(data)
                    break
                if pause is None:
                    sys.exit(f"build: {url} has sha256 {actual}, expected {sha256}; refusing to use it")
                print(f"    got {len(data):,} bytes with sha256 {actual}, expected {sha256}; "
                      f"trying again in {pause} s", flush=True)
            time.sleep(pause)
    dest.chmod(0o755)
    return dest


def _build_appimage() -> Path:
    """An AppImage around the one-folder build, made by the pinned appimagetool.

    Both appimagetool and the AppImage it makes run here with APPIMAGE_EXTRACT_AND_RUN,
    so no FUSE is needed on the build machine. The finished AppImage is then run once:
    it has to report the app's version, the same check phase 1's smoke test starts with.
    """
    folder = DIST / APP
    if not (folder / EXE).is_file():
        sys.exit(f"build: {folder / EXE} not found; run 'exe' first, the one-folder build "
                 f"rather than --onefile, because the AppImage packages {folder}")
    arch = appimage_arch()
    digests = APPIMAGE_DIGESTS[arch]
    tools = BUILD / "appimage-tools"
    tool = fetch_verified(APPIMAGETOOL_URL.format(arch=arch),
                          tools / f"appimagetool-{arch}.AppImage", digests["appimagetool"])
    runtime = fetch_verified(APPIMAGE_RUNTIME_URL.format(arch=arch),
                             tools / f"runtime-{arch}", digests["runtime"])
    appdir = make_appdir(folder, BUILD / f"{APP}.AppDir")
    version = read_version()
    out = DIST / f"{APP}-{version}.AppImage"
    if out.exists():
        out.unlink()
    env = dict(os.environ, ARCH=arch, APPIMAGE_EXTRACT_AND_RUN="1")
    run([str(tool), "--no-appstream", "--runtime-file", str(runtime), str(appdir), str(out)],
        env=env)
    assert_artifact(out, "AppImage")
    out.chmod(0o755)
    want = f"{APP} {version}"
    result = _run_built([str(out), "--version"], env=env)
    if result.returncode != 0 or result.stdout.strip() != want:
        sys.exit(f"build: the AppImage does not start: expected '{want}', got exit "
                 f"{result.returncode}\n{result.stdout[-2000:]}\n{result.stderr[-2000:]}")
    print(f"==> the AppImage reports '{want}'", flush=True)
    return out


# -- native Linux packages (.deb, .rpm) --------------------------------------------------

def deb_arch(machine: str | None = None) -> str:
    """The Debian architecture name for this machine."""
    machine = (machine or platform.machine()).lower()
    if machine in ("x86_64", "amd64"):
        return "amd64"
    if machine in ("aarch64", "arm64"):
        return "arm64"
    sys.exit(f"build: no Debian architecture name for {machine}")


def package_version(version: str) -> str:
    """The version as a .deb and an .rpm carry it.

    A hyphen separates the Debian revision and is not allowed in an RPM Version, so a
    suffix such as -dev is written with a tilde, which both formats sort before the
    release it precedes.
    """
    return version.replace("-", "~")


def linux_staging(folder: Path, root: Path) -> Path:
    """Lay the one-folder build out as the filesystem root a package installs."""
    if (folder / EXE).is_symlink():
        sys.exit(f"build: {folder / EXE} is a symlink; the packages need the executable itself")
    if root.exists():
        shutil.rmtree(root)
    libdir = root / "usr" / "lib" / LINUX_PKG
    shutil.copytree(folder, libdir, symlinks=True)
    (libdir / EXE).chmod(0o755)
    bindir = root / "usr" / "bin"
    bindir.mkdir(parents=True)
    (bindir / EXE).symlink_to(Path("..") / "lib" / LINUX_PKG / EXE)
    applications = root / "usr" / "share" / "applications"
    applications.mkdir(parents=True)
    (applications / f"{LINUX_PKG}.desktop").write_text(appimage_desktop_entry(), encoding="utf-8")
    pixmaps = root / "usr" / "share" / "pixmaps"
    pixmaps.mkdir(parents=True)
    shutil.copyfile(ICON_PNG, pixmaps / f"{LINUX_PKG}.png")
    doc = root / "usr" / "share" / "doc" / LINUX_PKG
    doc.mkdir(parents=True)
    shutil.copyfile(ROOT / "LICENSE", doc / "copyright")
    # The third-party licence texts, where Debian and Fedora look for a package's licences.
    shutil.copytree(licenses.LICENSES, doc / "LICENSES")
    return root


def _staged_files(root: Path) -> list[Path]:
    """Every regular file under root, in a stable order, outside DEBIAN/."""
    return sorted(p for p in root.rglob("*")
                  if p.is_file() and not p.is_symlink() and "DEBIAN" not in p.relative_to(root).parts)


def debian_control(version: str, arch: str, installed_kib: int) -> str:
    """The text of a .deb's DEBIAN/control. No Depends: the build carries its libraries,
    and the glibc it needs is stated in the release notes. The packages under Recommends open
    HEIC photos. apt installs them too, and skips one the distribution does not have."""
    return "\n".join((
        f"Package: {LINUX_PKG}",
        f"Version: {version}",
        f"Architecture: {arch}",
        f"Maintainer: {PUBLISHER} <{MAINTAINER_EMAIL}>",
        f"Installed-Size: {installed_kib}",
        "Section: utils",
        "Priority: optional",
        "Recommends: libheif1, libheif-plugin-libde265",
        f"Homepage: {HOMEPAGE}",
        f"Description: {read_config('description')}",
        f" {LINUX_DESCRIPTION}",
        "",
    ))


def debian_md5sums(root: Path) -> str:
    """DEBIAN/md5sums: one line per staged file, the way dpkg verifies an install."""
    return "".join(f"{hashlib.md5(p.read_bytes()).hexdigest()}  {p.relative_to(root).as_posix()}\n"
                   for p in _staged_files(root))


def rpm_spec(version: str, arch: str) -> str:
    """The .spec rpmbuild makes the .rpm from.

    rpmbuild by default strips every ELF file, makes a debuginfo package, and scans the
    files for automatic Requires and Provides. A PyInstaller build is tested unstripped,
    and a CI build of 2026-11-07 listed the libraries it bundles, libX11.so.6 among them,
    under Provides, so dnf could take the package as supplying them to other packages. The
    four lines after BuildArch turn all of that off, so the .rpm carries the build as it
    was tested, as the .deb and the AppImage do.
    """
    return "\n".join((
        f"Name: {LINUX_PKG}",
        f"Version: {version}",
        "Release: 1",
        f"Summary: {read_config('description')}",
        "License: MIT",
        f"URL: {HOMEPAGE}",
        f"BuildArch: {arch}",
        "AutoReqProv: no",
        "%global debug_package %{nil}",
        "%global __os_install_post %{nil}",
        "%global _build_id_links none",
        "",
        "%description",
        LINUX_DESCRIPTION,
        "",
        "%install",
        "cp -a \"%{_sourcedir}/root/.\" \"%{buildroot}/\"",
        "",
        "%files",
        f"/usr/lib/{LINUX_PKG}/",
        f"/usr/bin/{EXE}",
        f"/usr/share/applications/{LINUX_PKG}.desktop",
        f"/usr/share/pixmaps/{LINUX_PKG}.png",
        f"/usr/share/doc/{LINUX_PKG}/copyright",
        f"/usr/share/doc/{LINUX_PKG}/LICENSES/",
        "",
    ))


def _require_folder_build() -> Path:
    folder = DIST / APP
    if not (folder / EXE).is_file():
        sys.exit(f"build: {folder / EXE} not found; run 'exe' first (the one-folder build, "
                 f"not --onefile): the native packages wrap {folder}")
    return folder


def _require_tool(name: str, hint: str) -> str:
    found = shutil.which(name)
    if not found:
        sys.exit(f"build: {name} not found; {hint}")
    return found


def build_deb() -> Path:
    """dist/aleapp_<version>_<arch>.deb around the one-folder build."""
    folder = _require_folder_build()
    dpkg_deb = _require_tool("dpkg-deb", "the .deb is built on Debian or Ubuntu")
    version, arch = package_version(read_version()), deb_arch()
    stage = linux_staging(folder, BUILD / f"deb-root-{arch}")
    kib = (sum(p.stat().st_size for p in _staged_files(stage)) + 1023) // 1024
    debian = stage / "DEBIAN"
    debian.mkdir()
    (debian / "control").write_text(debian_control(version, arch, kib), encoding="utf-8")
    (debian / "md5sums").write_text(debian_md5sums(stage), encoding="utf-8")
    out = DIST / f"{LINUX_PKG}_{version}_{arch}.deb"
    partial = out.with_name(out.name + ".partial")
    partial.unlink(missing_ok=True)
    run([dpkg_deb, "--root-owner-group", "--build", str(stage), str(partial)])
    assert_artifact(partial, "Debian package")
    # Swapped in only once built, so a failed rebuild leaves the previous package in place.
    partial.replace(out)
    return out


def build_rpm() -> Path:
    """dist/aleapp-<version>-1.<arch>.rpm around the one-folder build."""
    folder = _require_folder_build()
    rpmbuild = _require_tool("rpmbuild", "install it first (sudo apt-get install rpm on "
                                         "Ubuntu, sudo dnf install rpm-build on Fedora)")
    version, arch = package_version(read_version()), appimage_arch()
    topdir = BUILD / f"rpmbuild-{arch}"
    if topdir.exists():
        shutil.rmtree(topdir)
    for sub in ("BUILD", "RPMS", "SOURCES", "SPECS", "SRPMS"):
        (topdir / sub).mkdir(parents=True)
    linux_staging(folder, topdir / "SOURCES" / "root")
    spec = topdir / "SPECS" / f"{LINUX_PKG}.spec"
    spec.write_text(rpm_spec(version, arch), encoding="utf-8")
    run([rpmbuild, "-bb", "--define", f"_topdir {topdir}", str(spec)])
    built = topdir / "RPMS" / arch / f"{LINUX_PKG}-{version}-1.{arch}.rpm"
    assert_artifact(built, "rpmbuild output")
    out = DIST / built.name
    partial = out.with_name(out.name + ".partial")
    # Left over from an interrupted copy it could be a symlink, which copyfile writes through.
    partial.unlink(missing_ok=True)
    shutil.copyfile(built, partial)
    assert_artifact(partial, "RPM package")
    # Swapped in only once copied, so a failed rebuild leaves the previous package in place.
    partial.replace(out)
    return out


def build_linux_packages() -> list[Path]:
    """Both native packages from the same folder build, made at the same time.

    Each stages its own copy under build/ and only reads the folder build, and most of the
    time goes to compressing. Both are waited for; a failure in either stops the build.
    """
    if not sys.platform.startswith("linux"):
        sys.exit("build: the native Linux packages are built on Linux")
    with ThreadPoolExecutor(max_workers=2) as pool:
        packages = [pool.submit(build_deb), pool.submit(build_rpm)]
    return [package.result() for package in packages]


# -- verify ------------------------------------------------------------------------------

def _signature(path: Path) -> tuple[bool, str, bool, str]:
    """(valid, signer subject, timestamped, detail) from the platform's own verifier."""
    if sys.platform == "win32":
        literal = str(path).replace("'", "''")
        script = (f"$s = Get-AuthenticodeSignature -LiteralPath '{literal}'; "
                  "Write-Output $s.Status; "
                  "Write-Output ([string]$s.SignerCertificate.Subject); "
                  "Write-Output ([bool]$s.TimeStamperCertificate)")
        result = subprocess.run(["powershell", "-NoProfile", "-Command", script],
                                capture_output=True, text=True, check=False)
        lines = [ln.strip() for ln in result.stdout.splitlines() if ln.strip()]
        if result.returncode != 0 or len(lines) < 3:
            return False, "", False, f"could not read the signature: {result.stderr.strip()[:200]}"
        status, signer, stamped = lines[0], lines[1], lines[2].lower() == "true"
        return status == "Valid", signer, stamped, f"status={status} signer={signer!r}"
    if sys.platform == "darwin":
        result = subprocess.run(["codesign", "--verify", "--strict", "--verbose=2", str(path)],
                                capture_output=True, text=True, check=False)
        if result.returncode != 0:
            return False, "", False, f"codesign: {result.stderr.strip()[:200]}"
        detail = subprocess.run(["codesign", "-dv", "--verbose=2", str(path)],
                                capture_output=True, text=True, check=False).stderr
        authorities = [ln.split("=", 1)[1] for ln in detail.splitlines() if ln.startswith("Authority=")]
        # An ad-hoc signature names no authority. PyInstaller signs every macOS build that
        # way, so it verifies, and it is reported as what it is.
        signer = authorities[0] if authorities else "(ad hoc)"
        stamped = any(ln.startswith("Timestamp=") for ln in detail.splitlines())
        return True, signer, stamped, ""
    return False, "", False, f"no signature verifier for platform {sys.platform}"


def verify(paths: list[str], subject: str | None) -> int:
    failures = 0
    for raw in paths:
        path = Path(raw)
        # A macOS bundle is a folder, and codesign verifies it as one.
        is_bundle = sys.platform == "darwin" and path.suffix == ".app" and path.is_dir()
        if not (path.is_file() or is_bundle):
            print(f"FAIL  {path}: no such file")
            failures += 1
            continue
        valid, signer, stamped, detail = _signature(path)
        if not valid:
            print(f"FAIL  {path}  {detail}")
            failures += 1
            continue
        if subject and subject not in signer:
            print(f"FAIL  {path}  signer={signer!r} does not contain {subject!r}")
            failures += 1
            continue
        # An ad-hoc signature has no certificate to expire, and never carries a timestamp.
        note = "" if stamped or signer == "(ad hoc)" else \
            "  (no timestamp: this signature stops verifying when the certificate expires)"
        print(f"OK    {path}  signer={signer}{note}")
    return 1 if failures else 0


# -- smoke -------------------------------------------------------------------------------

def _run_built(cmd: list[str], timeout: int = 900, env: dict | None = None) -> subprocess.CompletedProcess:
    print("==>", " ".join(cmd), flush=True)
    # The executable prints whatever the evidence holds; a Windows console's code page must
    # not decide whether a run survives that.
    env = dict(os.environ if env is None else env, PYTHONIOENCODING="utf-8")
    return subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8",
                          errors="replace", env=env, timeout=timeout, check=False)


def _onefile_members(exe: Path) -> set[str]:
    """The files packed into a one-file executable, with / as the separator."""
    from PyInstaller.archive.readers import CArchiveReader  # pylint: disable=import-outside-toplevel,import-error
    return {name.replace("\\", "/") for name in CArchiveReader(str(exe)).toc}


def _source_artifact_count() -> int:
    """How many artifacts the plugin loader finds from source, in this interpreter."""
    code = "from scripts.plugin_loader import PluginLoader; print(len(PluginLoader()))"
    result = subprocess.run([sys.executable, "-c", code], cwd=ROOT, capture_output=True,
                            text=True, check=False)
    if result.returncode != 0:
        sys.exit(f"build: could not load the artifacts from source:\n{result.stderr[-2000:]}")
    return int(result.stdout.strip().splitlines()[-1])


def _installed_msl_plugins() -> set[str]:
    """The mister_skinnylegs plugin files installed in this interpreter, as the bundle
    has to carry them: mister_skinnylegs/plugins/<name>."""
    code = (f"import pathlib, {MSL_PLUGINS} as p; "
            f"print('\\n'.join(f.name for f in pathlib.Path(p.__path__[0]).glob('{MSL_PLUGIN_GLOB}')))")
    result = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True,
                            check=False)
    if result.returncode != 0:
        sys.exit(f"build: {MSL_PACKAGE} is not installed here:\n{result.stderr[-2000:]}")
    folder = MSL_PLUGINS.replace(".", "/")
    return {f"{folder}/{name}" for name in result.stdout.split()}


def _windows_start():
    """packaging/windows_start.py, loaded from beside this file."""
    spec = importlib.util.spec_from_file_location("windows_start", WINDOWS_START)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def check_windows_start(exe: Path, check) -> None:
    """Open the build the way a double-click does, where the checks above give it output.

    It opens the window for a few seconds and closes it. A build with no console once had
    nowhere to print and opened nothing; one with a console leaves a terminal window behind.
    """
    start = _windows_start()
    pythonw = Path(sys.executable).with_name("pythonw.exe")
    if not pythonw.is_file():
        check(False, f"starting it as Explorer does needs {pythonw}")
        return
    with tempfile.TemporaryDirectory(prefix="windows-start-") as tmp:
        written = Path(tmp) / "report.json"
        command = [str(pythonw), str(WINDOWS_START), str(exe), f"{APP} version {read_version()}",
                   str(written)]
        print("==>", " ".join(command), flush=True)
        try:
            subprocess.run(command, timeout=start.TOTAL_LIMIT, check=False)
        except subprocess.TimeoutExpired:
            pass
        report = (json.loads(written.read_text(encoding="utf-8")) if written.is_file()
                  else {"error": "it wrote no report"})
    found = start.problems(report)
    what = "started as Explorer starts it, with no output, its window opens"
    if report.get("opened_after") is not None:
        what += f" ({report['opened_after']} s)"
    reads_policy = report.get("windows_build", 0) >= start.CONSOLE_POLICY_BUILD
    if reads_policy:
        what += " and no terminal window does"
    check(not found, what + "".join(f"\n      {problem}" for problem in found))
    if found:
        for window in report.get("windows", []):
            print(f"      on screen: {window['class']} {ascii(window['title'])}", flush=True)
    elif not reads_policy:
        print(f"SKIP  a terminal window beside it: Windows build {report['windows_build']} is older "
              f"than {start.CONSOLE_POLICY_BUILD}, which is the first to read the setting that "
              "prevents one", flush=True)


def smoke(onefile: bool) -> int:
    """Run the built executable the ways a user does. Only Windows opens a window.

    Each check is here because a frozen LEAPP has failed it: builds that crashed on
    startup over an import nobody declared, one that could not read a raw image. An exit
    code of 0 from the build proves none of that; only running what it built does.
    """
    exe = output(onefile)
    if not exe.is_file():
        sys.exit(f"build: {exe} not found; run 'exe{' --onefile' if onefile else ''}' first")
    failures = []

    def check(ok: bool, what: str, result: subprocess.CompletedProcess | None = None) -> None:
        print(f"{'OK  ' if ok else 'FAIL'}  {what}", flush=True)
        if not ok:
            failures.append(what)
            if result is not None:
                print(f"exit {result.returncode}\n--- stdout\n{result.stdout[-3000:]}\n"
                      f"--- stderr\n{result.stderr[-3000:]}", flush=True)

    want = f"{APP} {read_version()}"
    result = _run_built([str(exe), "--version"])
    check(result.returncode == 0 and result.stdout.strip() == want,
          f"--version prints '{want}'", result)

    with tempfile.TemporaryDirectory(prefix="aleapp-smoke-") as tmp:
        tmp_path = Path(tmp)
        # An empty extraction still loads every artifact, runs the ones whose paths match
        # nothing, and writes a report: the whole program, end to end, in seconds.
        evidence, report = tmp_path / "in", tmp_path / "out"
        evidence.mkdir()
        report.mkdir()
        (evidence / "placeholder.txt").write_text("placeholder", encoding="utf-8")
        result = _run_built([str(exe), "-t", "fs", "-i", str(evidence), "-o", str(report)])
        check(result.returncode == 0 and any(report.rglob("index.html")),
              "a run over an empty extraction writes a report", result)

        # A raw image is read by the vendored reader imported as a module, the path a
        # frozen build is most likely to break, and the run log has to show the walk.
        image, raw_report = tmp_path / "ntfs-fixture.img", tmp_path / "raw_out"
        raw_report.mkdir()
        with gzip.open(RAW_FIXTURE, "rb") as src, open(image, "wb") as dst:
            shutil.copyfileobj(src, dst)
        result = _run_built([str(exe), "-t", "raw", "-i", str(image), "-o", str(raw_report)])
        logs = list(raw_report.rglob("Screen_Output.html"))
        walked = any("walked lba0: 4" in log.read_text(encoding="utf-8", errors="replace")
                     for log in logs)
        check(result.returncode == 0 and walked, "a raw image is walked", result)

    # The browser artifacts register whether or not their plugins shipped, and then find
    # none at run time, so the artifact count below cannot see a missing plugin file.
    wanted = _installed_msl_plugins()
    if onefile:
        shipped = {name for name in _onefile_members(exe) if name in wanted}
    else:
        shipped = {path.relative_to(bundled_root()).as_posix()
                   for path in bundled_root().joinpath(*MSL_PLUGINS.split(".")).glob(MSL_PLUGIN_GLOB)}
    missing = sorted(wanted - shipped)
    detail = f" (missing: {', '.join(missing)})" if missing else ""
    check(bool(wanted) and not missing,
          f"all {len(wanted)} mister_skinnylegs plugins ship as files{detail}")

    # The third-party licence texts ship in every build, LICENSES/ beside the bundle's data.
    wanted = licenses.bundled_names()
    if onefile:
        held = _onefile_members(exe)
        missing = [name for name in wanted if name not in held]
    else:
        missing = [name for name in wanted if not (bundled_data_dir() / name).is_file()]
    detail = f" (missing: {', '.join(missing)})" if missing else ""
    check(not missing, f"the third-party licences are inside the build{detail}")

    # The HEIC helper ships beside heicreader's package, where heicreader looks for it.
    helper = f"heicreader/bin/{exe_name('heicreader')}"
    if onefile:
        check(helper in _onefile_members(exe), f"the HEIC helper is inside the executable ({helper})")
    else:
        bundled = (macos_app() / "Contents" / "Frameworks" if sys.platform == "darwin"
                   else DIST / APP / CONTENTS) / helper
        result = _run_built([str(bundled), "version"]) if bundled.is_file() else None
        check(result is not None and result.returncode == 0
              and result.stdout.strip() == licenses.pinned_version(),
              f"the HEIC helper is bundled and runs ({bundled})", result)
        # It uses the decoder of this machine. macOS has one, other machines may not.
        result = _run_built([str(bundled), "probe"]) if bundled.is_file() else None
        answer = "" if result is None else (result.stdout + result.stderr).strip()
        check(result is not None and (result.returncode == 0 or
              (sys.platform != "darwin" and "no HEVC decoder" in answer)),
              f"the HEIC helper decodes a test picture or says there is no decoder ({answer})", result)

    # The window is built with Tk, so on Linux it needs a display, which CI gets from
    # xvfb-run. Skipping it without one would pass a build nobody has tested.
    headless = sys.platform not in ("win32", "darwin")
    if headless and not (os.environ.get("DISPLAY") or os.environ.get("WAYLAND_DISPLAY")):
        check(False, "the window's self-check needs a display; run this under xvfb-run")
    else:
        # Without mister_skinnylegs importable, its browser artifacts do not register, so
        # a build that lost it loads fewer artifacts than the source does.
        expected = _source_artifact_count()
        result = _run_built([str(exe), "--selfcheck"])
        found = re.search(r"selfcheck passed: (\d+) artifacts", result.stdout)
        loaded = int(found.group(1)) if found else None
        check(result.returncode == 0 and loaded == expected,
              f"the window starts Tk, loads its images and all {expected} artifacts "
              f"(the build loaded {loaded})", result)

    if headless:
        # Started without arguments where no window can open, as over SSH, it must say how
        # to use the command line rather than fail trying to open one.
        env = {k: v for k, v in os.environ.items() if k not in ("DISPLAY", "WAYLAND_DISPLAY")}
        result = _run_built([str(exe)], timeout=300, env=env)
        check(result.returncode == 0 and "usage:" in result.stdout + result.stderr,
              "without arguments or a display, it prints the command line's help", result)

    if sys.platform == "win32":
        check_windows_start(exe, check)

    print(f"==> smoke: {len(failures)} of the checks failed" if failures
          else "==> smoke: every check passed", flush=True)
    return 1 if failures else 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="build.py", epilog=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("exe", help="phase 1: build aleapp with PyInstaller")
    p.add_argument("--onefile", action="store_true", help="a single executable instead of one folder")
    p.add_argument("--clean", action="store_true",
                   help="remove build/ and the previous phase 1 output in dist/ first")
    p = sub.add_parser("smoke", help="run the phase 1 executable and check what it does")
    p.add_argument("--onefile", action="store_true", help="check the --onefile build")
    p = sub.add_parser("installer", help="phase 2: Inno Setup installer (Windows), .dmg (macOS) "
                                         "or AppImage (Linux)")
    p.add_argument("--sign-tool", metavar="NAME",
                   help="Inno Setup Sign Tool name; signs the installer and the uninstaller")
    p = sub.add_parser("all", help="both phases, unsigned")
    p.add_argument("--onefile", action="store_true", help=argparse.SUPPRESS)
    p.add_argument("--sign-tool", metavar="NAME", help=argparse.SUPPRESS)
    p.add_argument("--clean", action="store_true",
                   help="remove build/ and the previous phase 1 output in dist/ first")
    sub.add_parser("linux-packages", help="Linux: .deb and .rpm around the one-folder build "
                                          "(needs dpkg-deb and rpmbuild)")
    p = sub.add_parser("verify", help="check code signatures on built files")
    p.add_argument("paths", nargs="+")
    p.add_argument("--subject", metavar="TEXT", help="require the signer subject to contain TEXT")
    args = parser.parse_args(argv)

    if args.cmd == "all" and args.onefile:
        parser.error(f"the installer packages the one-folder layout, dist/{APP}/; "
                     "it cannot be built from a --onefile build")
    if args.cmd == "all" and args.sign_tool:
        parser.error(f"'all' builds unsigned; to sign, run 'exe', sign dist/{APP}/"
                     f"{exe_name(EXE)}, then 'installer --sign-tool NAME'")

    if args.cmd == "exe":
        build_exe(args.onefile, args.clean)
    elif args.cmd == "smoke":
        return smoke(args.onefile)
    elif args.cmd == "installer":
        build_installer(args.sign_tool)
    elif args.cmd == "all":
        build_exe(False, args.clean)
        build_installer(None)
    elif args.cmd == "linux-packages":
        build_linux_packages()
    elif args.cmd == "verify":
        return verify(args.paths, args.subject)
    return 0


if __name__ == "__main__":
    sys.exit(main())
