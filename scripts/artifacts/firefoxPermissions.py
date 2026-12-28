__artifacts_v2__ = {
    "get_firefoxPermissions": {
        "name": "Firefox - Permissions",
        "description": "Firefox site permissions (origin, permission type, status, modification and expiration times) and the last recorded interaction with each site.",
        "author": "Kevin Pagano (@stark4n6)",
        "creation_date": "2022-01-12",
        "last_update_date": "2026-12-22",
        "requirements": "none",
        "category": "Browsers",
        "notes": "Reference: Mozilla, 'nsIPermissionManager (ALLOW_ACTION=1, DENY_ACTION=2); any other stored value, including PROMPT_ACTION=3, is shown as stored', https://github.com/mozilla-firefox/firefox/blob/6d751cf5d0af4b7fcc1b232b6c2ba0551afabe1d/netwerk/base/nsIPermissionManager.idl Rows come from moz_perms in permissions.sqlite and from site_permissions in site_permissions_database, which holds choices such as location, camera, microphone and notification. In that table 1 is allowed and -1 is blocked, and a permission stored as 0, no decision, has no row (https://github.com/mozilla-firefox/firefox/blob/6d751cf5d0af4b7fcc1b232b6c2ba0551afabe1d/mobile/android/android-components/components/concept/engine/src/main/java/mozilla/components/concept/engine/permission/SitePermissions.kt#L32-L35). Its autoplay values can be defaults: the same file sets them to blocked and allowed when nothing is chosen (L24-L25). For those rows Modification Timestamp is saved_at, read as Unix milliseconds; whether it is updated on each change was not sourced. site_permissions had no row on the images checked. Last Interaction is lastInteractionTime of moz_origin_interactions, read as Unix milliseconds. In the cited code it is updated when the user interacts with the site (https://github.com/mozilla-firefox/firefox/blob/6d751cf5d0af4b7fcc1b232b6c2ba0551afabe1d/netwerk/base/nsIPermissionManager.idl#L290-L296) and also when a permission of the site is added or changed (https://github.com/mozilla-firefox/firefox/blob/6d751cf5d0af4b7fcc1b232b6c2ba0551afabe1d/extensions/permissions/PermissionManager.cpp#L2309-L2327), so it does not by itself show a visit. That time can be kept under the origin without the part after ^, and it is then shown on the permissions of that origin. A site with an interaction and no permission has a row with no permission type. Browser is the app's package name, so Tor Browser and other browsers built on Firefox for Android are listed too. The databases of every Android user are read, and a row that several copies of one database share is listed once. On the images in sample_data every row came from org.mozilla.firefox and Android user 0.",
        "paths": ('*/files/mozilla/*/permissions.sqlite*',
                  '*/databases/site_permissions_database*'),
        "output_types": "standard",
        "artifact_icon": "globe",
        "sample_data": {
            "emu_a15_oss_v5": "Android 15 | 2 rows",
            "emu_a15_oss_v6": "Android 15 | 2 rows",
            "emu_a15_oss_v7": "Android 15 | 2 rows",
            "emu_a15_oss_v9": "Android 15 | 2 rows",
            "hickman_a13": "Android 13 | 8 rows",
            "pixel3_a11": "Android 11 | 5 rows",
            "pixel3_a12": "Android 12 | 8 rows",
            "pixel7a_a14": "Android 14 | org.mozilla.firefox vc 2016030615 | 5 rows",
        },
    }
}

from scripts.artifacts.firefox import gecko_rows, read_rows
from scripts.ilapfuncs import artifact_processor, convert_human_ts_to_utc

QUERY = '''
    SELECT
    datetime(NULLIF(modificationTime,0)/1000,'unixepoch') AS ModDate,
    origin,
    type,
    CASE permission
        WHEN 1 THEN 'Allow'
        WHEN 2 THEN 'Block'
        ELSE permission
    END AS PermState,
    CASE expireTime
        WHEN 0 THEN ''
        ELSE datetime(expireTime/1000,'unixepoch')
    END AS ExpireDate
    FROM moz_perms
    ORDER BY ModDate ASC, moz_perms.id'''

INTERACTIONS = '''
    SELECT datetime(lastInteractionTime/1000,'unixepoch'), origin FROM moz_origin_interactions'''

# SitePermissions.Status; 0 is NO_DECISION
SITE_STATUS = {-1: 'Block', 1: 'Allow'}
SITE_PERMISSIONS = ('location', 'notification', 'microphone', 'camera', 'bluetooth', 'local_storage',
                    'autoplay_audible', 'autoplay_inaudible', 'media_key_system_access',
                    'cross_origin_storage_access', 'local_device_access', 'local_network_access')


@artifact_processor
def get_firefoxPermissions(context):
    stores = {}

    def interaction(path, row):
        """The time this copy records for a site, or for its origin without the attributes after ^."""
        if path not in stores:
            stores[path] = {origin: moment for moment, origin in read_rows(path, INTERACTIONS)}
        times = stores[path]
        return (times.get(row[1]) or times.get(row[1].split('^')[0]),)

    rows, sources = gecko_rows(context, 'permissions.sqlite', QUERY, interaction)
    data_list = [(convert_human_ts_to_utc(changed), convert_human_ts_to_utc(expires), convert_human_ts_to_utc(used),
                  origin, kind, status, browser, user)
                 for changed, origin, kind, status, expires, used, browser, user in rows]
    last_used = {}
    for moment, origin, browser, user in gecko_rows(context, 'permissions.sqlite', INTERACTIONS)[0]:
        site = (origin, browser, user)
        last_used[site] = max(moment or '', last_used.get(site, ''))
    seen = set()
    for row in data_list:
        seen.update({(row[3], *row[6:]), (row[3].split('^')[0], *row[6:])})
    choices, paths = gecko_rows(
        context, 'site_permissions_database',
        f"SELECT datetime(saved_at/1000,'unixepoch'), origin, {', '.join(SITE_PERMISSIONS)} FROM site_permissions")
    for saved, origin, *stored, browser, user in choices:
        site = (origin, browser, user)
        for kind, status in zip(SITE_PERMISSIONS, stored):
            if status:
                seen.add(site)
                data_list.append((convert_human_ts_to_utc(saved), '', convert_human_ts_to_utc(last_used.get(site)),
                                  origin, kind, SITE_STATUS.get(status, status), *site[1:]))
    # A site with a recorded interaction and no permission has a row of its own.
    for site, moment in last_used.items():
        if site not in seen:
            data_list.append(('', '', convert_human_ts_to_utc(moment), site[0], '', '', *site[1:]))

    data_headers = (
        ('Modification Timestamp', 'datetime'),
        ('Expiration Timestamp', 'datetime'),
        ('Last Interaction', 'datetime'),
        'Origin Site',
        'Permission Type',
        'Status',
        'Browser',
        'Android User',
    )
    return data_headers, data_list, '\n'.join(sources + paths)
