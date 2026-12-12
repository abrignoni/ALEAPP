__artifacts_v2__ = {
    "networkPolicySettings": {
        "name": "Network Policy - Settings",
        "description": "Background data settings, whitelist entries and subscription plan attributes in netpolicy.xml",
        "author": "@G33KF, Claude, @AlexisBrignoni, Codex",
        "creation_date": "2026-11-27",
        "last_update_date": "2026-12-12",
        "requirements": "none",
        "category": "Network & Connectivity",
        "notes": "Run on the seven public images in sample_data. Android 10 and 11 used plain XML and the "
                 "other five used Android binary XML (ABX). The policy-list attributes include version and "
                 "restrictBackground, the global background data switch. Settings also reports attributes of "
                 "subscription-plan and the restrict-background and revoked-restrict-background entries under "
                 "whitelist. The seven images had empty whitelists and no subscription plans. The unit test "
                 "covers populated entries. Element numbers subscription plans in file order from 1. Each "
                 "report adds Source File for multiple readable policy files. "
                 "See NetworkPolicyManagerService.java in AOSP android-12.0.0_r1.",
        "paths": ('*/system/netpolicy.xml',),
        "output_types": ["html", "tsv", "lava"],
        "artifact_icon": "settings",
        "sample_data": {
            "pixel3_a11": "Android 11 | 2 rows",
            "pixel3_a12": "Android 12 | 2 rows",
            "hickman_a13": "Android 13 | 2 rows",
            "userb2_a13": "Android 13 | 2 rows",
            "samsunga53_a14": "Android 14 | 2 rows",
            "pixel7a_a14": "Android 14 | 2 rows",
            "galaxys10_a10": "Android 10 | 2 rows",
        },
    },
    "networkPolicyNetworks": {
        "name": "Network Policy - Network Policies",
        "description": "The network-policy elements of netpolicy.xml: template, subscriber id, billing cycle, "
                       "warning and limit bytes, snooze times, metered and inferred",
        "author": "@G33KF, Claude, @AlexisBrignoni, Codex",
        "creation_date": "2026-11-27",
        "last_update_date": "2026-12-12",
        "requirements": "none",
        "category": "Network & Connectivity",
        "notes": "One row per network-policy element, attribute names from NetworkPolicyManagerService.java "
                 "(AOSP android-12.0.0_r1). Template Name reads Network Template as a MATCH_* constant of "
                 "NetworkTemplate.java (MOBILE 1, WIFI 4, ETHERNET 5, MOBILE_WILDCARD 6, WIFI_WILDCARD 7, "
                 "BLUETOOTH 8, PROXY 9, CARRIER 10), and Subscriber ID Match Rule names "
                 "SUBSCRIBER_ID_MATCH_RULE_EXACT 0 and _ALL 1; a number with no constant is kept as stored. "
                 "Cycle times are the stored text. The value -1 is labelled from NetworkPolicy.java, which "
                 "declares WARNING_DISABLED, LIMIT_DISABLED and SNOOZE_NEVER as -1. The snooze values keep "
                 "their stored units. Other Attributes includes older fields such as cycleDay, cycleTimezone "
                 "and lastSnooze.",
        "paths": ('*/system/netpolicy.xml',),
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
        "description": "Background data policies by Android user and UID, with package names from packages.xml",
        "author": "@G33KF, Claude, @AlexisBrignoni, Codex",
        "creation_date": "2026-11-27",
        "last_update_date": "2026-12-11",
        "requirements": "none",
        "category": "Network & Connectivity",
        "notes": "One row per uid-policy in netpolicy.xml. Android User is the UID divided by 100000, rounded "
                 "down. Package comes from packages.xml in the same directory. As in netstats, the lookup "
                 "uses the UID first and then the app ID for a secondary user. A shared UID gets its shared "
                 "user name. An unmatched UID keeps the package blank. A name alone cannot establish that "
                 "the app ran for that user. NetworkPolicyManager.java (AOSP android-12.0.0_r1) defines "
                 "POLICY_NONE (0), POLICY_REJECT_METERED_BACKGROUND (1) and POLICY_ALLOW_METERED_BACKGROUND (4). "
                 "Unknown bits keep their hex value. A missing row establishes neither a default policy nor app "
                 "use. Check the whitelist entries in Network Policy - Settings too. The netpolicy service dump "
                 "in a bug report provides a separate comparison in bugreportNetwork.",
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

from scripts.artifacts.netstats import PER_USER_RANGE, map_uids, package_for_uid
from scripts.artifacts.storagePathViews import unique_files
from scripts.ilapfuncs import abxread, artifact_processor, logfunc

_MATCH = {'1': 'MOBILE', '4': 'WIFI', '5': 'ETHERNET', '6': 'MOBILE_WILDCARD', '7': 'WIFI_WILDCARD',
          '8': 'BLUETOOTH', '9': 'PROXY', '10': 'CARRIER'}
_SUB_RULE = {'0': 'EXACT', '1': 'ALL'}
_POLICY = {0x1: 'POLICY_REJECT_METERED_BACKGROUND', 0x4: 'POLICY_ALLOW_METERED_BACKGROUND'}
_NETWORK = ('networkTemplate', 'subscriberId', 'subscriberIdMatchRule', 'networkId', 'templateMetered', 'cycleStart',
            'cycleEnd', 'cyclePeriod', 'warningBytes', 'limitBytes',
            'lastWarningSnooze', 'lastLimitSnooze', 'metered', 'inferred', 'networkTypes')
_MINUS_ONE = {'warningBytes': 'WARNING_DISABLED', 'limitBytes': 'LIMIT_DISABLED',
              'lastWarningSnooze': 'SNOOZE_NEVER', 'lastLimitSnooze': 'SNOOZE_NEVER'}


def xml_root(path, label, relative, multi_root=False):
    """The root element of plain XML or ABX; with multi_root a synthetic root wraps several top elements."""
    try:
        with open(path, 'rb') as handle:
            data = handle.read()
        if data[:4] == b'ABX\x00':
            return abxread(path, multi_root).getroot()
        text = data.decode('utf-8-sig')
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


def _policies(context, label):
    """Read each policy file and retain the registry path by system directory."""
    files, registries = [], {}
    for file_found in unique_files(context):
        path = str(file_found)
        name = os.path.basename(path).casefold()
        if name == 'packages.xml':
            registries[os.path.dirname(path)] = path
        elif name == 'netpolicy.xml':
            root = xml_root(path, label, context.get_relative_path(path), multi_root=True)
            if root is not None:
                files.append((path, list(root)))
    return files, registries


def _uid_names(context, path, label):
    relative = context.get_relative_path(path)
    root = xml_root(path, label, relative)
    if root is None:
        return {}
    try:
        names = map_uids(ET.ElementTree(root))
    except (TypeError, ValueError) as ex:
        logfunc(f'{label}: {relative} not read: {type(ex).__name__}')
        return {}
    shared = {e.get('userId') for e in root.findall('shared-user')}
    # map_uids reads shared users last, so a shared UID takes the shared name.
    return {uid: (name, 'netstats special uid' if uid < 0 else 'shared-user' if str(uid) in shared else 'package')
            for uid, name in names.items()}


def _package(names, value):
    try:
        uid = int(value)
    except (TypeError, ValueError):
        return '', '', ''
    user = str(uid // PER_USER_RANGE) if uid >= 0 else ''
    return (user,) + (package_for_uid(uid, names) or ('', ''))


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
    files, _ = _policies(context, 'Network Policy - Settings')
    data_list, sources = [], []
    if len(files) > 1:
        data_headers += ('Source File',)
    for path, tops in files:
        sources.append(path)
        source = (context.get_relative_path(path),) if len(files) > 1 else ()
        plan = 0
        for top in tops:
            if top.tag == 'policy-list':
                data_list.extend((top.tag, name, value) + source for name, value in top.attrib.items())
            if top.tag == 'whitelist':
                for elem in top:
                    if elem.tag in ('restrict-background', 'revoked-restrict-background'):
                        place = f'whitelist/{elem.tag}'
                        data_list.extend((place, name, value) + source for name, value in elem.attrib.items())
            for elem in _children([top], 'subscription-plan'):
                plan += 1
                prefix = 'policy-list/' if top.tag == 'policy-list' else ''
                place = f'{prefix}subscription-plan[{plan}]'
                data_list.extend((place, name, value) + source for name, value in elem.attrib.items())
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def networkPolicyNetworks(context):
    data_headers = ('Cycle Start (as stored)', 'Cycle End (as stored)', 'Network Template (as stored)',
                    'Template Name', 'Subscriber ID', 'Subscriber ID Match Rule', 'Network ID',
                    'Template Metered (as stored)', 'Cycle Period', 'Warning Bytes', 'Limit Bytes',
                    'Last Warning Snooze', 'Last Limit Snooze', 'Metered', 'Inferred', 'Network Types (as stored)',
                    'Other Attributes (as stored)')
    files, _ = _policies(context, 'Network Policy - Network Policies')
    data_list, sources = [], []
    if len(files) > 1:
        data_headers += ('Source File',)
    for path, tops in files:
        sources.append(path)
        source = (context.get_relative_path(path),) if len(files) > 1 else ()
        for elem in _children(tops, 'network-policy'):
            get = elem.attrib.get
            template = get('networkTemplate', '')
            data_list.append((get('cycleStart', ''), get('cycleEnd', ''), template, _MATCH.get(template, ''),
                              get('subscriberId', ''), _named(get('subscriberIdMatchRule', ''), _SUB_RULE),
                              get('networkId', ''), get('templateMetered', ''))
                             + tuple(_minus_one(name, get(name, '')) for name in _NETWORK[7:])
                             + (_other(elem, _NETWORK),) + source)
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def networkPolicyUids(context):
    data_headers = ('UID', 'Android User', 'Package', 'Name Source', 'Policy (as stored)', 'Policy Flags',
                    'Other Attributes (as stored)')
    label = 'Network Policy - App Policies'
    files, registries = _policies(context, label)
    data_list, sources = [], []
    if len(files) > 1:
        data_headers += ('Source File',)
    for path, tops in files:
        sources.append(path)
        relative = context.get_relative_path(path)
        source = (relative,) if len(files) > 1 else ()
        registry = registries.get(os.path.dirname(path))
        names = _uid_names(context, registry, label) if registry else {}
        if names:
            sources.append(registry)
        else:
            logfunc(f'{label}: {relative} has no readable packages.xml. UIDs keep a blank package.')
        for elem in _children(tops, 'uid-policy'):
            number, policy = elem.get('uid', ''), elem.get('policy', '')
            data_list.append((number,) + _package(names, number)
                             + (policy, policy_flags(policy), _other(elem, ('uid', 'policy'))) + source)
    return data_headers, data_list, '\n'.join(sources)
