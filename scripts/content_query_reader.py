"""Reader for the text that ``adb shell content query --uri <uri>`` prints.

On a device without root, the records of the platform providers (SMS, MMS, call log,
contacts, calendar, MediaStore) can be read through the ``content`` shell command. Some
extraction tools keep that output as one text file per URI. This module reads one such
file, says what it holds (rows, ``No result found.``, a provider error, an empty file or
text it does not recognise) and splits the rows into columns. It never writes anything
and does not judge what it reads.

Layout of the text, as the ``content`` command prints it (AOSP
``cmds/content/src/com/android/commands/content/Content.java``)::

    Row: 0 _id=12, address=+15550100001, body=See you at 8, date=1767225600000
    Row: 1 _id=13, address=+15550100002, body=First line
    second line, date=1767229200000

* Every row is one ``println`` of ``Row: <n> `` and the ``name=value`` pairs joined with
  ``, ``. Nothing is quoted or escaped, so a value that holds a line break runs over
  several lines, and a value can hold the text ``, name=``.
* A NULL value prints as the text ``NULL``, a BLOB as the text ``BLOB`` (the bytes are not
  printed) and an empty string as nothing.
* Every row of one dump prints the same columns in the same order, because they are the
  columns of one cursor.
* ``No result found.`` is printed on stdout when the provider returns no cursor or an
  empty one.
* ``Error while accessing provider:<authority>`` and the Java stack trace of the exception
  are printed on stderr. Whether they reach the file depends on how the extraction tool
  captured stderr.

Parsing:

1. Lines are split on ``\\n``, and one carriage return at the end of each line is dropped,
   so a file saved with CRLF line endings reads like one saved with LF.
2. A line opens a row when it is ``Row: <n> <first column>=`` with ``n`` the next row number
   in sequence (0, 1, 2, ...) and the first column the one the first ``Row: 0`` line names
   (the one most such lines start with when there is no ``Row: 0`` line). When ``Row: 0``
   lines name different first columns (a line before the rows, or a value quoting rows),
   the earliest is kept when a ``Row: 1`` line with the same first column follows it. Only
   when it does not, up to four are tried (the earliest, then those that form such a
   sequence, then the rest, in order) and the reading kept has the fewest
   rows that cannot be split, then the least text before its first row, then the earliest
   ``Row: 0``. Every
   other line belongs to the value before it. A value line that is itself exactly
   ``Row: <next number> <first column>=...`` cannot be told apart from a new row.
3. The column list of the dump is the most common ordered list of names found in the rows
   by a plain split at ``, <name>=``. Each row is then split by walking that list: the
   value of a column runs to the first ``, <next column>=``. A value that holds
   ``, <name>=`` for a name of the dump's own column list is flagged on its row, since the
   split there may be off. When that list names a column more than once, which a value
   holding ``, <name>=`` in every row of the dump (or in its only row) also produces, the
   rows are not split and each keeps its text.
4. 'Error while accessing provider:' and an exception line inside the last row are read
   as an error printed after it only when the row without them still holds the column
   list; when the whole row holds it too, the row says the boundary is ambiguous.
"""
import collections
import json
import os
import re
from datetime import datetime, timedelta, timezone

ROW = re.compile(r'Row: (\d+) (.*)\Z', re.S)
FIRST_NAME = re.compile(r'([^\s=,]+)=')
NAME_IN_ROW = re.compile(r'(?:\A|, )([^\s=,]+)=')
# The separator alone (', <name>='), so a value that starts with a plain 'name=' is not flagged.
DELIMITER = re.compile(r', ([^\s=,]+)=')
ERROR_LINE = 'Error while accessing provider:'
NO_RESULT_LINE = 'No result found.'
EXCEPTION_LINE = re.compile(r'(?:Caused by: )?([A-Za-z_$][\w$]*(?:\.[A-Za-z_$][\w$]*)+)(?::\s?(.*))?\Z')
SECURITY_EXCEPTION = 'java.lang.SecurityException'
DETAIL_CHARS = 400
CACHE_SIZE = 8
# 'Row: 0' readings tried when several 'Row: 0' lines name different first columns.
MAX_READINGS = 4
# Distinct names indexed at first when finding the 'Row: 0' names that form a sequence.
SEQUENCE_INDEX_CAP = 256
EPOCH = datetime(1970, 1, 1, tzinfo=timezone.utc)

