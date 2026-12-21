"""Section readers for the usage statistics, alarm and notification dumps of an Android bug report.

They plug into the single pass of ``scripts/dumpstate_reader.py``: each reader is a ``SectionReader`` that
receives the lines of one section while that pass runs, keeps bounded rows in tables it adds to the report
(``uj_*`` attributes, created on first use) and never judges what it reads. Nothing here reads the file a
second time.

Sections read:

* ``DUMP OF SERVICE usagestats`` and ``CHECKIN USAGESTATS``: the interval statistics (daily, weekly, monthly,
  yearly) per package and their event aggregations;
* ``DUMP OF SERVICE alarm``: the next alarm clock and the pending alarms set as alarm clocks;
* ``DUMP OF SERVICE notification``: the notification list, the archive, the listeners and the channels.

The module registers its readers in ``dumpstate_reader.READERS`` when it is imported (the reader module imports
it once, at its end), so it works whichever of the two modules is imported first.
"""
import collections
import re

from scripts import dumpstate_reader as dr

MAX_TEXT = 400
MAX_TAG = 300
MAX_PENDING = 20000     # characters held while the lines of one entry are joined

# ---------------------------------------------------------------------------------------------
# Rows
# ---------------------------------------------------------------------------------------------
IntervalRow = collections.namedtuple(
    'IntervalRow', 'section user interval range_text begin end package total_used last_used total_visible last_visible '
                   'last_component total_fs last_fs launches line')
IntervalEvent = collections.namedtuple(
    'IntervalEvent', 'section user interval range_text begin end event count total tail line')
AlarmRow = collections.namedtuple(
    'AlarmRow', 'listing user package tag operation clock_ms trigger_text line')
NotificationRow = collections.namedtuple(
    'NotificationRow', 'listing package user uid notification_id tag key channel importance importance_note flags '
                       'category group_key ticker seen created updated interrupted visible_since line')
ListenerRow = collections.namedtuple('ListenerRow', 'role listing component package user detail line')
ChannelRow = collections.namedtuple(
    'ChannelRow', 'package uid app_settings channel_id name importance bypass_dnd lockscreen sound lights badge '
                  'vibration deleted deleted_ms group locked_fields line')


def ensure(report):
    """Create the ``uj_*`` tables and counters on a report the first time a reader of this module runs."""
    if not hasattr(report, 'uj_intervals'):
        for name in ('uj_intervals', 'uj_interval_events', 'uj_alarms', 'uj_notifications', 'uj_listeners', 'uj_channels'):
            setattr(report, name, [])
        report.uj_counts = collections.OrderedDict()      # (what, section) -> number, for the log and the notes


def counts(report):
    """The counters of a report (``{(what, key): number}``); empty for a report in which no reader of this module ran."""
    return getattr(report, 'uj_counts', {})


def table(report, name):
    """The rows of one ``uj_*`` table; an empty list for a report in which no reader of this module ran."""
    return getattr(report, name, [])


def count(report, what, key, step=1):
    report.uj_counts[(what, key)] = report.uj_counts.get((what, key), 0) + step


# ---------------------------------------------------------------------------------------------
# Small parsers
# ---------------------------------------------------------------------------------------------


def clock_text_ms(text):
    """Milliseconds of ``MM:SS`` or ``H:MM:SS`` (the formatted clock the service form prints), or None."""
    parts = str(text).strip().split(':')
    if len(parts) not in (2, 3) or not all(dr.is_digits(part) for part in parts):
        return None
    numbers = [int(part) for part in parts]
    seconds = numbers[-1] + numbers[-2] * 60 + (numbers[0] * 3600 if len(numbers) == 3 else 0)
    return seconds * 1000


def time_amount_ms(text):
    """Milliseconds of a printed amount of time: digits (milliseconds, checkin form) or a clock text (service form)."""
    value = str(text).strip()
    if dr.is_digits(value):
        return int(value)
    return clock_text_ms(value)


def uid_user(label):
    """The Android user of a printed uid (``u11a283`` is user 11, a plain number is its uid divided by 100000), or None."""
    match = re.match(r'^u(\d+)a\d+$', str(label))
    if match:
        return int(match.group(1))
    return int(label) // 100000 if dr.is_digits(str(label)) else None


def _clip(text, size=MAX_TEXT):
    return dr.tidy(text)[:size]


def _indent(text):
    return len(text) - len(text.lstrip(' '))


