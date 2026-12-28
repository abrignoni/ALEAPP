"""Instagram's list of pending media (files/<account id>_pending_media.json) cached in RAM.

The file is a JSON list with one object per photo or video being uploaded. Instagram does not document it: the
values are read from the keys whose names say what they hold, and the status words are reported as stored.
"""
import datetime
import json
import re

from . import page_cache
from .artifact_parsers import coord

PATH = re.compile(r'^/data/(?:data|user/\d+)/com\.instagram\.android/files/(\d+)_pending_media\.json$')
MAX_FILE = 16 * 1024 * 1024
COLUMNS = ['last_interaction_utc', 'created_utc', 'media_type', 'original_path', 'pending_path', 'caption',
           'latitude', 'longitude', 'server_status', 'target_status', 'share_type', 'draft', 'account_id', 'path']


def _ms(v):
    if isinstance(v, bool) or not isinstance(v, int) or not 946684800000 <= v <= 4102444800000:
        return None
    return datetime.datetime.fromtimestamp(v / 1000, datetime.timezone.utc).strftime('%Y-%m-%d %H:%M:%S.%f')[:-3]


def _entries(doc):
    """The media objects of the document, at any depth of its lists."""
    if isinstance(doc, list):
        for x in doc:
            yield from _entries(x)
    elif isinstance(doc, dict) and 'mediaType' in doc:
        yield doc


def _yes_no(values):
    known = [v for v in values if isinstance(v, bool)]
    return None if not known else 'yes' if any(known) else 'no'


def uploads(m, cache, log=print):
    rows = []
    for path in sorted(cache):
        x = PATH.match(path)
        if not x:
            continue
        size, pages = cache[path]
        missing = sum(1 for i in range((size + 4095) // 4096) if i not in pages)
        if missing or not 2 <= size <= MAX_FILE:
            log('    Instagram pending media: %s is not read (%d bytes, %d pages not in RAM)' % (path, size, missing))
            continue
        try:
            doc = json.loads(page_cache.file_bytes(m, size, pages).decode('utf-8'))
        except ValueError as ex:
            log('    Instagram pending media: %s is not read (%s)' % (path, type(ex).__name__))
            continue
        for e in _entries(doc):
            rows.append(dict(
                offset=pages[0], last_interaction_utc=_ms(e.get('lastUserInteractionTime')),
                created_utc=_ms(e.get('time_created')), media_type=e.get('mediaType'),
                original_path=e.get('originalImageMediaPath') or e.get('originalVideoMediaPath'),
                pending_path=e.get('imageFilePath'), caption=e.get('caption') if isinstance(e.get('caption'), str) else None,
                server_status=e.get('serverStatus'), target_status=e.get('targetStatus'), share_type=e.get('share_type'),
                draft=_yes_no([e.get('is_draft'), e.get('is_stories_draft'), e.get('from_drafts')]),
                account_id=x.group(1), path=path,
                latitude=coord(90)(e.get('latitude')), longitude=coord(180)(e.get('longitude'))))
    log('    Instagram pending media: %d items' % len(rows))
    return rows