# What a file holds, as reported by the Content Query Files artifact.
ROWS = 'rows'
NO_RESULT = 'No result found.'
ACCESS_DENIED = 'access denied (SecurityException)'
PROVIDER_ERROR = 'provider error'
EMPTY_FILE = 'empty file'
UNRECOGNISED = 'text not recognised'
NO_FILE = 'no file'
UNREADABLE = 'file not readable'

# Notes on a row, shown in its Parse Note column.
NOTE_AMBIGUOUS = 'a value holds ", {name}=", the name of a column of this dump; the split at that point may be off'
NOTE_NOT_SPLIT = 'the row does not hold the columns of this dump in order; values not split. Row text: {text}'
NOTE_REPEATED = ('the column list of this dump names {names} more than once, which a value holding ", <name>=" '
                 'can also cause; values not split. Row text: {text}')
NOTE_ERROR_OR_VALUE = ('the provider error text after this row was read as an error; it could also be the end of '
                       'the last value, which would then be longer')

Record = collections.namedtuple('Record', 'number line pairs note')
Dump = collections.namedtuple('Dump', 'status detail columns records warnings')


class Values:
    """The values of one row, by column name. A column printed twice keeps its first value."""

    def __init__(self, record):
        self.record = record
        self._first = {}
        for name, value in record.pairs:
            self._first.setdefault(name, value)

    def __getitem__(self, name):
        return self._first.get(name, '')

    def has(self, name):
        return name in self._first


def _lines(text):
    if text.startswith('﻿'):
        text = text[1:]
    lines = text.split('\n')
    if lines and lines[-1] == '':
        lines.pop()
    return [line[:-1] if line.endswith('\r') else line for line in lines]


def _cut(text, size=DETAIL_CHARS):
    text = ' '.join(text.split())
    return text if len(text) <= size else text[:size] + '...'


def _error(lines, start):
    """Status and detail of an error text whose first line is lines[start]."""
    authority = lines[start][len(ERROR_LINE):].strip()
    for line in lines[start + 1:]:
        if not line.strip():
            continue
        match = EXCEPTION_LINE.match(line.strip())
        if match:
            name, message = match.group(1), (match.group(2) or '').strip()
            status = ACCESS_DENIED if name == SECURITY_EXCEPTION else PROVIDER_ERROR
            detail = f'provider {authority}: {name}' + (f': {message}' if message else '')
            return status, _cut(detail)
        break
    return PROVIDER_ERROR, _cut(f'provider {authority}: no exception line after the error line')


def _classify_without_rows(lines):
    """Status and detail of a text that holds no row."""
    if not any(line.strip() for line in lines):
        return EMPTY_FILE, ''
    for index, line in enumerate(lines):
        if line.startswith(ERROR_LINE):
            return _error(lines, index)
    if any(line.strip() == NO_RESULT_LINE for line in lines):
        return NO_RESULT, ''
    first = next(line for line in lines if line.strip())
    return UNRECOGNISED, _cut(first)


def _candidates(lines):
    """(index, number, rest) of every line shaped like 'Row: <n> ...'."""
    candidates = []
    for index, line in enumerate(lines):
        match = ROW.match(line)
        if match:
            candidates.append((index, int(match.group(1)), match.group(2)))
    return candidates