# ---------------------------------------------------------------------------------------------
# usagestats: interval statistics
# ---------------------------------------------------------------------------------------------
_EVENT_AGGREGATION = re.compile(r'^([\w.-]+): (\d+)x for (?:"([^"]*)"|(\S+))(.*)$')
_UNSET_TIMES = frozenset({'0', '', '1970-01-01 00:00:00', '1969-12-31 23:59:59'})


class UsageIntervalReader(dr.SectionReader):
    """In-memory daily, weekly, monthly and yearly stats per package and event aggregations."""
    label = ''

    def __init__(self, report, section):
        dr.SectionReader.__init__(self, report, section)
        ensure(report)
        self.user = None
        self.mode = ''            # '' | 'interval'
        self.interval = ''
        self.sub = ''             # inside an interval: packages | chooser | config | events
        self.range_text = ''
        self.begin = ''
        self.end = ''
        self.skipped = 0

    def _interval_line(self, line_no, body):
        values = dr.key_values(body)
        total = [values.get(key, '') for key in ('totalTimeUsed', 'totalTimeVisible', 'totalTimeFS')]
        lasts = [values.get(key, '') for key in ('lastTimeUsed', 'lastTimeVisible', 'lastTimeComponentUsed', 'lastTimeFS')]
        launches = dr.to_int(values.get('appLaunchCount'))
        if all((time_amount_ms(value) or 0) == 0 for value in total) and all(value in _UNSET_TIMES for value in lasts) \
                and not launches:
            self.skipped += 1       # nothing but zeros and unset times: counted, not listed
            return
        self.report.add('uj_intervals', IntervalRow(
            self.label, self.user, self.interval, self.range_text, self.begin, self.end, dr.tidy(values.get('package', '')),
            dr.tidy(total[0]), dr.tidy(lasts[0]), dr.tidy(total[1]), dr.tidy(lasts[1]), dr.tidy(lasts[2]),
            dr.tidy(total[2]), dr.tidy(lasts[3]), launches, line_no))

    def _event_line(self, line_no, body):
        match = _EVENT_AGGREGATION.match(body)
        if not match:
            return
        name, number, quoted, bare, tail = match.groups()
        self.report.add('uj_interval_events', IntervalEvent(
            self.label, self.user, self.interval, self.range_text, self.begin, self.end, dr.tidy(name), int(number),
            dr.tidy(quoted if quoted is not None else bare), _clip(tail.strip(), 120), line_no))

    def feed(self, line_no, text):
        body = text.strip()
        if not body:
            return
        if body.startswith('*** SERVICE') and 'DUMP TIMEOUT' in body and self.section.kind == 'command':
            count(self.report, 'cut', self.label)
            return
        indent = _indent(text)
        if indent == 0:
            if body.startswith('user=') and dr.is_digits(body.split()[0][5:]):
                self.user, self.mode, self.interval, self.sub = int(body.split()[0][5:]), '', '', ''
                return
            self.mode, self.interval, self.sub = '', '', ''
            return
        if indent == 2:
            if body.startswith('In-memory ') and body.endswith(' stats'):
                self.mode, self.interval, self.sub = 'interval', body.split()[1], ''
                self.range_text = self.begin = self.end = ''
            elif self.mode == 'interval' and not self.range_text and not self.begin and body.startswith('timeRange='):
                self.range_text = ' '.join(dr.tidy(body[len('timeRange='):]).strip().strip('"').split())
            elif self.mode == 'interval' and not self.range_text and not self.begin and body.startswith('beginTime='):
                values = dr.key_values(body)
                self.begin, self.end = dr.tidy(values.get('beginTime', '')), dr.tidy(values.get('endTime', ''))
            else:
                self.mode, self.interval, self.sub = '', '', ''
            return
        if self.mode != 'interval':
            return
        if indent == 4:
            self.sub = {'packages': 'packages', 'ChooserCounts': 'chooser', 'configurations': 'config',
                        'event aggregations': 'events'}.get(body, self.sub)
        elif indent == 6:
            if self.sub == 'packages' and body.startswith('package='):
                self._interval_line(line_no, body)
            elif self.sub == 'events':
                self._event_line(line_no, body)

    def finish(self):
        if self.skipped:
            count(self.report, 'interval_skipped', self.label, self.skipped)


