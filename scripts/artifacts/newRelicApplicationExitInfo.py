"""Parse New Relic's cached Android ApplicationExitInfo text records."""

import hashlib
import re
from datetime import datetime
from pathlib import Path

from scripts.ilapfuncs import artifact_processor, logfunc


__artifacts_v2__ = {
    "newRelicApplicationExitInfo": {
        "name": "New Relic Application Exit Info",
        "function": "newRelicApplicationExitInfo",
        "description": "Android application process exit records cached by New Relic",
        "author": "Local project",
        "creation_date": "2026-12-15",
        "last_update_date": "2026-12-16",
        "requirements": "none",
        "category": "Application Exit Info",
        "notes": (
            "Timestamps are preserved as recorded; time zone is not specified in the source. "
            "Byte-identical records at known Android storage aliases are grouped; "
            "all source paths are retained."
        ),
        "paths": ("*/cache/newrelic/applicationExitInfo/aei-*.dat",),
        "output_types": ["html", "lava", "tsv"],
        "artifact_icon": "file",
    }
}

# Match named fields rather than splitting on spaces, because values can
# contain spaces, parentheses, colons, and Unicode whitespace.
_FIELDS = (
    "timestamp", "pid", "realUid", "packageUid", "definingUid", "user",
    "process", "reason", "subreason", "status", "importance", "pss", "rss",
)
_RECORD = re.compile(
    r"ApplicationExitInfo\(\s*"
    + r"\s+".join(re.escape(field) + r"=(?P<" + field + r">.*?)" for field in _FIELDS)
    # Description is free text and may itself contain state= or trace=.
    # Its greedy capture selects the rightmost structured state/trace tail.
    # Android state is empty or a byte count; also accept single-token labels.
    + r"\s+description=(?P<description>.*)"
    + r"\s+state=(?P<state>\d+\s+bytes|\S+)\s+trace=(?P<trace>.*)",
    re.DOTALL,
)
_CODE_LABEL = re.compile(r"(\d+)(?:\s*\((.*)\))?", re.DOTALL)

_DATA_HEADERS = (
    "Timestamp (as recorded)", "PID", "Real UID", "Package UID", "Defining UID",
    "User", "Process", "Reason Code", "Reason", "Subreason Code", "Subreason",
    "Status", "Importance", "PSS (as recorded)", "RSS (as recorded)",
    "Description", "State", "Trace", "Source Files",
)


def _code_and_label(value):
    match = _CODE_LABEL.fullmatch(value)
    if not match:
        raise ValueError(f"Invalid reason field: {value!r}")
    return match.group(1), match.group(2) or ""


def parse_exit_info(text):
    """Return extracted fields from one cached record, without altering evidence."""
    text = text.strip()
    # The observed files omit the outer closing parenthesis. Also accept
    # records that include it.
    if text.endswith(")"):
        text = text[:-1]
    match = _RECORD.fullmatch(text)
    if not match:
        raise ValueError("Unrecognized ApplicationExitInfo record structure")

    values = {key: value.strip() for key, value in match.groupdict().items()}
    for key in ("pid", "realUid", "packageUid", "definingUid", "user", "status", "importance"):
        if not re.fullmatch(r"-?\d+", values[key]):
            raise ValueError(f"Invalid integer field: {key}")
    if not values["timestamp"] or not values["process"]:
        raise ValueError("Missing timestamp or process")

    reason_code, reason = _code_and_label(values["reason"])
    subreason_code, subreason = _code_and_label(values["subreason"])
    return (
        values["timestamp"], values["pid"], values["realUid"], values["packageUid"],
        values["definingUid"], values["user"], values["process"], reason_code,
        reason, subreason_code, subreason, values["status"], values["importance"],
        values["pss"], values["rss"], values["description"], values["state"], values["trace"],
    )


def _sort_key(row):
    # Sort the observed US-style timestamp without assigning a time zone.
    try:
        timestamp = " ".join(row[0].split())
        parsed = datetime.strptime(timestamp, "%m/%d/%y, %I:%M %p")
        return (0, parsed, row[-1])
    except ValueError:
        return (1, datetime.min, row[-1])


# These known path forms may refer to the same app data. Keep the
# extraction root, Android user, package and filename in the identity;
# never deduplicate unrelated files merely because their fields match.
_STORAGE_ALIAS = re.compile(
    r"^(?P<root>.*?)(?:data/data/|data/user/0/|data_mirror/data_ce/null/0/)"
    r"(?P<relative>[^/]+/cache/newrelic/applicationExitInfo/aei-[^/]+\.dat)$"
)


def _source_identity(path):
    path_text = path.as_posix()
    match = _STORAGE_ALIAS.fullmatch(path_text)
    if match and (not match.group("root") or match.group("root").endswith("/")):
        return ("android_user_0", match.group("root"), match.group("relative"))
    # Other storage layouts or Android users are not assumed to be aliases.
    return ("path", path_text)


@artifact_processor
def newRelicApplicationExitInfo(context):
    grouped = {}
    source_paths = set()

    for file_found in context.get_files_found():
        path = Path(file_found)
        if not path.name.startswith("aei-") or path.suffix != ".dat":
            continue
        # Keep every matched input in the source manifest, including failures.
        source_paths.add(str(path))
        try:
            raw = path.read_bytes()
            record = parse_exit_info(raw.decode("utf-8-sig"))
        except (OSError, UnicodeError, ValueError) as error:
            logfunc(f"New Relic Application Exit Info: skipped {path}: {error}")
            continue

        # Only group records from the same known logical path with exactly
        # matching file contents. Different bytes remain separate evidence.
        key = (_source_identity(path), hashlib.sha256(raw).digest())
        if key not in grouped:
            grouped[key] = (record, set())
        # Row values are exported directly; only the separate source manifest
        # is normalized by the artifact wrapper.
        grouped[key][1].add(context.get_relative_path(file_found))

    data_list = [
        record + ("; ".join(sorted(paths)),)
        for record, paths in grouped.values()
    ]
    data_list.sort(key=_sort_key)
    return _DATA_HEADERS, data_list, "\n".join(sorted(source_paths))