def _sequence_test(candidates):
    """A test ``(name, index)``: whether the 'Row: 0' line ``index``, the first that names
    ``name``, has a later 'Row: 1' line with the same first column.

    It indexes the side with fewer distinct names, so its memory grows with the smaller of the
    'Row: 0' and 'Row: 1' name counts: the last 'Row: 1' line of each name, or the first
    'Row: 0' line of each name. Which side that is is not known in advance, so each side is
    tried in turn with a cap on its distinct names, SEQUENCE_INDEX_CAP at first and four
    times larger on each round, until one fits. Each side keeps its partial index and
    resumes at the candidate where it stopped, so each reads the candidates at most once.

    Cost, with D0 the distinct 'Row: 0' names: time linear in the number of candidates (each
    side reads every candidate once, plus one more read of the candidate it stopped at per
    round); memory of at most 2 * D0 + max(SEQUENCE_INDEX_CAP, 4 * D0) names in all. The
    'Row: 0' side holds at most D0 names in ``first`` and as many in ``in_sequence``, which
    only takes names already in ``first``. The 'Row: 1' side holds at most the current cap,
    and the last round's cap is SEQUENCE_INDEX_CAP or under four times the smaller name
    count, since both sides went past the cap of the round before."""
    row_one, row_zero = _LastRowOne(candidates), _RowZeroInSequence(candidates)
    cap = SEQUENCE_INDEX_CAP
    while True:
        if row_one.scan(cap):
            last_row_one = row_one.last
            return lambda name, index: last_row_one.get(name, index) > index
        if row_zero.scan(cap):
            in_sequence = row_zero.in_sequence
            return lambda name, _index: name in in_sequence
        cap *= 4


def _resumed(stopped_at, rows):
    """The candidate a scan stopped at, if any, then the rest of ``rows``."""
    if stopped_at is not None:
        yield stopped_at
    yield from rows


class _LastRowOne:
    """{name: index of its last 'Row: 1' line} over ``candidates``, built up to a cap on names."""

    def __init__(self, candidates):
        self.rows, self.stopped_at, self.last = iter(candidates), None, {}

    def scan(self, cap):
        """Read on from the candidate where the last scan stopped; False when a name past
        ``cap`` is reached."""
        last = self.last
        rows = _resumed(self.stopped_at, self.rows)
        for row in rows:
            index, number, rest = row
            match = FIRST_NAME.match(rest) if number == 1 else None
            if match:
                name = match.group(1)
                if name not in last and len(last) == cap:
                    self.stopped_at = row
                    return False
                last[name] = index
        return True


class _RowZeroInSequence:
    """The 'Row: 0' names of ``candidates`` with a 'Row: 1' line after their first 'Row: 0'
    line, built up to a cap on 'Row: 0' names."""

    def __init__(self, candidates):
        self.rows, self.stopped_at, self.first, self.in_sequence = iter(candidates), None, {}, set()

    def scan(self, cap):
        """Read on from the candidate where the last scan stopped; False when a name past
        ``cap`` is reached."""
        first, in_sequence = self.first, self.in_sequence
        rows = _resumed(self.stopped_at, self.rows)
        for row in rows:
            index, number, rest = row
            match = FIRST_NAME.match(rest) if number in (0, 1) else None
            if not match:
                continue
            name = match.group(1)
            if number == 1:
                if first.get(name, index) < index:
                    in_sequence.add(name)
            elif name not in first:
                if len(first) == cap:
                    self.stopped_at = row
                    return False
                first[name] = index
        return True


def _row_zero_names(candidates):
    """The first-column names of the 'Row: 0' lines among ``candidates``, in order, each once, at
    most MAX_READINGS: no more are ever tried. When there are more, the earliest is kept, then the
    names that form a sequence (a later 'Row: 1' line with the same first column), then the rest,
    so leading lines cannot crowd out the name of the real rows.

    Only those choices are kept while the lines are scanned, not every distinct name. When the
    'Row: 0' names fit in the shortlist they are returned without looking at the 'Row: 1'
    lines. Otherwise which names form a sequence is found first (see _sequence_test), then the
    'Row: 0' lines are read in order. A name left out at its first 'Row: 0' line stays out:
    its list was full, and a later line of a sequence name past its last 'Row: 1' line could
    only make it a fallback, which is not used when the sequence names fill the shortlist.

    Cost: time linear in the number of candidates; memory bounded by the distinct 'Row: 0'
    names (see _sequence_test), whatever the 'Row: 1' lines hold."""
    names = []
    for _index, number, rest in candidates:
        name = FIRST_NAME.match(rest) if number == 0 else None
        if name and name.group(1) not in names:
            names.append(name.group(1))
            if len(names) > MAX_READINGS:
                break
    else:
        return names
    forms_sequence = _sequence_test(candidates)
    earliest, in_sequence, others, placed = None, [], [], set()
    for index, number, rest in candidates:
        name = FIRST_NAME.match(rest) if number == 0 else None
        if not name:
            continue
        name = name.group(1)
        if earliest is None:
            earliest = (index, name)
            placed.add(name)
            continue
        if name in placed:
            continue
        if forms_sequence(name, index):
            if len(in_sequence) < MAX_READINGS - 1:
                in_sequence.append((index, name))
                placed.add(name)
        elif len(others) < MAX_READINGS - 1:
            others.append((index, name))
            placed.add(name)
    if earliest is None:
        return []
    kept = [earliest] + (in_sequence + others)[:MAX_READINGS - 1]
    return [name for _index, name in sorted(kept)]