class UsageIntervalServiceReader(UsageIntervalReader):
    kind = 'service'
    name = 'usagestats'
    label = 'DUMP OF SERVICE usagestats'


class UsageIntervalCheckinReader(UsageIntervalReader):
    kind = 'command'
    name = 'CHECKIN USAGESTATS'
    label = 'CHECKIN USAGESTATS'


# ---------------------------------------------------------------------------------------------
# alarm
# ---------------------------------------------------------------------------------------------
_ALARM_HEAD = re.compile(r'^(?P<kind>[A-Z_]+) #(?P<index>\d+): Alarm\{(?P<hash>[0-9a-f]+) type (?P<type>-?\d+) (?:origType \S+ )?'
                         r'(?:origWhen (?P<orig>\S+) whenElapsed (?P<elapsed>\S+)|when (?P<when>\S+)) ?(?P<rest>.*)\}$')
_ALARM_CLOCK = re.compile(r'^user:(\d+) pendingSend:(\w+) time:(\d+) = (.*?) = (\S+)$')


class AlarmReader(dr.SectionReader):
    """The alarm clocks of the alarm dump: the next one of each user, and the pending alarms set as one.

    AlarmManagerService.java prints the first list and Alarm.java the ``Alarm clock:`` block of a pending alarm
    (platform/frameworks/base, android-16.0.0_r1). The other pending alarms are the system's and the apps' own timers.
    """
    kind = 'service'
    name = 'alarm'

    def __init__(self, report, section):
        dr.SectionReader.__init__(self, report, section)
        ensure(report)
        self.next_clock = False   # inside Next alarm clock information
        self.alarm = None

    def _flush_alarm(self):
        alarm, self.alarm = self.alarm, None
        if alarm is not None and alarm['trigger']:
            self.report.add('uj_alarms', AlarmRow(
                'Pending alarms', None, alarm['package'], alarm['tag'], alarm['operation'], None, alarm['trigger'], alarm['line']))

    def feed(self, line_no, text):
        body = text.strip()
        if not body:
            return
        indent = _indent(text)
        if indent <= 2:
            self._flush_alarm()
            self.next_clock = body.startswith('Next alarm clock information:')
            return
        if indent == 4:
            self._flush_alarm()
            if self.next_clock:
                match = _ALARM_CLOCK.match(body)
                if match:
                    self.report.add('uj_alarms', AlarmRow(
                        'Next alarm clock', int(match.group(1)), '', '', '', int(match.group(3)), dr.tidy(match.group(4)), line_no))
                return
            match = _ALARM_HEAD.match(body)
            if match:
                self.alarm = {'package': _clip(match.group('rest'), 300), 'tag': '', 'operation': '', 'trigger': '', 'line': line_no}
        elif self.alarm is not None:
            name, _sep, value = body.partition('=')
            if name in ('tag', 'operation'):
                self.alarm[name] = _clip(value.rstrip(), MAX_TAG)
            elif name == 'triggerTime':
                self.alarm['trigger'] = dr.tidy(value.strip())

    def finish(self):
        self._flush_alarm()


# ---------------------------------------------------------------------------------------------
# notification
# ---------------------------------------------------------------------------------------------
_RECORD_HEAD = re.compile(r'^NotificationRecord\(0x[0-9a-f]+: pkg=(?P<pkg>\S+) user=UserHandle\{(?P<user>-?\d+)\} '
                          r'id=(?P<id>-?\d+) tag=(?P<tag>.*?) importance=(?P<importance>-?\d+) key=')
_SBN = re.compile(r'^StatusBarNotification\(pkg=(?P<pkg>\S+) user=UserHandle\{(?P<user>-?\d+)\} id=(?P<id>-?\d+) '
                  r'tag=(?P<tag>.*?) key=(?P<key>.*?): Notification\(channel=(?P<channel>\S*)(?P<tail>.*)\)\)$')
_CHANNEL_FIELD = re.compile(r', (?=m[A-Z])')
_ARCHIVE_COUNT = re.compile(r'^mArchive=Archive \((\d+) notifications?\)')
_COMPONENT = re.compile(r'^ComponentInfo\{([^}]*)\}(.*)$')
_ALLOWED_TAIL = re.compile(r'^(.*?) \(user: (-?\d+)(.*)\)$')
_LIVE_TAIL = re.compile(r'^\(user (-?\d+)\):? ?(.*)$')
_SETTINGS = re.compile(r'^AppSettings: (?P<pkg>\S+) \((?P<uid>\d+)\)(?P<rest>.*)$')
_LISTENER_HEADINGS = (
    ('Allowed notification ', 'Allowed'), ('All notification ', 'Enabled for current profiles'),
    ('Live notification ', 'Live'), ('Snoozed notification ', 'Snoozed'))
