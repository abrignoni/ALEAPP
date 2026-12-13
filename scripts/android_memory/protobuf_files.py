"""Protobuf files of apps and of the system cached in RAM, decoded without their schema.

Files named *.pb, *.proto, *.protobuf, *.binarypb or *.pb.<n> whose pages are all in RAM and that parse in full
as a protobuf message (optionally after a 4-byte version header) are decoded into a field tree (field numbers in
place of names) and the list of their text values."""
import re

from . import page_cache
from . import pbuf

NAME = re.compile(r'\.(pb|proto|protobuf|binarypb|pbtxt-bin)(\.\d+)?$|/tombstone_\d+\.pb$', re.I)
APP = re.compile(r'^/data/(?:data|user(?:_de)?/\d+)/([^/]+)/')
MAX_FILE = 2 * 1024 * 1024
COLUMNS = ['app', 'path', 'file_size', 'fields', 'text_values', 'decoded']


def files(m, cache, log=print):
    rows = []
    for path in sorted(cache):
        size, pages = cache[path]
        if not path.startswith('/data/') or not NAME.search(path) or not 2 <= size <= MAX_FILE \
                or len(pages) * 4096 < size:
            continue
        b = page_cache.file_bytes(m, size, pages)
        tree, how = None, ''
        for skip, label in ((0, 'whole file'), (4, 'after a 4-byte header')):
            try:
                tree = pbuf.decode(b[skip:])
                how = label
                break
            except Exception:                              # noqa: BLE001  not protobuf  # pylint: disable=broad-exception-caught
                continue
        if not tree:
            continue
        text = '\n'.join(pbuf.render(tree))
        strs = [s for s in pbuf.strings(tree) if len(s) >= 2]
        app = APP.match(path)
        rows.append(dict(offset=pages[0], app=app.group(1) if app else 'system', path=path, file_size=size,
                         fields=text[:30000] + ('\n...' if len(text) > 30000 else ''),
                         text_values='\n'.join(strs)[:10000], decoded=how))
    log('    protobuf files: %d decoded' % len(rows))
    return rows