def _row_starts(candidates, first=None):
    """Indexes of the lines that open a row (see the module docstring, step 2), from the
    ``candidates`` of the text, with ``first`` ('<name>=') as the first column when it is given."""
    if not candidates:
        return []
    # Without ``first``, the first column is the one the first 'Row: 0' line names: row 0 is
    # printed before any value, so a line inside a value cannot come first. A vote over every
    # candidate is kept only for a text with no 'Row: 0' line.
    if first is None:
        names = _row_zero_names(candidates)
        first = names[0] + '=' if names else None
    if first is None:
        first_names = collections.Counter()
        for _index, _number, rest in candidates:
            name = FIRST_NAME.match(rest)
            if name:
                first_names[name.group(1)] += 1
        if not first_names:
            return []
        first = first_names.most_common(1)[0][0] + '='
    starts, expected = [], 0
    for index, number, rest in candidates:
        if number == expected and rest.startswith(first):
            starts.append(index)
            expected += 1
    return starts


def _split(text, columns):
    """The (name, value) pairs of one row text, walking the column list; None if it does not fit."""
    if not text.startswith(columns[0] + '='):
        return None
    position = len(columns[0]) + 1
    pairs = []
    for index, name in enumerate(columns):
        if index + 1 < len(columns):
            separator = ', ' + columns[index + 1] + '='
            end = text.find(separator, position)
            if end < 0:
                return None
            pairs.append((name, text[position:end]))
            position = end + len(separator)
        else:
            pairs.append((name, text[position:]))
    return pairs


def _ambiguous(pairs, names):
    """The first column name of the dump that a value holds as ', <name>=', at any offset, or None."""
    for _name, value in pairs:
        if ', ' not in value:
            continue
        for match in DELIMITER.finditer(value):
            if match.group(1) in names:
                return match.group(1)
    return None


def parse_text(text):
    """Reads the text of one content query output and returns a Dump."""
    lines = _lines(text)
    # The row-like lines are found once and shared by the steps below.
    candidates = _candidates(lines)
    names = _row_zero_names(candidates)
    if len(names) < 2:
        starts = _row_starts(candidates, names[0] + '=' if names else None)
        del candidates  # not needed while the rows are split
        return _parse_lines(lines, starts)
    # The earliest 'Row: 0' line is row 0 when a 'Row: 1' line with the same first column
    # follows it: then the text holds at least two rows that way, and a sequence quoted later
    # inside a value cannot replace them.
    starts = _row_starts(candidates, names[0] + '=')
    if len(starts) > 1:
        del candidates
        return _parse_lines(lines, starts)
    # Several 'Row: 0' lines name different first columns: a line before the rows, or a value
    # that quotes rows, looks like row 0 too. Each reading is tried, and the one kept has the
    # fewest rows that cannot be split, then the least text left before its first row; on a
    # tie, the earliest 'Row: 0' line.
    # Each reading parses the whole text; _row_zero_names keeps at most MAX_READINGS names.
    # Only the best reading so far is kept, so at most two parsed dumps are alive at once.
    best_score, best_dump = None, None
    for order, name in enumerate(names):
        starts = _row_starts(candidates, name + '=')
        dump = _parse_lines(lines, starts)
        unsplit = sum(1 for record in dump.records if not record.pairs) if dump.records else len(lines)
        before = sum(1 for line in lines[:starts[0]] if line.strip()) if starts else len(lines)
        score = (unsplit, before, order)
        if best_score is None or score < best_score:
            best_score, best_dump = score, dump
        del dump
    return best_dump


