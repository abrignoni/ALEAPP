__artifacts_v2__ = {
    "bunq_users": {
        "name": "bunq - Account Holders",
        "description": "Account holder profiles cached by the bunq banking app in accessible-users-cache",
        "author": "@G33KF, Claude",
        "creation_date": "2026-10-08",
        "last_update_date": "2026-12-03",
        "requirements": "none",
        "category": "Finance & Payments",
        "notes": "accessible-users-cache is a JSON list in which each item is a one-key object naming the user "
                 "type (such as UserPerson) around the profile. User Type is that wrapper key. Each other column "
                 "is the field of that name as stored, except Main Address and Postal Address, which join the street, house_number, postal_code, "
                 "city and country of address_main and address_postal, and Aliases, which joins the alias list "
                 "as type: value. Other Keys (as stored) holds every other key of the profile as JSON (a JSON decimal number is written as a number, a stored string staying quoted). An item that is not a one-key object around an object "
                 "is not read, and the number of such items is logged with the file. Created and Updated are the stored strings, kept as "
                 "text because their time zone is not established. The file is a cache of what the bunq server "
                 "returned to the app; when it was last refreshed is not recorded in it, and a profile in it is not "
                 "evidence of when the app was last used. The folder between files/ and the file name is matched by "
                 "a wildcard, so each row names its Source File. A file whose JSON cannot be decoded (nesting too deep "
                 "or a number outside the decimal range included) or is not a JSON list is logged and skipped. An item whose "
                 "other keys are nested too deeply to write keeps its row, with Other Keys (as stored) blank, and is "
                 "logged. Seen on a private sample.",
        "paths": ('*/com.bunq.android/files/*/accessible-users-cache',),
        "output_types": "standard",
        "artifact_icon": "user"
    },
    "bunq_accounts": {
        "name": "bunq - Monetary Accounts",
        "description": "Bank accounts, with IBAN and cached balance, kept by the bunq banking app in "
                       "monetary-account-cache",
        "author": "@G33KF, Claude",
        "creation_date": "2026-10-08",
        "last_update_date": "2026-12-03",
        "requirements": "none",
        "category": "Finance & Payments",
        "notes": "monetary-account-cache is a JSON list in which each item is a one-key object naming the account "
                 "type (such as MonetaryAccountBank) around the account. Account Type is that wrapper key and "
                 "Holder Name is display_name. IBAN is the first alias of type IBAN with a value; "
                 "Balance (cached), Daily Limit and Overdraft Limit join the value and currency of balance, "
                 "daily_limit and overdraft_limit; Aliases joins the alias list as type: value; every other "
                 "column is the field of that name as stored (a JSON decimal number is read as a decimal, every "
                 "digit kept, and written in Other Keys as a number, a stored string staying quoted), and Other Keys (as stored) holds every other key "
                 "of the account as JSON. An item that is not a one-key "
                 "object around an object is not read, and the number of such items is logged with the file. Balance is the cached balance value and currency as stored, which is what the server last "
                 "returned to the app and not a balance at any time the file records. Created and Updated are the "
                 "stored strings, kept as text because their time zone is not established. Transactions are not in "
                 "this cache and are not reported. The folder between files/ and the file name is matched by a "
                 "wildcard, so each row names its Source File. A file whose JSON cannot be decoded (nesting too "
                 "deep to decode, a number outside the decimal range, or a NaN, Infinity or -Infinity constant included) or is not a JSON list is logged and skipped. "
                 "An item whose other keys are nested too deeply to write keeps its row, with Other Keys (as stored) "
                 "blank, and is logged. Seen on a private sample.",
        "paths": ('*/com.bunq.android/files/*/monetary-account-cache',),
        "output_types": "standard",
        "artifact_icon": "credit-card"
    },
}

import json
from decimal import MAX_EMAX, MIN_ETINY, Decimal, DecimalException, InvalidOperation

from scripts.artifacts.storagePathViews import android_user, unique_files
from scripts.ilapfuncs import artifact_processor, logfunc


def _no_constant(name):
    """json.load hook: NaN, Infinity and -Infinity are not JSON, so the file is not read."""
    raise ValueError(name)


def _decimal(text):
    """json.load hook: a JSON decimal read as a Decimal, so no digit is lost to a binary float. A number whose
    exponent is outside the range the decimal module allows raises InvalidOperation on every Python version
    (newer releases may read it, or round it to Infinity, instead of failing), so the file is not read."""
    try:
        value = Decimal(text)
    except DecimalException:
        raise InvalidOperation() from None
    if not value.is_finite() or (value and not MIN_ETINY <= value.adjusted() <= MAX_EMAX):
        raise InvalidOperation()
    return value


