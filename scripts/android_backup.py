"""
-t ab: a backup file as ``adb backup`` writes it (admin/docs/adb_backup_input.md).

A text header, then the payload: AES-256 encrypted when a backup password was set,
deflated when the header says compressed, and a tar inside. The format follows AOSP
platform_frameworks_base at commit 1cdfff555f4a21f71ccc978290e2e212e2f8b168:
services/backup/java/com/android/server/backup/restore/PerformAdbRestoreTask.java (the
header lines, the master key unwrap, its checksum and the version 1 fallback),
services/backup/java/com/android/server/backup/utils/PasswordUtils.java (PBKDF2 key size
and the checksum input), services/backup/java/com/android/server/backup/BackupPasswordManager.java
(PBKDF2WithHmacSHA1 and PBKDF2WithHmacSHA1And8bit) and core/java/android/app/backup/FullBackup.java
(the domain tokens of APP_TREES).

The payload is decrypted and inflated once into a plain tar beside the data folder, read by
the tar seeker and deleted by cleanup(). Each member is searched under the path its domain
token stands for on the device, with the root/ prefix every seeker gives, so the artifacts'
patterns match as on a file system input; the run log names the file that records every
member's name in the backup beside the name it is searched under.
"""

import atexit
import getpass
import hashlib
import os
import re
import sys
import tarfile
import zlib

from Crypto.Cipher import AES

from scripts.ilapfuncs import logfunc
from scripts.raw_image import _secret_given
from scripts.search_files import FileSeekerTar

MAGIC = b'ANDROID BACKUP\n'
SPOOL_NAME = '_android_backup.tar'
RECORD_NAME = 'Android backup members.tsv'

# FullBackup.java domain token -> the folder it stands for on the device. The header does
# not record which Android user was backed up, so user 0 is written.
APP_TREES = {
    'r': 'data/data/{}', 'f': 'data/data/{}/files', 'db': 'data/data/{}/databases',
    'sp': 'data/data/{}/shared_prefs', 'c': 'data/data/{}/cache', 'nb': 'data/data/{}/no_backup',
    'd_r': 'data/user_de/0/{}', 'd_f': 'data/user_de/0/{}/files', 'd_db': 'data/user_de/0/{}/databases',
    'd_sp': 'data/user_de/0/{}/shared_prefs', 'd_c': 'data/user_de/0/{}/cache',
    'd_nb': 'data/user_de/0/{}/no_backup',
    'ef': 'storage/emulated/0/Android/data/{}/files', 'obb': 'storage/emulated/0/Android/obb/{}',
    'a': 'data/app/{}',
}


class BackupError(ValueError):
    """Not an Android backup, or the password does not open it."""


def device_path(name):
    """The path a backup member is searched under. A name outside the domains above
    (apps/<package>/_manifest, apps/<package>/k/...) is kept as it is."""
    parts = name.split('/')
    if len(parts) >= 3 and parts[0] == 'apps' and parts[2] in APP_TREES:
        return '/'.join([APP_TREES[parts[2]].format(parts[1])] + parts[3:])
    if len(parts) >= 2 and parts[0] == 'shared':
        rest = parts[1:] if parts[1].isdigit() else ['0'] + parts[1:]
        return '/'.join(['storage/emulated'] + rest)
    return name


def unsafe(name):
    """A member name that would be written outside the data folder."""
    return name[:1] in ('/', '\\') or '..' in re.split(r'[\\/]', name)


def read_header(handle):
    """The header as a dict, the file left at the start of the payload."""
    if handle.read(len(MAGIC)) != MAGIC:
        raise BackupError('not an Android backup: it does not start with "ANDROID BACKUP"')

    def line():
        return handle.readline(4096).rstrip(b'\n').decode('ascii', 'replace')

    try:
        header = {'version': int(line()), 'compressed': int(line()) != 0, 'encryption': line()}
        if header['encryption'] == 'AES-256':
            header.update(user_salt=bytes.fromhex(line()), checksum_salt=bytes.fromhex(line()),
                          rounds=int(line()), user_iv=bytes.fromhex(line()), key_blob=bytes.fromhex(line()))
    except ValueError as ex:
        raise BackupError(f'the Android backup header does not read ({type(ex).__name__})') from None
    if header['encryption'] not in ('none', 'AES-256'):
        raise BackupError(f'the Android backup names an encryption this reader does not know: '
                          f'"{header["encryption"][:20]}"')
    return header