_NOTIFICATION_TIMES = ('mCreationTimeMs', 'mUpdateTimeMs', 'mInterruptionTimeMs', 'mVisibleSinceMs')


def _package_of(component):
    return component.split('/', 1)[0] if '/' in component else component


def channel_fields(text):
    """The fields of a ``NotificationChannel{...}`` text: only the ones the artifact lists."""
    inner = text[len('NotificationChannel{'):]
    if inner.endswith('}'):
        inner = inner[:-1]
    found = {}
    channel_id = inner.find("mId='")
    if channel_id >= 0:
        end = inner.find("', mName=", channel_id)
        found['mId'] = inner[channel_id + 5:end if end >= 0 else len(inner)]
    name_at = inner.find(', mName=')
    if name_at >= 0:
        end = inner.find(', mDescription=', name_at)
        found['mName'] = inner[name_at + len(', mName='):end if end >= 0 else len(inner)]
    for key in ('mImportance', 'mBypassDnd', 'mLockscreenVisibility', 'mLights', 'mShowBadge', 'mVibrationEnabled', 'mDeleted',
                'mDeletedTimeMs', 'mUserLockedFields'):
        match = re.search(r'(?:^|, )%s=([^,}]*)' % key, inner)
        if match:
            found[key] = match.group(1)
    sound = re.search(r', mSound=([^,]*)', inner)
    if sound:
        found['mSound'] = sound.group(1)
    group = re.search(r", mGroup='(.*?)'(?:, |$)", inner)
    if group:
        found['mGroup'] = group.group(1)
    return found


