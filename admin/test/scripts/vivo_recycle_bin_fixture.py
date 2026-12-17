"""Builds a synthetic vivo file manager recycle bin (.vivoFileRecycleBin with fm_recycle.db).

Every value is invented. The table has only the columns scripts/artifacts/vivoFileManagerRecycleBin.py reads,
without types or keys, so data built here proves the parser handles these names and says nothing about the
full schema the app writes. The recycle paths are placeholders in an assumed layout (the folder name, then a
file name); the layout the app uses was not seen while writing the module. The recycled files are tiny
placeholders (one PNG image named .jpg, one file inside a recycled folder, one file no row names); the module
does not read them, and they are there so a test can show that.

test_vivo_file_manager_recycle_bin.py builds its cases with build_tree. Run as a script, this module writes
the zip used for the committed test case
(make_test_data.py vivoFileManagerRecycleBin --case 1 --input <zip>):

    python admin/test/scripts/vivo_recycle_bin_fixture.py <output zip>
"""
import os
import sqlite3
import struct
import sys
import tempfile
import zipfile
import zlib

BIN = '.vivoFileRecycleBin'
SCHEMA = ('CREATE TABLE recycle_files (_id, recycle_path, src_path, name, type, date_added, file_size, '
          'is_dir)')

#: 2026-01-01T00:00:00Z, in epoch milliseconds.
T0 = 1767225600000


def png_bytes():
    """A valid 1x1 PNG."""
    def chunk(kind, data):
        return struct.pack('>I', len(data)) + kind + data + struct.pack('>I', zlib.crc32(kind + data))
    return (b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', 1, 1, 8, 2, 0, 0, 0))
            + chunk(b'IDAT', zlib.compress(b'\x00\xff\x00\x00')) + chunk(b'IEND', b''))


def owner_rows(user='0'):
    """(_id, recycle_path, src_path, name, type, date_added, file_size, is_dir) for user's bin."""
    root = f'/storage/emulated/{user}'
    return [
        (1, f'{root}/{BIN}/example_photo.jpg', f'{root}/DCIM/Example/example_photo.jpg', 'example_photo.jpg',
         1, T0, len(png_bytes()), 0),
        (2, f'{root}/{BIN}/example_folder', f'{root}/Documents/example_folder', 'example_folder', 0, T0 + 1500,
         4096, 1),
        (3, f'{root}/{BIN}/missing_note.txt', f'{root}/Download/missing_note.txt', 'missing_note.txt', 3,
         T0 + 3000, 12, 0),
    ]


#: Relative path -> bytes of the files in the owner's bin besides the database.
OWNER_FILES = {
    'example_photo.jpg': png_bytes(),
    'example_folder/inside.txt': b'synthetic\n',
    'stray_file.txt': b'not named by any row\n',
}


def write_database(path, rows, schema=SCHEMA):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    db = sqlite3.connect(path)
    db.execute(schema)
    if rows:
        width = len(rows[0])
        db.executemany(f'INSERT INTO recycle_files VALUES ({", ".join("?" * width)})', rows)
    db.commit()
    db.close()


def build_tree(root):
    """Writes the case tree under root and returns {label: path} of the databases written.

    data/media/0 and mnt/runtime/default/emulated/0 are two spellings of the owner's shared storage and hold the
    same database (read once); data/media/10 is a second user with one row of its own; a folder named like the
    vivo gallery's bin (.vivoRecycleBin) must not be read."""
    written = {}
    for label, prefix in (('owner', 'data/media/0'), ('owner_view', 'mnt/runtime/default/emulated/0')):
        base = os.path.join(root, prefix, BIN)
        written[label] = os.path.join(base, 'fm_recycle.db')
        write_database(written[label], owner_rows())
        for relative, data in OWNER_FILES.items():
            target = os.path.join(base, *relative.split('/'))
            os.makedirs(os.path.dirname(target), exist_ok=True)
            with open(target, 'wb') as handle:
                handle.write(data)
    second = os.path.join(root, 'data/media/10', BIN, 'fm_recycle.db')
    write_database(second, [(7, f'/storage/emulated/10/{BIN}/second_user.pdf',
                             '/storage/emulated/10/Download/second_user.pdf', 'second_user.pdf', 2, T0 + 60000,
                             2048, 0)])
    written['second'] = second
    decoy = os.path.join(root, 'data/media/0/Android/data/com.example.gallery/files/.vivoRecycleBin/fm_recycle.db')
    write_database(decoy, owner_rows())
    written['decoy'] = decoy
    return written


def main(output):
    with tempfile.TemporaryDirectory() as folder:
        build_tree(folder)
        with zipfile.ZipFile(output, 'w', zipfile.ZIP_DEFLATED) as archive:
            for here, _dirs, names in sorted(os.walk(folder)):
                for name in sorted(names):
                    path = os.path.join(here, name)
                    archive.write(path, os.path.relpath(path, folder).replace(os.sep, '/'))


if __name__ == '__main__':
    main(sys.argv[1])
