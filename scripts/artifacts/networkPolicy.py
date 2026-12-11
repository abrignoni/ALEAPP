__artifacts_v2__ = {
    "networkPolicySettings": {
        "name": "Network Policy - Settings",
        "description": "The policy-list attributes of netpolicy.xml (file version, restrictBackground) and any "
                       "element the source does not name",
        "author": "@G33KF, Claude",
        "creation_date": "2026-11-27",
        "last_update_date": "2026-12-03",
        "requirements": "none",
        "category": "Network & Connectivity",
        "notes": "One row per attribute of policy-list, and one per attribute of an element the source does not "
                 "name (Element gives its path; an element with no attribute gives one row with Attribute "
                 "blank). NetworkPolicyManagerService.java (AOSP android-12.0.0_r1, the TAG_*, ATTR_* and "
                 "VERSION_* constants): policy-list carries version and restrictBackground, the global "
                 "restrict-background switch. The file is plain XML (the Android 10 and 11 images) or ABX (the "
                 "later ones); the elements written after policy-list are read too. Every public image held an empty "
                 "whitelist element (one row with Attribute "
                 "blank) and no subscription-plan; whitelist entries (restrict-background, "
                 "revoked-restrict-background) and subscription plans are reported here as elements with their "
                 "attributes. Network Policy - App "
                 "Policies cross-references bugreportNetwork; netstats reads the usage files, not this file. Run on "
                 "the seven public images (sample_data); vendor builds other than Samsung are "
                 "unverified.",
        "paths": ('*/system/netpolicy.xml', '*/system/packages.xml'),
        "output_types": ["html", "tsv", "lava"],
        "artifact_icon": "settings",
        "sample_data": {
            "pixel3_a11": "Android 11 | 3 rows",
            "pixel3_a12": "Android 12 | 3 rows",
            "hickman_a13": "Android 13 | 3 rows",
            "userb2_a13": "Android 13 | 3 rows",
            "samsunga53_a14": "Android 14 | 3 rows",
            "pixel7a_a14": "Android 14 | 3 rows",
            "galaxys10_a10": "Android 10 | 3 rows",
        },
    },
    "networkPolicyNetworks": {
        "name": "Network Policy - Network Policies",
        "description": "The network-policy elements of netpolicy.xml: template, subscriber id, billing cycle, "
                       "warning and limit bytes, snooze times, metered and inferred",
        "author": "@G33KF, Claude",
        "creation_date": "2026-11-27",
        "last_update_date": "2026-12-03",
        "requirements": "none",
        "category": "Network & Connectivity",
        "notes": "One row per network-policy element, attribute names from NetworkPolicyManagerService.java "
                 "(AOSP android-12.0.0_r1). Template Name reads Network Template as a MATCH_* constant of "
                 "NetworkTemplate.java (MOBILE 1, WIFI 4, ETHERNET 5, MOBILE_WILDCARD 6, WIFI_WILDCARD 7, "
                 "BLUETOOTH 8, PROXY 9, CARRIER 10), and Subscriber ID Match Rule names "
                 "SUBSCRIBER_ID_MATCH_RULE_EXACT 0 and _ALL 1; a number with no constant is kept as stored. "
                 "Cycle times are the stored text. The value -1 is labelled from NetworkPolicy.java, which "
                 "declares CYCLE_NONE, WARNING_DISABLED, LIMIT_DISABLED and SNOOZE_NEVER as -1; any other value is "
                 "kept as stored, and the unit of the snooze values is not established here. cycleDay, "
                 "cycleTimezone and lastSnooze belong to older file versions. An attribute the source does not "
                 "name is kept in Other Attributes (as stored). Run on the seven public images (sample_data); vendor "
                 "builds other than Samsung are unverified.",
        "paths": ('*/system/netpolicy.xml', '*/system/packages.xml'),
        "output_types": ["html", "tsv", "lava"],
        "artifact_icon": "bar-chart-2",
        "sample_data": {
            "pixel3_a11": "Android 11 | 1 row",
            "pixel3_a12": "Android 12 | 1 row",
            "hickman_a13": "Android 13 | 2 rows",
            "userb2_a13": "Android 13 | 1 row",
            "samsunga53_a14": "Android 14 | 2 rows",
            "pixel7a_a14": "Android 14 | 1 row",
            "galaxys10_a10": "Android 10 | 3 rows",
        },
    },
    "networkPolicyUids": {
        "name": "Network Policy - App Policies",
        "description": "The uid-policy and app-policy elements of netpolicy.xml with their background data flags "
                       "and the package from packages.xml",
        "author": "@G33KF, Claude",
        "creation_date": "2026-11-27",
        "last_update_date": "2026-12-11",
        "requirements": "none",
        "category": "Network & Connectivity",
        "notes": "One row per uid-policy (uid, policy) or app-policy (appId, policy; older versions) element. "
                 "Policy Flags names the bits of Policy from the POLICY_* constants of NetworkPolicyManager.java "
                 "(AOSP android-12.0.0_r1): 0 POLICY_NONE, 0x1 POLICY_REJECT_METERED_BACKGROUND, 0x4 "
                 "POLICY_ALLOW_METERED_BACKGROUND; a bit with no constant is kept as unknown(0x..). Package is "
                 "the name netstats.map_uids gives the number from packages.xml of the same extraction: a uid "
                 "held by a shared-user element is named with that shared user. Name Source says which: package, "
                 "shared-user or netstats special uid. A number with no match keeps Package and Name Source "
                 "blank; a uid of another Android user finds none. app-policy and "
                 "POLICY_REJECT_METERED_BACKGROUND are exercised by the unit test only. An app without a row "
                 "here has no uid-policy or app-policy entry, which says nothing about its use; a whitelist "
                 "entry (restrict-background or revoked-restrict-background) for its uid is listed in Network "
                 "Policy - Settings and also bears on its background data. The netpolicy service dump of a bug "
                 "report lists the same service's per-UID policies (bugreport_netpolicy_uid_entries in "
                 "bugreportNetwork); this artifact reads the file the service keeps them in. Run on the seven public "
                 "images "
                 "(sample_data); vendor builds other than Samsung are unverified.",
        "paths": ('*/system/netpolicy.xml', '*/system/packages.xml'),
        "output_types": ["html", "tsv", "lava"],
        "artifact_icon": "shield",
        "sample_data": {
            "pixel3_a11": "Android 11 | 13 rows",
            "pixel3_a12": "Android 12 | 8 rows",
            "hickman_a13": "Android 13 | 9 rows",
            "userb2_a13": "Android 13 | 6 rows",
            "samsunga53_a14": "Android 14 | 26 rows",
            "pixel7a_a14": "Android 14 | 7 rows",
            "galaxys10_a10": "Android 10 | 13 rows",
        },
    },
}

