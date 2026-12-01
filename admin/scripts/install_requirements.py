#!/usr/bin/env python3
"""Install ALEAPP's requirements with the mister_skinnylegs chain taken from requirements-msl-lock.txt.

mister_skinnylegs names its ccl readers as unversioned git URLs, so a plain
``pip install -r requirements.txt`` installs whatever their default branches hold that day, and
fails for everyone the day one of them pushes a broken commit. Reader commits before 2026-10-27
declare Brotli<=1.2.0, which the 1.2.1 decoder fix replaces, so the floor below stays in case the lock
is ever pointed back at one of them.

So this installs requirements.txt without its mister_skinnylegs line, then the lock with --no-deps
(as packaging/build.py does over a regular install), then refuses a Brotli older than MIN_BROTLI.
The lock always sets the git readers and Brotli. Its other pins (lz4, zstd) are left alone when the
first install already provided the package: on Windows that is a wheel from whl_files, for the
Python versions PyPI has no wheel for.
It also downloads the heicreader wheel itself. requirements.txt names it by the URL of a wheel
on its GitHub release, with the wheel's sha256 after the '#'. On GitHub's runners that download
sometimes comes back as a body of about 430 bytes that pip takes as the wheel, and pip stops with
"Wheel 'heicreader' ... is invalid" (iLEAPP CI, 30 November to 1 December 2026). pip retries a
download only on a failed connection or a 500, 502, 503, 520 or 527 status
(pip/_internal/network/session.py), so it never tries again. This compares the download with the
sha256 and, on a mismatch, prints what came back and tries again after a pause. The heicreader
lines are left out of what pip installs from requirements.txt, and the checked wheel is installed
from the local file after it; pip would download a URL requirement again even with the same wheel
installed. A plain ``pip install -r requirements.txt`` still works and checks the same sha256.

Any arguments are passed to every pip install, for example
``--only-binary=:all: --no-binary=mister-skinnylegs,ccl-chromium-reader,ccl-mozilla-reader,ccl-simplesnappy``.

Usage: python admin/scripts/install_requirements.py [pip options]
"""
import hashlib
import http.client
import importlib.metadata
import os
import re
import ssl
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.parse
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
REQUIREMENTS = os.path.join(ROOT, 'requirements.txt')
MSL_LOCK = os.path.join(ROOT, 'requirements-msl-lock.txt')
MIN_BROTLI = (1, 2, 1)
ALWAYS_FROM_LOCK = frozenset({'brotli'})
HEICREADER_LINE = re.compile(r'^\s*heicreader\s*@\s*(?P<url>[^\s;]+)\s*(?:;\s*(?P<marker>.*\S))?\s*$', re.I)
SHA256_FRAGMENT = re.compile(r'^sha256=([0-9a-f]{64})$')
PAUSES = (10, 30, 60, 120)
SHOWN_BYTES = 200


def without_mister_skinnylegs(text):
    """requirements.txt with the mister_skinnylegs line left out; fails if there is no such line."""
    kept = [line for line in text.splitlines() if not re.match(r'\s*mister[-_]skinnylegs\b', line, re.I)]
    if len(kept) == len(text.splitlines()):
        raise SystemExit('requirements.txt names no mister_skinnylegs line; nothing for the lock to replace')
    return '\n'.join(kept) + '\n'


def installed(name):
    try:
        return importlib.metadata.version(name)
    except importlib.metadata.PackageNotFoundError:
        return None


def lock_lines(text, installed_version):
    """The lock's lines to install: every git reader and Brotli, and any other pin not installed yet."""
    kept = []
    for line in text.splitlines():
        found = re.match(r'\s*([A-Za-z0-9_.-]+)', line)
        if not found or line.lstrip().startswith('#'):
            continue
        name = found.group(1)
        if '@ git+' in line or name.lower() in ALWAYS_FROM_LOCK or installed_version(name) is None:
            kept.append(line.strip())
        else:
            print(f'Keeping {name} {installed_version(name)} as installed; the lock pins {line.strip()}')
    return kept


def version_tuple(text):
    return tuple(int(part) for part in re.findall(r'\d+', text)[:3])


def check_brotli(version):
    """Exit unless the installed Brotli is at least MIN_BROTLI."""
    if version_tuple(version) < MIN_BROTLI:
        raise SystemExit(f'Brotli {version} is installed; {".".join(map(str, MIN_BROTLI))} or later is required')


def heicreader_lines(text):
    """(line, url, marker) for each heicreader line in a requirements file."""
    found = []
    for line in text.splitlines():
        match = HEICREADER_LINE.match(line)
        if match:
            found.append((line, match.group('url'), match.group('marker')))
    return found


def without_heicreader(text):
    """The requirements with the heicreader lines left out; fails if there are none."""
    lines = {line for line, _url, _marker in heicreader_lines(text)}
    if not lines:
        raise SystemExit('requirements.txt names no heicreader wheel; nothing to download')
    return '\n'.join(line for line in text.splitlines() if line not in lines) + '\n'