def _items(context, name, sources):
    """(type, object, Android user, relative path) of each item of each cache file called name; a file is added to
    sources once it gave an item."""
    for file_found in unique_files(context):
        file_found = str(file_found)
        if file_found.replace('\\', '/').rsplit('/', 1)[-1] != name:
            continue
        relative = context.get_relative_path(file_found)
        try:
            with open(file_found, encoding='utf-8') as cache:
                items = json.load(cache, parse_float=_decimal, parse_constant=_no_constant)
        except (OSError, ValueError, RecursionError, InvalidOperation) as error:
            logfunc(f'bunq: {relative} not read: {type(error).__name__}')
            continue
        if not isinstance(items, list):
            logfunc(f'bunq: {relative} not read: not a JSON list')
            continue
        user = android_user(relative)
        skipped = 0
        for item in items:
            obj = next(iter(item.values())) if isinstance(item, dict) and len(item) == 1 else None
            if isinstance(obj, dict):
                if not sources or sources[-1] != file_found:
                    sources.append(file_found)
                yield next(iter(item)), obj, user, relative
            else:
                skipped += 1
        if skipped:
            logfunc(f'bunq: {relative}: {skipped} of {len(items)} items not read: not a one-key object '
                    'around an object')


def _alias_list(obj):
    alias = obj.get('alias')
    return alias if isinstance(alias, list) else []


def _aliases(obj):
    return '; '.join(f"{a.get('type', '')}: {a.get('value', '')}" for a in _alias_list(obj) if isinstance(a, dict))


def _address(addr):
    if not isinstance(addr, dict):
        return ''
    parts = (addr.get('street'), addr.get('house_number'), addr.get('postal_code'), addr.get('city'),
             addr.get('country'))
    return ' '.join(str(p) for p in parts if p is not None and p != '')  # a stored 0 is kept


def _other_keys(obj, reported, relative):
    """Every key of obj not shown in its own column, as JSON; blank, with a log line, when they are nested too
    deeply to write, so the row and the other items of its file are still reported."""
    rest = {key: value for key, value in obj.items() if key not in reported}
    try:
        return _json(rest) if rest else ''
    except RecursionError as error:
        logfunc(f'bunq: {relative}: an item\'s Other Keys not written: {type(error).__name__}')
        return ''


def _json(value):
    """JSON text of value with a Decimal written as a number token, so a stored 0.125 and a stored "0.125" differ."""
    if isinstance(value, Decimal):
        return str(value)
    if isinstance(value, dict):
        return '{' + ', '.join(f'{json.dumps(key, ensure_ascii=False)}: {_json(value[key])}'
                               for key in sorted(value)) + '}'
    if isinstance(value, list):
        return '[' + ', '.join(_json(item) for item in value) + ']'
    return json.dumps(value, ensure_ascii=False)


_USER_KEYS = ('created', 'updated', 'id', 'display_name', 'first_name', 'last_name', 'date_of_birth',
              'nationality', 'address_main', 'address_postal', 'alias', 'status')
_ACCOUNT_KEYS = ('created', 'updated', 'id', 'user_id', 'description', 'alias', 'balance', 'currency', 'status',
                 'display_name', 'daily_limit', 'overdraft_limit')


def _money(amount):
    return f"{amount.get('value', '')} {amount.get('currency', '')}".strip() if isinstance(amount, dict) else ''


@artifact_processor
def bunq_users(context):
    data_headers = ('Created (as stored)', 'Updated (as stored)', 'Android User', 'User ID', 'User Type',
                    'Display Name', 'First Name', 'Last Name', 'Date of Birth', 'Nationality', 'Main Address',
                    'Postal Address', 'Aliases', 'Status', 'Other Keys (as stored)', 'Source File')
    data_list, sources = [], []
    for kind, obj, user, relative in _items(context, 'accessible-users-cache', sources):
        data_list.append((obj.get('created', ''), obj.get('updated', ''), user, obj.get('id', ''), kind,
                          obj.get('display_name', ''), obj.get('first_name', ''), obj.get('last_name', ''),
                          obj.get('date_of_birth', ''), obj.get('nationality', ''),
                          _address(obj.get('address_main')), _address(obj.get('address_postal')), _aliases(obj),
                          obj.get('status', ''), _other_keys(obj, _USER_KEYS, relative), relative))
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def bunq_accounts(context):
    data_headers = ('Created (as stored)', 'Updated (as stored)', 'Android User', 'Account ID', 'User ID',
                    'Account Type', 'Description', 'IBAN', 'Balance (cached)', 'Currency', 'Status', 'Holder Name',
                    'Daily Limit', 'Overdraft Limit', 'Aliases', 'Other Keys (as stored)', 'Source File')
    data_list, sources = [], []
    for kind, obj, user, relative in _items(context, 'monetary-account-cache', sources):
        iban = next((a['value'] for a in _alias_list(obj)
                     if isinstance(a, dict) and a.get('type') == 'IBAN' and a.get('value')), '')
        data_list.append((obj.get('created', ''), obj.get('updated', ''), user, obj.get('id', ''),
                          obj.get('user_id', ''), kind, obj.get('description', ''), iban, _money(obj.get('balance')),
                          obj.get('currency', ''), obj.get('status', ''), obj.get('display_name', ''),
                          _money(obj.get('daily_limit')), _money(obj.get('overdraft_limit')), _aliases(obj),
                          _other_keys(obj, _ACCOUNT_KEYS, relative), relative))
    return data_headers, data_list, '\n'.join(sources)