import json
import os
import re
import xml.etree.ElementTree as ET

from scripts.artifacts.netstats import map_uids
from scripts.artifacts.storagePathViews import unique_files
from scripts.ilapfuncs import abxread, artifact_processor, logfunc

_MATCH = {'1': 'MOBILE', '4': 'WIFI', '5': 'ETHERNET', '6': 'MOBILE_WILDCARD', '7': 'WIFI_WILDCARD',
          '8': 'BLUETOOTH', '9': 'PROXY', '10': 'CARRIER'}
_SUB_RULE = {'0': 'EXACT', '1': 'ALL'}
_POLICY = {0x1: 'POLICY_REJECT_METERED_BACKGROUND', 0x4: 'POLICY_ALLOW_METERED_BACKGROUND'}
_NETWORK = ('networkTemplate', 'subscriberId', 'subscriberIdMatchRule', 'networkId', 'templateMetered', 'cycleStart',
            'cycleEnd', 'cyclePeriod', 'cycleDay', 'cycleTimezone', 'warningBytes', 'limitBytes', 'lastSnooze',
            'lastWarningSnooze', 'lastLimitSnooze', 'metered', 'inferred', 'networkTypes')
_KNOWN_TAGS = ('policy-list', 'network-policy', 'uid-policy', 'app-policy')
# NetworkPolicy.java: CYCLE_NONE, WARNING_DISABLED, LIMIT_DISABLED and SNOOZE_NEVER are -1.
_MINUS_ONE = {'cycleDay': 'CYCLE_NONE', 'warningBytes': 'WARNING_DISABLED', 'limitBytes': 'LIMIT_DISABLED',
              'lastSnooze': 'SNOOZE_NEVER', 'lastWarningSnooze': 'SNOOZE_NEVER', 'lastLimitSnooze': 'SNOOZE_NEVER'}


def xml_root(path, label, relative, multi_root=False):
    """The root element of plain XML or ABX; with multi_root a synthetic root wraps several top elements."""
    try:
        with open(path, 'rb') as handle:
            data = handle.read()
        if data[:4] == b'ABX\x00':
            return abxread(path, multi_root).getroot()
        text = data.decode('utf-8')
        if multi_root:
            text = '<root>' + re.sub(r'^\s*<\?xml[^>]*\?>', '', text) + '</root>'
        return ET.fromstring(text)
    except (ET.ParseError, OSError, ValueError, EOFError, IndexError, KeyError, NotImplementedError) as ex:
        logfunc(f'{label}: {relative} not read: {type(ex).__name__}')
    # abxread raises AbxDecodeError, a class defined inside the function, so it cannot be named here.
    except Exception as ex:  # pylint: disable=broad-except
        if type(ex).__name__ != 'AbxDecodeError':
            raise
        logfunc(f'{label}: {relative} not read: {type(ex).__name__}')
    return None


def _other(element, known):
    extra = {k: v for k, v in element.attrib.items() if k not in known}
    return json.dumps(extra, ensure_ascii=False) if extra else ''


def _named(value, names):
    return f'{value} ({names[value]})' if value in names else value