def marker_matches(marker):
    """Whether a requirement marker holds here, evaluated by the packaging copy pip itself uses."""
    if not marker:
        return True
    try:
        from pip._vendor.packaging.markers import Marker  # pylint: disable=import-outside-toplevel
    except ImportError:
        from packaging.markers import Marker  # pylint: disable=import-outside-toplevel
    return Marker(marker).evaluate()


def wheel_for_this_platform(text, matches=None):
    """The URL of the heicreader wheel whose marker holds here, or None. Fails if several hold."""
    matches = matches or marker_matches
    urls = [url for _line, url, marker in heicreader_lines(text) if matches(marker)]
    if len(urls) > 1:
        raise SystemExit(f'requirements.txt names {len(urls)} heicreader wheels for this platform: {urls}')
    return urls[0] if urls else None


def split_sha256(url):
    """(url without its fragment, the sha256 in the fragment). Fails when there is no sha256."""
    base, _hash_mark, fragment = url.partition('#')
    found = SHA256_FRAGMENT.match(fragment)
    if not found:
        raise SystemExit(f'the heicreader URL carries no #sha256=<64 hex digits>: {url}')
    return base, found.group(1)


def describe(status, content_type, body):
    """One line saying what a download returned, with the start of the body."""
    return (f'status {status}, {len(body)} bytes, Content-Type {content_type!r}, '
            f'first bytes {body[:SHOWN_BYTES]!r}')


def ssl_context():
    """A verifying SSL context that also works on a python.org install with no CA store.

    Those ship without one until 'Install Certificates.command' is run, and requirements are not
    installed yet, so certifi may be missing; pip always carries its own copy of certifi's bundle.
    """
    try:
        import certifi  # pylint: disable=import-outside-toplevel
    except ImportError:
        try:
            from pip._vendor import certifi  # pylint: disable=import-outside-toplevel
        except ImportError:
            return ssl.create_default_context()
    return ssl.create_default_context(cafile=certifi.where())


def fetch(url, timeout=120):
    """(status, content type, body) of one GET."""
    request = urllib.request.Request(url, headers={'User-Agent': 'leapp-install-requirements'})
    with urllib.request.urlopen(request, timeout=timeout, context=ssl_context()) as response:  # nosec B310: https URL from requirements.txt
        return response.status, response.headers.get('Content-Type'), response.read()


def download_checked(url, sha256, destination, get=fetch, sleep=time.sleep, pauses=PAUSES):
    """Write the body of url to destination once its sha256 matches; try again after each pause."""
    for attempt in range(len(pauses) + 1):
        try:
            status, content_type, body = get(url)
        except (urllib.error.URLError, http.client.HTTPException, OSError) as error:
            print(f'heicreader download {attempt + 1}: {error}', flush=True)
        else:
            if hashlib.sha256(body).hexdigest() == sha256:
                with open(destination, 'wb') as handle:
                    handle.write(body)
                print(f'heicreader download {attempt + 1}: sha256 matches ({len(body)} bytes)', flush=True)
                return destination
            print(f'heicreader download {attempt + 1}: sha256 differs; {describe(status, content_type, body)}',
                  flush=True)
        if attempt < len(pauses):
            print(f'trying again in {pauses[attempt]} s', flush=True)
            sleep(pauses[attempt])
    raise SystemExit(f'heicreader: no download of {url} matched sha256 {sha256} in {len(pauses) + 1} tries')


def main(pip_options):
    pip = [sys.executable, '-m', 'pip', 'install'] + pip_options
    with open(REQUIREMENTS, encoding='utf-8') as handle:
        full_text = handle.read()
    text = without_heicreader(without_mister_skinnylegs(full_text))
    url = wheel_for_this_platform(full_text)
    with tempfile.TemporaryDirectory() as folder:
        wheel = None
        if url is None:
            print('requirements.txt has no heicreader wheel for this platform; installing without it')
        else:
            base, sha256 = split_sha256(url)
            name = os.path.basename(urllib.parse.urlparse(base).path)
            wheel = download_checked(base, sha256, os.path.join(folder, name))
        # The file stays in the repository root so the relative whl_files/ paths in it resolve.
        with tempfile.NamedTemporaryFile('w', suffix='.txt', dir=ROOT, delete=False, encoding='utf-8') as handle:
            handle.write(text)
            trimmed = handle.name
        try:
            subprocess.run(pip + ['-r', trimmed], cwd=ROOT, check=True)
        finally:
            os.remove(trimmed)
        if wheel:
            subprocess.run(pip + [wheel], cwd=ROOT, check=True)
    with open(MSL_LOCK, encoding='utf-8') as handle:
        subprocess.run(pip + ['--no-deps'] + lock_lines(handle.read(), installed), cwd=ROOT, check=True)
    version = importlib.metadata.version('Brotli')
    check_brotli(version)
    print(f'Installed with {os.path.basename(MSL_LOCK)}; Brotli {version}')


if __name__ == '__main__':
    main(sys.argv[1:])