class NotificationReader(dr.SectionReader):
    """Notification list, archive, listeners, assistants and the per-package channels of the notification dump."""
    kind = 'service'
    name = 'notification'

    def __init__(self, report, section):
        dr.SectionReader.__init__(self, report, section)
        ensure(report)
        self.mode = ''            # records | archive | listeners | prefs | ''
        self.role = ''
        self.listing = ''
        self.record = None
        self.pending_archive = None
        self.pending_record = None
        self.user_heading = None
        self.app = None
        self.listed = 0

    # -- notification list -----------------------------------------------------------------
    def _flush_record(self):
        record = self.record
        self.record = None
        if record is None:
            return
        values = record['values']
        times = []
        for key in _NOTIFICATION_TIMES:
            times.append(dr.tidy(values.get(key, '')))
        note = dr.tidy(values.get('mImportanceExplanation', ''))
        self.report.add('uj_notifications', NotificationRow(
            'Notification list', record['package'], record['user'], dr.to_int(values.get('uid')), record['id'], record['tag'],
            dr.tidy(values.get('key', '')), self._channel_of(record), record['importance'], note,
            dr.tidy(values.get('flags', '')), record['category'], dr.tidy(values.get('groupKey', '')),
            _clip(values.get('tickerText', ''), 120), dr.tidy(values.get('seen', '')), times[0], times[1], times[2], times[3],
            record['line']))

    def _resolve_record(self):
        pending = self.pending_record
        self.pending_record = None
        if pending is None:
            return
        text, line_no = pending
        match = _RECORD_HEAD.match(text)
        if match:
            self._start_record(match, text, line_no)
        else:
            self.report.warn('notification: unreadable record header at line %d' % line_no)

    @staticmethod
    def _channel_of(record):
        values = record['values']
        effective = values.get('effectiveNotificationChannel', '')
        if "mId='" in effective:
            return dr.tidy(effective.split("mId='", 1)[1].split("'", 1)[0])
        return record['channel']

    def _record_line(self, body):
        record = self.record
        key, separator, value = body.partition('=')
        if separator and key in ('uid', 'flags', 'key', 'seen', 'groupKey', 'tickerText', 'mImportanceExplanation',
                                 'effectiveNotificationChannel') + _NOTIFICATION_TIMES:
            record['values'].setdefault(key, value.split(' ', 1)[0] if key == 'uid' else value)

    def _start_record(self, match, body, line_no):
        self._flush_record()
        channel = body.split('Notification(channel=', 1)[1].split(' ', 1)[0].rstrip(')') if 'Notification(channel=' in body else ''
        category = body.split(' category=', 1)[1].split(' ', 1)[0] if ' category=' in body else ''
        self.record = {'package': dr.tidy(match.group('pkg')), 'user': int(match.group('user')), 'id': dr.to_int(match.group('id')),
                       'tag': _clip(match.group('tag'), MAX_TAG), 'importance': dr.to_int(match.group('importance')),
                       'channel': dr.tidy(channel), 'category': dr.tidy(category), 'values': {}, 'line': line_no}

    # -- archive ---------------------------------------------------------------------------
    def _flush_archive(self):
        pending = self.pending_archive
        self.pending_archive = None
        if pending is None:
            return
        text, line_no = pending
        match = _SBN.match(' '.join(text.split('\n')))
        if not match:
            self.report.warn('notification: unreadable archive entry at line %d' % line_no)
            return
        tail = match.group('tail')
        flags = tail.split(' flags=', 1)[1].split(' ', 1)[0] if ' flags=' in tail else ''
        category = tail.split(' category=', 1)[1].split(' ', 1)[0] if ' category=' in tail else ''
        group_key = tail.split(' groupKey=', 1)[1].split(' ', 1)[0] if ' groupKey=' in tail else ''
        self.report.add('uj_notifications', NotificationRow(
            'Archive', dr.tidy(match.group('pkg')), int(match.group('user')), None, dr.to_int(match.group('id')),
            _clip(match.group('tag'), MAX_TAG), _clip(match.group('key'), MAX_TAG), dr.tidy(match.group('channel')), None, '',
            dr.tidy(flags), dr.tidy(category), dr.tidy(group_key), '', '', '', '', '', '', line_no))
        self.listed += 1

    # -- listeners -------------------------------------------------------------------------
    def _listener(self, component, user, detail, line_no):
        component = component.strip()
        if not component:
            return
        self.report.add('uj_listeners', ListenerRow(
            self.role, self.listing, dr.tidy(component), dr.tidy(_package_of(component)), user, _clip(detail, 200), line_no))

    def _listener_line(self, line_no, body, indent):
        if indent == 4:
            self.listing = ''
            self.user_heading = None
            for prefix, listing in _LISTENER_HEADINGS:
                if body.startswith(prefix) and body.endswith(':') and (' listeners' in body or ' assistants' in body):
                    self.listing = listing
                    break
            return
        if not self.listing or indent < 6:
            return
        if self.listing == 'Allowed':
            match = _ALLOWED_TAIL.match(body)
            detail, user = (match.group(3).strip(), int(match.group(2))) if match else ('', None)
            for component in (match.group(1) if match else body).split(':'):
                self._listener(component, user, detail, line_no)
        elif self.listing == 'Enabled for current profiles':
            match = _COMPONENT.match(body)
            self._listener(match.group(1) if match else body, None, match.group(2).strip() if match else '', line_no)
        elif self.listing == 'Live':
            match = _COMPONENT.match(body)
            if match:
                tail = _LIVE_TAIL.match(match.group(2).strip())
                user = int(tail.group(1)) if tail else None
                rest = tail.group(2) if tail else match.group(2).strip()
                self._listener(match.group(1), user, re.sub(r'^\S*@[0-9a-f]+ ?', '', rest), line_no)
        elif self.listing == 'Snoozed':
            if body.startswith('User:'):
                self.user_heading = dr.to_int(body.split(':', 1)[1])
            else:
                component, _, rest = body.partition(' (')
                self._listener(component, self.user_heading, ('(' + rest) if rest else '', line_no)

    # -- channels --------------------------------------------------------------------------
    def _app_line(self, match):
        self.app = {'package': dr.tidy(match.group('pkg')), 'uid': int(match.group('uid')),
                    'settings': _clip(match.group('rest').strip(), 160), 'channels': 0, 'line': 0}

    def _close_app(self):
        app = self.app
        self.app = None
        if app is not None and app['settings'] and not app['channels']:
            self.report.add('uj_channels', ChannelRow(app['package'], app['uid'], app['settings'], '', '', '', '', '', '', '',
                                                      '', '', '', '', '', '', app['line']))

    def _channel_line(self, line_no, body):
        app = self.app
        if app is None:
            return
        fields = channel_fields(body)
        app['channels'] += 1
        deleted_ms = fields.get('mDeletedTimeMs', '')
        self.report.add('uj_channels', ChannelRow(
            app['package'], app['uid'], app['settings'], _clip(fields.get('mId', ''), MAX_TAG), _clip(fields.get('mName', ''), 80),
            dr.tidy(fields.get('mImportance', '')), dr.tidy(fields.get('mBypassDnd', '')),
            dr.tidy(fields.get('mLockscreenVisibility', '')), _clip(fields.get('mSound', ''), 160), dr.tidy(fields.get('mLights', '')),
            dr.tidy(fields.get('mShowBadge', '')), dr.tidy(fields.get('mVibrationEnabled', '')),
            dr.tidy(fields.get('mDeleted', '')), dr.tidy(deleted_ms), _clip(fields.get('mGroup', ''), 120),
            dr.tidy(fields.get('mUserLockedFields', '')), line_no))

    # -- lines -----------------------------------------------------------------------------
    def feed(self, line_no, text):
        body = text.strip()
        if not body:
            return
        indent = _indent(text)
        if body.startswith('AppSettings: ') and indent >= 4:
            self._close_app()
            match = _SETTINGS.match(body)
            if match:
                self._app_line(match)
                self.app['line'] = line_no
            return
        if self.pending_record is not None:
            if indent <= 1 and len(self.pending_record[0]) < MAX_PENDING:
                # a tag with a line break in it continues the header on the next lines of the dump
                self.pending_record = (self.pending_record[0] + ' ' + body, self.pending_record[1])
                return
            self._resolve_record()
        if body.startswith('NotificationChannel{') and indent >= 6:
            self._channel_line(line_no, body)
            return
        if self.pending_archive is not None:
            starts_entry = indent == 4 and body.startswith(('StatusBarNotification(', '...'))
            is_heading = indent == 2 and body.endswith(':')
            if self.pending_archive[0].rstrip().endswith('))') or starts_entry or is_heading                     or len(self.pending_archive[0]) >= MAX_PENDING:
                self._flush_archive()
            else:
                # a tag with a line break in it continues on the next lines of the dump
                self.pending_archive = (self.pending_archive[0] + '\n' + body, self.pending_archive[1])
                return
        if indent == 0:
            if body == 'PackagePreferences:':
                self.mode = 'prefs'
            elif body.startswith('Restored without uid'):
                self._close_app()
                self.mode = ''
            return
        if indent <= 2:
            self._flush_record()
            if indent == 2 or body.startswith('Notification Preferences'):
                self.mode = ''
            match = _ARCHIVE_COUNT.match(body)
            if match and indent == 2:
                self.mode = 'archive'
                count(self.report, 'archive_total', self.section.line, int(match.group(1)))
            elif body == 'Notification List:':
                self.mode = 'records'
            elif body in ('Notification listeners:', 'Notification assistant services:'):
                self.mode = 'listeners'
                self.role = 'Listener' if 'listeners' in body else 'Assistant'
                self.listing = ''
            return
        if self.mode == 'records':
            if indent == 4 and body.startswith('NotificationRecord('):
                self._flush_record()
                self.pending_record = (body, line_no)
            elif self.record is not None and indent >= 6:
                self._record_line(body)
        elif self.mode == 'archive':
            if indent == 4 and body.startswith('StatusBarNotification('):
                self.pending_archive = (body, line_no)
            elif indent == 4 and body == '...':
                count(self.report, 'archive_cut', self.section.line)
        elif self.mode == 'listeners':
            self._listener_line(line_no, body, indent)

    def finish(self):
        self._resolve_record()
        self._flush_record()
        self._flush_archive()
        self._close_app()
        archive_total = self.report.uj_counts.get(('archive_total', self.section.line))
        if archive_total is not None:
            count(self.report, 'archive_listed', self.section.line, self.listed)


READERS = [UsageIntervalServiceReader, UsageIntervalCheckinReader, AlarmReader, NotificationReader]
# Which artifacts present each section, for the section index of the Device artifacts.
READ_BY = {
    ('service', 'alarm'): 'Alarm Clocks',
    ('service', 'notification'): 'Notification Records; Notification Listeners; Notification Channels',
}


def register():
    """Add the readers to the pass of ``dumpstate_reader`` once."""
    for reader in READERS:
        if reader not in dr.READERS:
            dr.READERS.append(reader)
    for key, value in READ_BY.items():
        dr.READ_BY.setdefault(key, value)


register()