def _unpad(data):
    count = data[-1] if data else 0
    return data[:-count] if 1 <= count <= 16 and data.endswith(bytes([count]) * count) else None


def _checksum_input(key):
    """PasswordUtils.makeKeyChecksum turns each signed byte of the key into a char (0x80 to
    0xFF become 0xFF80 to 0xFFFF), which PBKDF2WithHmacSHA1 takes as UTF-8."""
    return ''.join(chr(b | 0xFF00 if b >= 0x80 else b) for b in key).encode('utf-8')


def unlock(header, password):
    """(key, IV) of the payload of an encrypted backup; BackupError when the password does not open it."""
    if isinstance(password, bytes):
        password = password.decode('utf-8', 'surrogateescape')
    tries = [(password.encode('utf-8', 'surrogateescape'), _checksum_input)]
    if header['version'] == 1:  # PBKDF2WithHmacSHA1And8bit: the low byte of each char
        tries.append((bytes(ord(c) & 0xFF for c in password), bytes))
    for secret, checksum_input in tries:
        user_key = hashlib.pbkdf2_hmac('sha1', secret, header['user_salt'], header['rounds'], 32)
        blob = _unpad(AES.new(user_key, AES.MODE_CBC, header['user_iv']).decrypt(header['key_blob']))
        fields, at = [], 0
        while blob and len(fields) < 3 and at < len(blob):
            fields.append(blob[at + 1:at + 1 + blob[at]])
            at += 1 + blob[at]
        if len(fields) == 3 and hashlib.pbkdf2_hmac(
                'sha1', checksum_input(fields[1]), header['checksum_salt'], header['rounds'], 32) == fields[2]:
            return fields[1], fields[0]
    raise BackupError('the password does not open this Android backup')


def password_opens(path, password):
    """Whether password opens the encrypted backup at path."""
    with open(path, 'rb') as handle:
        header = read_header(handle)
    try:
        unlock(header, password)
    except BackupError:
        return False
    return True


def is_encrypted(path):
    with open(path, 'rb') as handle:
        return read_header(handle)['encryption'] == 'AES-256'


def write_payload(path, out, password=None):
    """Write the backup's tar to out, decrypted and inflated. Returns (header, cut): cut is
    True when the payload ends before its end, as an interrupted adb backup leaves it."""
    with open(path, 'rb') as handle:
        header = read_header(handle)
        cipher = None
        if header['encryption'] == 'AES-256':
            if not password:
                raise BackupError('this Android backup is encrypted and opens only with its password')
            key, iv = unlock(header, password)
            cipher = AES.new(key, AES.MODE_CBC, iv)
        inflate = zlib.decompressobj() if header['compressed'] else None
        held, cut = b'', False
        while True:
            raw = handle.read(1 << 20)
            plain = raw
            if cipher:
                data = held + raw
                end = len(data) - (16 if raw else 0)  # the last block is unpadded at the end only
                end -= end % 16
                plain, held = cipher.decrypt(data[:end]), data[end:]
                if not raw:  # a cut payload leaves no padding: its last block is not kept
                    unpadded = _unpad(plain)
                    cut = bool(held) or unpadded is None
                    plain = unpadded or b''
            if inflate:
                plain = inflate.decompress(plain) + (b'' if raw else inflate.flush())
                cut = cut or (not raw and not inflate.eof)
            out.write(plain)
            if not raw:
                return header, cut