def _parse_lines(lines, starts):
    """The Dump of a text split into lines, with ``starts`` the indexes of the lines that open a row."""
    warnings = []
    if not starts:
        status, detail = _classify_without_rows(lines)
        return Dump(status, detail, (), [], warnings)
    if any(line.strip() for line in lines[:starts[0]]):
        warnings.append(f'{starts[0]} line(s) of text before the first row, not read: '
                        + _cut(' '.join(lines[:starts[0]]), 200))

    bounds = list(zip(starts, starts[1:] + [len(lines)]))
    status, detail = ROWS, ''
    last_start, last_end = bounds[-1]
    error_at = None
    for index in range(last_start + 1, last_end):
        if lines[index].startswith(ERROR_LINE):
            following = [line for line in lines[index + 1:last_end] if line.strip()]
            if following and EXCEPTION_LINE.match(following[0].strip()):
                error_at = index
                break

    def row_text(start, end):
        first = ROW.match(lines[start])
        return '\n'.join([first.group(2)] + lines[start + 1:end])

    texts = [(int(ROW.match(lines[start]).group(1)), start + 1, row_text(start, end)) for start, end in bounds]
    columns = _columns(texts)

    last_note = ''
    if error_at is not None:
        # The error text may follow the last row, or be part of its last value. It is read as an
        # error only when the row without it still holds the dump's columns in order.
        cut_text = row_text(last_start, error_at)
        cut_fits = _split(cut_text, columns) is not None
        whole_fits = _split(texts[-1][2], columns) is not None
        if cut_fits:
            error_status, error_detail = _error(lines, error_at)
            detail = f'then {error_status}: {error_detail}'
            warnings.append('the text ends with a provider error after the last row; '
                            'the rows printed before it are read')
            texts[-1] = (texts[-1][0], texts[-1][1], cut_text)
            if whole_fits:
                last_note = NOTE_ERROR_OR_VALUE
                warnings.append('the provider error text after the last row could also be part of its last value')
        else:
            warnings.append('a provider error line inside the last row is kept as part of its values, since the row '
                            'without it does not hold the columns of this dump')

    repeated = sorted(name for name, count in collections.Counter(columns).items() if count > 1)
    names = set(columns)
    records = []
    for number, line, text in texts:
        if repeated:
            records.append(Record(number, line, [], NOTE_REPEATED.format(names=', '.join(repeated), text=text)))
            continue
        pairs = _split(text, columns)
        if pairs is None:
            records.append(Record(number, line, [], NOTE_NOT_SPLIT.format(text=text)))
            continue
        name = _ambiguous(pairs, names)
        notes = [NOTE_AMBIGUOUS.format(name=name)] if name else []
        if last_note and number == texts[-1][0] and line == texts[-1][1]:
            notes.append(last_note)
        records.append(Record(number, line, pairs, '; '.join(notes)))
    if repeated:
        warnings.append(f'the column list of this dump names {", ".join(repeated)} more than once, which a value '
                        f'holding ", <name>=" can also cause; rows are not split')
    else:
        unsplit = sum(1 for record in records if not record.pairs)
        if unsplit:
            warnings.append(f'{unsplit} row(s) do not hold the columns of this dump in order and are not split')
    return Dump(status, detail, columns, records, warnings)


def _columns(texts):
    """The column list of a dump: the most common ordered list of names in its rows (step 3)."""
    orders = collections.Counter()
    for _number, _line, text in texts:
        orders[tuple(match.group(1) for match in NAME_IN_ROW.finditer(text))] += 1
    top = max(orders.values())
    return min((order for order, count in orders.items() if count == top), key=len)


