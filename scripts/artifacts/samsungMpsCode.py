__artifacts_v2__ = {
    "get_samsung_mps_code": {
        "name": "Samsung MPS Code",
        "description": "Reports Samsung MPS codes stored in EFS files.",
        "author": "@Sh3nm",
        "creation_date": "2026-12-07",
        "last_update_date": "2026-12-12",
        "requirements": "none",
        "category": "Device Information",
        "notes": "Each source file is reported separately, including matching codes.",
        "paths": (
            "*/efs/mps_code.dat",
            "*/efs/imei/mps_code.dat",
            "*/sec_efs/imei/mps_code.dat",
        ),
        "output_types": ["html", "tsv", "lava"],
        "artifact_icon": "info-circle",
        "sample_data": {
            "msab_ctf_2026_samsung_s20": "Android 13 | 2 rows",
        },
    },
}

import re

from scripts.ilapfuncs import artifact_processor, logfunc


# shortcut: accept files up to 32 bytes; revisit if a verified larger MPS file appears.
MAX_MPS_FILE_BYTES = 32


@artifact_processor
def get_samsung_mps_code(context):
    headers = ("MPS Code", "Source Path")
    rows = []
    sources = []

    for source in sorted({str(path) for path in context.get_files_found()}):
        relative_path = context.get_relative_path(source)
        try:
            with open(source, "rb") as evidence:
                raw_code = evidence.read(MAX_MPS_FILE_BYTES + 1)
        except OSError as error:
            logfunc(f"Could not read Samsung MPS code at {relative_path}: {error.strerror}")
            continue

        code = raw_code.strip(b"\x00 \t\r\n")
        if len(raw_code) > MAX_MPS_FILE_BYTES or not re.fullmatch(rb"[A-Z0-9]{3}", code):
            logfunc(f"Invalid Samsung MPS code at {relative_path}")
            continue

        rows.append((code.decode("ascii"), relative_path))
        sources.append(source)

    return headers, rows, "\n".join(sources)
