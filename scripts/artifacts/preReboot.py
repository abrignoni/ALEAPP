__artifacts_v2__ = {
    "prereboot_packages": {
        "name": "Pre-reboot - Packages",
        "description": "Package blocks and per-user install state printed in the pre-reboot package service dump.",
        "author": "@G33KF, Claude, @AlexisBrignoni, Codex",
        "creation_date": "2026-12-12",
        "last_update_date": "2026-12-12",
        "requirements": "none",
        "category": "Installed Apps",
        "notes": "Block distinguishes Packages from Hidden system packages. Users Installed lists users marked "
                 "installed=true. App ID is the appId or userId value in the package block. Package Source is the "
                 "stored number. An entry alone does not establish that the package was installed for every user. "
                 "Source Line counts from 1 in misc/prereboot/package. Android 11 PreRebootLogger waits up to 20 "
                 "seconds at shutdown for the dumps together. There is no completion marker. A partial file can "
                 "look complete. The contents reflect the saved snapshot and may differ from the device at "
                 "extraction. Source: AOSP android-11.0.0_r1, "
                 "services/core/java/com/android/server/power/PreRebootLogger.java.",
        "paths": ('*/misc/prereboot/package',),
        "output_types": ["html", "tsv", "lava"],
        "artifact_icon": "package",
        "sample_data": {"pixel3_a12": "Android 12 | 370 rows"},
    },
    "prereboot_package_times": {
        "name": "Pre-reboot - Package Times",
        "description": "Package times as printed before reboot.",
        "author": "@G33KF, Claude, @AlexisBrignoni, Codex",
        "creation_date": "2026-12-12",
        "last_update_date": "2026-12-12",
        "requirements": "none",
        "category": "Installed Apps",
        "notes": "Event is the printed field name. User is present for per-user entries. The meaning of timeStamp "
                 "is not established here. The file has no time zone, so the times stay as printed and do not go "
                 "on the timeline. Time Note identifies unset values or possible shared image timestamps. Source "
                 "Line counts from 1 in misc/prereboot/package. Android 11 PreRebootLogger waits up to 20 seconds "
                 "at shutdown for the dumps together. There is no completion marker. A partial file can look "
                 "complete. The contents reflect the saved snapshot and may differ from the device at extraction. "
                 "Source: AOSP android-11.0.0_r1, "
                 "services/core/java/com/android/server/power/PreRebootLogger.java.",
        "paths": ('*/misc/prereboot/package',),
        "output_types": ["html", "tsv", "lava"],
        "artifact_icon": "clock",
        "sample_data": {"pixel3_a12": "Android 12 | 1,110 rows"},
    },
    "prereboot_package_permissions": {
        "name": "Pre-reboot - Package Permissions",
        "description": "Install and runtime permission states for packages and shared users before reboot.",
        "author": "@G33KF, Claude, @AlexisBrignoni, Codex",
        "creation_date": "2026-12-12",
        "last_update_date": "2026-12-12",
        "requirements": "none",
        "category": "Installed Apps",
        "notes": "Granted and flags come from the permission line. Holder Type distinguishes an ordinary package, "
                 "a hidden system package and a shared user. A grant does not establish that an app used the "
                 "permission. Source Line counts from 1 in misc/prereboot/package. Android 11 PreRebootLogger "
                 "waits up to 20 seconds at shutdown for the dumps together. There is no completion marker. A "
                 "partial file can look complete. The contents reflect the saved snapshot and may differ from the "
                 "device at extraction. Source: AOSP android-11.0.0_r1, "
                 "services/core/java/com/android/server/power/PreRebootLogger.java.",
        "paths": ('*/misc/prereboot/package',),
        "output_types": ["html", "tsv", "lava"],
        "artifact_icon": "key",
        "sample_data": {"pixel3_a12": "Android 12 | 6,387 rows"},
    },
    "prereboot_permission_definitions": {
        "name": "Pre-reboot - Permission Definitions",
        "description": "Permission definitions printed by the package service before reboot.",
        "author": "@G33KF, Claude, @AlexisBrignoni, Codex",
        "creation_date": "2026-12-12",
        "last_update_date": "2026-12-12",
        "requirements": "none",
        "category": "Installed Apps",
        "notes": "Each entry names a permission and the package that defined it when printed. The stored type, "
                 "protection and flags describe a definition. They do not establish a grant to an application. "
                 "Source Line counts from 1 in misc/prereboot/package. Android 11 PreRebootLogger waits up to 20 "
                 "seconds at shutdown for the dumps together. There is no completion marker. A partial file can "
                 "look complete. The contents reflect the saved snapshot and may differ from the device at "
                 "extraction. Source: AOSP android-11.0.0_r1, "
                 "services/core/java/com/android/server/power/PreRebootLogger.java.",
        "paths": ('*/misc/prereboot/package',),
        "output_types": ["html", "tsv", "lava"],
        "artifact_icon": "list",
        "sample_data": {"pixel3_a12": "Android 12 | 1,108 rows"},
    },
    "prereboot_system_log": {
        "name": "Pre-reboot - System Log",
        "description": "System buffer lines saved by Android before reboot.",
        "author": "@G33KF, Claude, @AlexisBrignoni, Codex",
        "creation_date": "2026-12-12",
        "last_update_date": "2026-12-12",
        "requirements": "none",
        "category": "Device Activity",
        "notes": "The source is the system logcat buffer. UID stays empty when absent. The time may omit the year. "
                 "The file supplies no time zone, so printed timestamps stay off the timeline. The shared logcat "
                 "reader limits long messages. Source Line counts from 1 in misc/prereboot/system. Android 11 "
                 "PreRebootLogger waits up to 20 seconds at shutdown for the dumps together. There is no "
                 "completion marker. A partial file can look complete. The contents reflect the saved snapshot and "
                 "may differ from the device at extraction. Source: AOSP android-11.0.0_r1, "
                 "services/core/java/com/android/server/power/PreRebootLogger.java.",
        "paths": ('*/misc/prereboot/system',),
        "output_types": ["html", "tsv", "lava"],
        "artifact_icon": "list",
        "sample_data": {"pixel3_a12": "Android 12 | 6,901 rows"},
    },
}