def decode(data):
    """Text of the file bytes, and a warning when they are not all UTF-8."""
    try:
        return data.decode('utf-8'), None
    except UnicodeDecodeError:
        return data.decode('utf-8', errors='replace'), 'bytes that are not UTF-8 are shown as U+FFFD'


def _read(path):
    with open(path, 'rb') as handle:
        data = handle.read()
    text, warning = decode(data)
    dump = parse_text(text)
    if warning:
        dump.warnings.append(warning)
    return dump


# Dumps read in the current processing run, by path. The run is the object the caller passes (the
# run's seeker): it is held here and compared by identity, so a new run, which has a new seeker,
# starts with an empty cache and reads its own staged files, even at the same path.
_CACHE = collections.OrderedDict()
_CACHE_RUN = [None]


def clear_cache():
    """Forget the dumps read so far."""
    _CACHE.clear()
    _CACHE_RUN[0] = None


def read_file(path, run=None):
    """Reads one content query output file and returns a Dump.

    With ``run`` (an object that stands for one processing run, such as its seeker) the dump is kept
    for the other artifacts of the same run, so each file is read once per run; a call with another
    ``run`` clears what was kept. Without it the file is read every time."""
    if run is None:
        return _read(path)
    if _CACHE_RUN[0] is not run:
        clear_cache()
        _CACHE_RUN[0] = run
    key = os.path.abspath(path)
    dump = _CACHE.get(key)
    if dump is None:
        dump = _read(path)
        _CACHE[key] = dump
        while len(_CACHE) > CACHE_SIZE:
            _CACHE.popitem(last=False)
    else:
        _CACHE.move_to_end(key)
    return dump


def epoch_to_utc(text, unit):
    """(datetime or '', note) for a printed integer time in 'ms' or 's'. NULL, empty and 0 give ''."""
    value = text.strip()
    if value in ('', 'NULL', '0'):
        return '', ''
    sign = value[1:] if value.startswith('-') else value
    if not (sign.isascii() and sign.isdigit()):
        return '', f'time value {_cut(value, 40)} is not an integer'
    try:
        # int() raises ValueError past Python's integer string conversion limit (4,300 digits by default).
        number = int(value)
        delta = timedelta(milliseconds=number) if unit == 'ms' else timedelta(seconds=number)
        return EPOCH + delta, ''
    except (OverflowError, ValueError):
        return '', f'time value {_cut(value, 40)} ({len(sign)} digits) is out of range'


# ------------------------------------------------------------------------------------------
# Layouts: where an extraction tool keeps the output of each URI.
# ------------------------------------------------------------------------------------------
# android_triage (RealityNet/android_triage, android_triage.sh, content_provider function):
# <ANDROID_ID>/<YYYYMMDD_HH_MM_SS>_contentprovider/<name>.txt, stdout only (a shell redirect).
# Next to the outputs it keeps its own log (<folder name>.txt) and the dumpsys of the
# providers (content_providers_list.txt), which are not content query output.
# ALEX (prosch88/ALEX, alex.py, query_content; URIs from ressources/content_provider.json):
# content_provider_<serial>/<key>/<key>.txt for content://<key>, and <key>_<sub>.txt for
# content://<key>/<sub> with each '/' of <sub> written as '_'. Up to commit 8f27e7a no file
# is written when the output holds any of: Error while accessing provider, Unsupported
# argument, No result found, command not found. From ed3d41eb the file is written whenever
# the output holds a row.
# ALEX's PRFS zip (from ed3d41eb, when the extraction is written to a zip): the same
# <key>/<name>.txt under extra/content_provider/, written for every URI it queries, also when
# the output is empty or an error, with <name>.status.json beside it: {"uri": "content://...",
# "status": "rows" | "empty" | "error"}. ALEX sets the status with its own row parser
# (content_to_json): rows when it finds a row, empty when the output is blank or exactly
# 'No result found.', and error otherwise. With JSON output on it also writes <name>.json,
# which is not read here.
TRIAGE = 'android_triage'
ALEX = 'ALEX'
ALEX_PRFS = 'ALEX PRFS zip'
TRIAGE_FOLDER = re.compile(r'\d{8}_\d{2}_\d{2}_\d{2}_contentprovider\Z')
TRIAGE_OWN_FILES = ('content_providers_list.txt',)
ALEX_FOLDER_PREFIX = 'content_provider_'
ALEX_PRFS_FOLDER = ('extra', 'content_provider')
STATUS_SUFFIX = '.status.json'
STATUS_FILE_LIMIT = 1 << 20  # bytes; ALEX writes a status file of a few dozen bytes
# What ALEX's status says, as the reader's statuses it stands for.
TOOL_STATUSES = {
    'rows': (ROWS,),
    'empty': (NO_RESULT, EMPTY_FILE),
    'error': (ACCESS_DENIED, PROVIDER_ERROR, UNRECOGNISED),
}