def cli_backup_password(path, password_file=None, password_env=None, at_terminal=None):
    """The password of the backup at path for a command line run, checked before the run;
    None for a backup that is not encrypted. It comes from --image_password_file or
    --image_password_env, else is asked for at a terminal. ValueError says why it cannot open."""
    try:
        if not is_encrypted(path):
            return None
        given = _secret_given(password_file, password_env)
    except OSError as ex:
        raise ValueError(f'the Android backup or its password file could not be read ({type(ex).__name__})') from None
    if given is not None:
        if password_opens(path, given):
            return given
        raise ValueError('the password given does not open this Android backup')
    if at_terminal is None:
        at_terminal = sys.stdin is not None and sys.stdin.isatty()
    if not at_terminal:
        raise ValueError('this Android backup is encrypted and opens only with its password; give it '
                         'with --image_password_file or --image_password_env, or run at a terminal '
                         'to be asked for it')
    for _ in range(3):
        typed = getpass.getpass(f'Password for {os.path.basename(path)}: ')
        if password_opens(path, typed):
            return typed
        print('That password does not open the backup.', file=sys.stderr)
    raise ValueError('the password does not open this Android backup')


def cut_at_last_whole_member(spool):
    """End the tar at the header of the member whose data it does not hold to its end, so
    that member is not read as a shorter file. Its name, or None when no member is cut."""
    size = os.path.getsize(spool)
    with tarfile.open(spool) as archive:
        cut = next((m for m in iter(archive.next, None) if m.offset_data + m.size > size), None)
    if cut is None:
        return None
    os.truncate(spool, cut.offset)
    return cut.name


class FileSeekerAndroidBackup(FileSeekerTar):
    """An adb backup, read as the tar inside it with each member under its device path.

    The password opens the backup and is not kept. A member whose name would be written
    outside the data folder is not searched, and the run log counts it."""

    def __init__(self, backup_path, data_folder, password=None):
        report_folder = os.path.dirname(os.path.normpath(data_folder))
        spool = os.path.join(report_folder, SPOOL_NAME)
        self.renamed = []
        try:
            with open(spool, 'wb') as out:
                header, cut = write_payload(backup_path, out, password)
            logfunc(f'Android backup: format version {header["version"]}, '
                    f'{"compressed" if header["compressed"] else "not compressed"}, encryption '
                    f'{header["encryption"]}; its tar is read from a copy deleted at the end of the run')
            # A backup that is not compressed or encrypted shows its cut only in the tar
            cut_name = cut_at_last_whole_member(spool)
            if cut or cut_name is not None:
                logfunc('Android backup: the payload ends before its end, as an interrupted backup '
                        'leaves it; the members up to there are read')
            if cut_name is not None:
                self.renamed.append((cut_name, ''))
                logfunc(f'Android backup: {cut_name} is not staged: the backup ends inside it')
            FileSeekerTar.__init__(self, spool, data_folder)
        except BaseException:
            if getattr(self, 'tar_file', None) is not None:
                self.tar_file.close()
            if os.path.exists(spool):
                os.remove(spool)
            raise
        self._spool_path = spool
        atexit.register(self._discard_spool)
        record = os.path.join(report_folder, '_HTML', '_Script_Logs', RECORD_NAME)
        os.makedirs(os.path.dirname(record), exist_ok=True)
        with open(record, 'w', encoding='utf-8', newline='') as members:
            members.write('Name in the backup\tSearched as\n')
            members.writelines(f'{old}\t{new}\n' for old, new in self.renamed)
        apps = {old.split('/')[1] for old, _ in self.renamed if old.startswith('apps/')}
        logfunc(f'Android backup: {len(self.renamed):,} members of {len(apps):,} packages; each name in '
                f'the backup and the device path it is searched under are in _Script_Logs/{RECORD_NAME}')

    def _index_member_names(self):
        """Rename each member to its device path, then index as the tar seeker does,
        leaving out the members refused."""
        refused, unsafe_count = set(), 0
        for member in self.tar_file.getmembers():
            original = member.name
            if unsafe(original):
                unsafe_count += 1
                refused.add(member)
                self.renamed.append((original, ''))
                continue
            member.name = device_path(original)
            self.renamed.append((original, member.name))
        if unsafe_count:
            logfunc(f'Android backup: {unsafe_count} members with an absolute name or ".." in their '
                    'name are not read')
        search_members, other_versions = FileSeekerTar._index_member_names(self)
        return [m for m in search_members if m not in refused], other_versions
