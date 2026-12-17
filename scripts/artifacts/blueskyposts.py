__artifacts_v2__ = {
    "get_blueskyposts": {
        "name": "Bluesky - Posts",
        "description": "Bluesky feed and posts cached in the http-cache",
        "author": "Alexis Brignoni",
        "creation_date": "2024-11-20",
        "last_update_date": "2026-12-17",
        "requirements": "none",
        "category": "Social Media",
        "notes": "Times are the record's ISO 8601 text converted to UTC; a value with no Z or offset, or one that does not parse, is blank. None of the 21 images in sample_data holds this app's package; they are checked absences.",
        "paths": ('*/xyz.blueskyweb.app/cache/http-cache/*.*',),
        "output_types": "standard",
        "artifact_icon": "edit",
        "sample_data": {
            "anne_a15": "Android 15 | no xyz.blueskyweb.app package in the file listing, 0 rows",
            "cookbook_a11": "Android 11 | no xyz.blueskyweb.app package in the file listing, 0 rows",
            "dragna_pixel9a_a16": "Android 16 | no xyz.blueskyweb.app package in the file listing, 0 rows",
            "emu_a15_oss_v7": "Android 15 | no xyz.blueskyweb.app package in the file listing, 0 rows",
            "galaxys10_a10": "Android 10 | no xyz.blueskyweb.app package in the file listing, 0 rows",
            "hc_pixel8pro_a16": "Android 16 | no xyz.blueskyweb.app package in the file listing, 0 rows",
            "hc_pixel8pro_a17": "Android 17 | no xyz.blueskyweb.app package in the file listing, 0 rows",
            "hickman_a13": "Android 13 | no xyz.blueskyweb.app package in the file listing, 0 rows",
            "kevin_pocox7_a15": "Android 15 | no xyz.blueskyweb.app package in the file listing, 0 rows",
            "pixel3_a11": "Android 11 | no xyz.blueskyweb.app package in the file listing, 0 rows",
            "pixel3_a12": "Android 12 | no xyz.blueskyweb.app package in the file listing, 0 rows",
            "pixel7a_a14": "Android 14 | no xyz.blueskyweb.app package in the file listing, 0 rows",
            "russell_a14": "Android 14 | no xyz.blueskyweb.app package in the file listing, 0 rows",
            "russell_pixel6a_a13": "Android 13 | no xyz.blueskyweb.app package in the file listing, 0 rows",
            "s20fe_a13": "Android 13 | no xyz.blueskyweb.app package in the file listing, 0 rows",
            "samsung_a166u_a16_known_20261117": "Android 166 | no xyz.blueskyweb.app package in the file listing, 0 rows",
            "samsunga53_a14": "Android 14 | no xyz.blueskyweb.app package in the file listing, 0 rows",
            "samsungs20_a13": "Android 13 | no xyz.blueskyweb.app package in the file listing, 0 rows",
            "sharon_a13": "Android 13 | no xyz.blueskyweb.app package in the file listing, 0 rows",
            "sharon_a14": "Android 14 | no xyz.blueskyweb.app package in the file listing, 0 rows",
            "userb2_a13": "Android 13 | no xyz.blueskyweb.app package in the file listing, 0 rows",
        },
    }
}

import datetime
import json

from scripts.ilapfuncs import artifact_processor


def _iso_to_utc(value):
    """Aware UTC datetime for an ISO text with a Z or an offset; None otherwise."""
    if not value:
        return None
    try:
        parsed = datetime.datetime.fromisoformat(str(value).replace('Z', '+00:00'))
    except (ValueError, TypeError):
        return None
    if parsed.tzinfo is None:
        return None
    return parsed.astimezone(datetime.timezone.utc)


def _extract_post(post, collection):
    record = post.get('record', {})
    author = post.get('author', {})
    langs = record.get('langs')
    langs = ', '.join(langs) if isinstance(langs, list) else (langs or '')
    return (
        _iso_to_utc(record.get('createdAt')), _iso_to_utc(author.get('createdAt')), collection,
        record.get('$type'), author.get('handle'), author.get('displayName'), record.get('text'),
        post.get('replyCount'), post.get('repostCount'), post.get('likeCount'), post.get('quoteCount'),
        author.get('avatar'), author.get('did'), langs, post.get('cid'), post.get('uri'))


@artifact_processor
def get_blueskyposts(context):
    files_found = context.get_files_found()
    seen = set()
    data_list = []
    source_path = ''
    for file_found in files_found:
        file_found = str(file_found)
        try:
            with open(file_found, 'r', encoding='utf-8') as handle:
                data = json.load(handle)
        except (ValueError, OSError, UnicodeDecodeError):
            continue
        if not isinstance(data, dict):
            continue
        source_path = file_found
        for collection, key in (('Feed', 'feed'), ('Posts', 'posts')):
            for entry in data.get(key) or []:
                post = entry.get('post') if collection == 'Feed' else entry
                if not isinstance(post, dict):
                    continue
                row = _extract_post(post, collection)
                if row not in seen:
                    seen.add(row)
                    data_list.append(row)

    data_headers = (('Timestamp', 'datetime'), ('Author Created At', 'datetime'), 'Collection', 'Type',
                    'Handle', 'Display Name', 'Text', 'Reply Count', 'Repost Count', 'Like Count',
                    'Quote Count', 'Avatar', 'DID', 'Language', 'CID', 'URI')
    return data_headers, data_list, source_path