Uri = collections.namedtuple('Uri', 'key uri triage alex')
URIS = (
    Uri('sms', 'content://sms', None, 'sms/sms.txt'),
    Uri('mms', 'content://mms', None, 'mms/mms.txt'),
    Uri('mms_part', 'content://mms/part', None, 'mms/mms_part.txt'),
    Uri('mms_addr', 'content://mms/addr', None, 'mms/mms_addr.txt'),
    Uri('call_log', 'content://call_log/calls', None, 'call_log/call_log_calls.txt'),
    Uri('contacts', 'content://com.android.contacts/contacts', 'contacts_contacts.txt',
        'com.android.contacts/com.android.contacts_contacts.txt'),
    Uri('contact_phones', 'content://com.android.contacts/data/phones', 'contacts_data_phones.txt',
        'com.android.contacts/com.android.contacts_data_phones.txt'),
    Uri('calendar_events', 'content://com.android.calendar/events', 'calendar_events.txt', None),
    Uri('calendar_event_entities', 'content://com.android.calendar/event_entities', 'calendar_event_entities.txt',
        'com.android.calendar/com.android.calendar_event_entities.txt'),
    Uri('calendars', 'content://com.android.calendar/calendars', 'calendar_calendars.txt',
        'com.android.calendar/com.android.calendar_calendars.txt'),
    Uri('media_files', 'content://media/external/file', 'media_external_file.txt', 'media/media_external_file.txt'),
)
URI_BY_KEY = {uri.key: uri for uri in URIS}


def _parts(path):
    return [part for part in re.split(r'[\\/]', str(path)) if part]


def _alex_name(parts):
    """True when the last two parts are <key>/<key>.txt or <key>/<key>_<sub>.txt."""
    name, parent = parts[-1], parts[-2]
    return name == parent + '.txt' or name.startswith(parent + '_')


def layout_of(path):
    """(layout, folder) for a content query output file of a known layout, else None.

    The folder is the layout's output folder (the *_contentprovider folder of android_triage,
    the content_provider_<serial> folder of ALEX, or the extra/content_provider folder of an
    ALEX PRFS zip), as a path of the same spelling."""
    parts = _parts(path)
    if len(parts) < 2 or not parts[-1].endswith('.txt'):
        return None
    name, parent = parts[-1], parts[-2]
    if TRIAGE_FOLDER.match(parent):
        if name in TRIAGE_OWN_FILES or name == parent + '.txt':
            return None
        return TRIAGE, os.path.dirname(str(path))
    if len(parts) >= 4 and tuple(parts[-4:-2]) == ALEX_PRFS_FOLDER and _alex_name(parts):
        return ALEX_PRFS, os.path.dirname(os.path.dirname(str(path)))
    if len(parts) >= 3 and parts[-3].startswith(ALEX_FOLDER_PREFIX) and _alex_name(parts):
        return ALEX, os.path.dirname(os.path.dirname(str(path)))
    return None


def status_file_of(path):
    """(layout, folder, path of the .txt it describes) for a .status.json of an ALEX PRFS zip, else None."""
    text = str(path)
    if not text.endswith(STATUS_SUFFIX):
        return None
    output = text[:-len(STATUS_SUFFIX)] + '.txt'
    layout = layout_of(output)
    if layout is None or layout[0] != ALEX_PRFS:
        return None
    return layout[0], layout[1], output