def policy_flags(value):
    """POLICY_* names of the bits of a policy number; unknown bits kept as unknown(0x..)."""
    try:
        number = int(value)
    except (TypeError, ValueError):
        return ''
    if number == 0:
        return 'POLICY_NONE'
    names = [name for bit, name in _POLICY.items() if number & bit]
    rest = number & ~sum(_POLICY)
    if rest:
        names.append(f'unknown(0x{rest & 0xFFFFFFFF:x})')
    return ', '.join(names)


def _split(context):
    policies, packages = [], []
    for file_found in unique_files(context):
        file_found = str(file_found)
        (packages if os.path.basename(file_found) == 'packages.xml' else policies).append(file_found)
    return policies, packages


def _uid_names(context, packages, label):
    for path in packages:
        root = xml_root(path, label, context.get_relative_path(path))
        if root is not None:
            names = map_uids(ET.ElementTree(root))
            shared = {e.get('userId') for e in root.findall('shared-user')}
            owned = {e.get('userId') for e in root.findall('package')}
            # map_uids names a shared uid by its shared-user, read after the packages
            source = {uid: 'shared-user' if str(uid) in shared else 'package' if str(uid) in owned
                      else 'netstats special uid' for uid in names}
            return {uid: (name, source[uid]) for uid, name in names.items()}, path
    logfunc(f'{label}: no readable packages.xml; uids are reported without a package')
    return {}, ''


def _policies(context, label, with_names=False):
    """[(path, top-level elements)] per readable netpolicy.xml, the uid names and the packages.xml they came from."""
    policies, packages = _split(context)
    out = []
    for path in policies:
        root = xml_root(path, label, context.get_relative_path(path), multi_root=True)
        if root is not None:
            out.append((path, list(root)))
    names, used = {}, ''
    if with_names and out:
        names, used = _uid_names(context, packages, label)
    return out, names, used


def _package(names, value):
    try:
        return names.get(int(value), ('', ''))
    except (TypeError, ValueError):
        return '', ''


def _minus_one(name, value):
    return f'{value} ({_MINUS_ONE[name]})' if value == '-1' and name in _MINUS_ONE else value


def _children(tops, tag, parent='policy-list'):
    for top in tops:
        if top.tag == tag:
            yield top
        if top.tag == parent:
            yield from (e for e in top if e.tag == tag)


@artifact_processor
def networkPolicySettings(context):
    data_headers = ('Element', 'Attribute', 'Value (as stored)')
    files, _, _ = _policies(context, 'Network Policy - Settings')
    data_list, sources = [], []

    def unknown(element, where, rows):
        place = f'{where}/{element.tag}' if where else element.tag
        if element.tag not in _KNOWN_TAGS:
            rows.extend((place, name, value) for name, value in element.attrib.items())
            if not element.attrib:
                rows.append((place, '', (element.text or '').strip()))
        for child in element:
            unknown(child, place, rows)

    for path, tops in files:
        rows = []
        for top in tops:
            if top.tag == 'policy-list':
                rows.extend(('policy-list', name, value) for name, value in top.attrib.items())
            unknown(top, '', rows)
        if rows:
            sources.append(path)
        data_list += rows
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def networkPolicyNetworks(context):
    data_headers = ('Network Template (as stored)', 'Template Name', 'Subscriber ID', 'Subscriber ID Match Rule',
                    'Network ID', 'Template Metered (as stored)', 'Cycle Start (as stored)', 'Cycle End (as stored)',
                    'Cycle Period', 'Cycle Day', 'Cycle Timezone', 'Warning Bytes', 'Limit Bytes', 'Last Snooze',
                    'Last Warning Snooze', 'Last Limit Snooze', 'Metered', 'Inferred', 'Network Types (as stored)',
                    'Other Attributes (as stored)')
    files, _, _ = _policies(context, 'Network Policy - Network Policies')
    data_list, sources = [], []
    for path, tops in files:
        rows = []
        for elem in _children(tops, 'network-policy'):
            get = elem.attrib.get
            template = get('networkTemplate', '')
            rows.append((template, _MATCH.get(template, ''), get('subscriberId', ''),
                         _named(get('subscriberIdMatchRule', ''), _SUB_RULE))
                        + tuple(_minus_one(name, get(name, '')) for name in _NETWORK[3:])
                        + (_other(elem, _NETWORK),))
        if rows:
            sources.append(path)
        data_list += rows
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def networkPolicyUids(context):
    data_headers = ('Element', 'UID / App ID', 'Package', 'Name Source', 'Policy (as stored)', 'Policy Flags',
                    'Other Attributes (as stored)')
    files, names, used = _policies(context, 'Network Policy - App Policies', with_names=True)
    data_list, sources = [], []
    for path, tops in files:
        rows = []
        for tag, attr in (('uid-policy', 'uid'), ('app-policy', 'appId')):
            for elem in _children(tops, tag):
                number, policy = elem.get(attr, ''), elem.get('policy', '')
                rows.append((tag, number) + _package(names, number)
                            + (policy, policy_flags(policy), _other(elem, (attr, 'policy'))))
        if rows:
            sources.append(path)
        data_list += rows
    if data_list and used:
        sources.append(used)
    return data_headers, data_list, '\n'.join(sources)