from scripts import dumpstate_reader, dumpstate_permissions, dumpstate_logscrash
from scripts.ilapfuncs import artifact_processor, logfunc


def _reports(context, section=('service', 'package')):
    return dumpstate_reader.load_section_files(context.get_files_found(), context.get_relative_path, logfunc, section)


def _sources(reports):
    return '\n'.join(report.source.path for _, report in reports)


@artifact_processor
def prereboot_packages(context):
    headers = ('Package', 'Block', 'App ID', 'Shared User', 'Version Code', 'Version Name', 'Min SDK',
               'Target SDK', 'Code Path', 'Flags', 'Installer', 'Initiating Package', 'Originating Package',
               'Package Source', 'Users Installed', 'User State', 'Source Line', 'Source File')
    rows = []
    reports = _reports(context)
    for label, report in reports:
        for package in report.packages:
            rows.append((package.package, package.block, package.app_id, package.shared_user, package.version_code,
                         package.version_name, package.min_sdk, package.target_sdk, package.code_path, package.flags,
                         package.installer, package.initiating, package.originating, package.package_source,
                         package.users_installed, package.user_states, package.line, label))
    return headers, rows, _sources(reports)


@artifact_processor
def prereboot_package_times(context):
    headers = ('Time As Printed', 'Package', 'Event', 'User', 'Installer', 'Block',
               'Time Note', 'Source Line', 'Source File')
    rows = []
    reports = _reports(context)
    for label, report in reports:
        for item in report.package_times:
            _, note = report.time_value(item.wall)
            rows.append((item.wall, item.package, item.event, item.user, item.installer, item.block,
                         note, item.line, label))
    return headers, rows, _sources(reports)


@artifact_processor
def prereboot_package_permissions(context):
    headers = ('Package Or Shared User', 'Holder Type', 'App ID', 'Permission Type', 'User', 'Permission', 'Granted',
               'Flags (as printed)', 'Source Line', 'Source File')
    rows = []
    reports = _reports(context)
    for label, report in reports:
        items = dumpstate_permissions.rows_of(report, 'package_permissions')
        for item in items:
            rows.append((item.holder, item.holder_type, item.app_id, item.kind, item.user, item.permission, item.granted,
                         item.flags, item.line, label))
    return headers, rows, _sources(reports)


@artifact_processor
def prereboot_permission_definitions(context):
    headers = ('Permission', 'Source Package', 'Source Uid', 'Gids (as printed)', 'Type (as stored)',
               'Protection (as printed)', 'Flags (as stored)', 'Source Line', 'Source File')
    rows = []
    reports = _reports(context)
    for label, report in reports:
        items = dumpstate_permissions.rows_of(report, 'permission_definitions')
        for item in items:
            rows.append((item.permission, item.source_package, item.uid, item.gids, item.perm_type, item.protection,
                         item.flags, item.line, label))
    return headers, rows, _sources(reports)


@artifact_processor
def prereboot_system_log(context):
    headers = ('Time As Printed', 'UID', 'PID', 'TID', 'Level', 'Tag', 'Message', 'Buffer', 'Source Line', 'Source File')
    reports = _reports(context, ('command', 'SYSTEM LOG'))
    rows = []
    for label, report in reports:
        tables = dumpstate_logscrash.tables(report)
        skipped = tables.unparsed.get('SYSTEM LOG', 0)
        if skipped:
            logfunc(f'Pre-reboot {label}: {skipped} nonblank lines did not match logcat')
        for item in tables.system_log:
            rows.append((*item[1:], label))
    return headers, rows, _sources(reports)