def _writable(text):
    """True when ``text`` can be written as UTF-8: json.loads keeps an escaped lone surrogate (\\ud800)."""
    try:
        text.encode('utf-8')
    except UnicodeEncodeError:
        return False
    return True


def _status_value(data, key):
    """(value, problem) of one value of an ALEX .status.json, the only check those values get.

    ('', '') when the key is absent; (text, '') for text that can be written as UTF-8 and is not
    only white space; (None, problem) for any other value: a number, true or false, null, a list or
    object, empty or blank text, or text with a lone surrogate (json.loads keeps an escaped \\ud800)."""
    if key not in data:
        return '', ''
    value = data[key]
    if isinstance(value, str) and value.strip() and _writable(value):
        return value, ''
    return None, f'status file holds a {key} that is not valid text'


def read_tool_status(path):
    """(status, uri, problem) of an ALEX .status.json.

    status is the status as written, '' when there is none to show; uri is the URI the file
    names, '' when the file has no uri key, None when the key holds no URI that can be read (a
    status that cannot be tied to a query); problem says why either is missing, or ''.

    Reads at most STATUS_FILE_LIMIT + 1 bytes and parses only a file within the limit, so time and
    memory are bounded by STATUS_FILE_LIMIT whatever the size of the file."""
    try:
        with open(path, 'rb') as handle:
            raw = handle.read(STATUS_FILE_LIMIT + 1)
    except OSError as error:
        return '', '', 'status file not readable: ' + type(error).__name__ + (
            f' ({error.strerror})' if error.strerror else '')
    if len(raw) > STATUS_FILE_LIMIT:
        return '', '', f'status file is larger than {STATUS_FILE_LIMIT} bytes, not read'
    try:
        data = json.loads(raw.decode('utf-8-sig'))
    except (UnicodeDecodeError, ValueError, RecursionError) as error:
        # RecursionError: json.loads on deeply nested arrays or objects (up to Python 3.13).
        return '', '', f'status file is not JSON: {type(error).__name__}'
    if not isinstance(data, dict):
        return '', '', 'status file holds no status text'
    status, status_problem = _status_value(data, 'status')
    uri, uri_problem = _status_value(data, 'uri')
    if status == '':
        status_problem = 'status file holds no status text'
    return status or '', uri, '; '.join(filter(None, [status_problem, uri_problem]))


def tool_status_disagrees(tool_status, status):
    """True when ALEX's status for a file does not stand for the status read from its text."""
    return tool_status in TOOL_STATUSES and status not in TOOL_STATUSES[tool_status]


def layout_file(layout, uri):
    """Path of a URI's file inside a layout folder, with '/' separators, or None if the layout does not query it."""
    return uri.triage if layout == TRIAGE else uri.alex


def uri_of(layout, path):
    """The Uri entry a file of a known layout holds, or None for a URI this module does not read."""
    parts = _parts(path)
    relative = parts[-1] if layout == TRIAGE else '/'.join(parts[-2:])
    for uri in URIS:
        if layout_file(layout, uri) == relative:
            return uri
    return None


def missing_file_detail(layout):
    """What a missing file says about the query, per layout."""
    if layout == TRIAGE:
        return ('android_triage creates the file of every URI it queries with a shell redirect, even when the '
                'query prints nothing, so the file was not kept in this extraction or the run stopped '
                'before this query')
    if layout == ALEX_PRFS:
        return ('the file is not in this extraction; ALEX writes the file of every URI it queries into its PRFS '
                'zip, also when the query printed no row, unless the run stopped before this query')
    return ('unknown: ALEX writes no file when the query printed no row (No result found. or an error), and up to '
            'commit 8f27e7a also when the output holds one of its four error strings anywhere, including inside '
            'a value')


def status_text(dump):
    """One line saying what a dump holds."""
    if dump.status == ROWS:
        return f'{len(dump.records)} rows' + (f', {dump.detail}' if dump.detail else '')
    return dump.status + (f': {dump.detail}' if dump.detail else '')
