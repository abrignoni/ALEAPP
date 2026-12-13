__artifacts_v2__ = {
    "get_samsung_mps_code": {
        "name": "Samsung MPS Code",
        "description": "The text of Samsung's mps_code.dat files in the efs and sec_efs folders, one row per "
                       "file. Surrounding NUL bytes and white space are removed.",
        "author": "@Sh3nm",
        "creation_date": "2026-12-07",
        "last_update_date": "2026-12-13",
        "requirements": "none",
        "category": "Device Information",
        "notes": "Each mps_code.dat file gives one row, so two files that disagree are both shown. MPS Code is "
                 "the file's text as stored, without surrounding NUL bytes and white space. A file that is empty, "
                 "longer than 32 bytes or not printable ASCII is logged and gives no row. What Samsung's "
                 "software uses the file for was not sourced here. On each of the 11 "
                 "Samsung images in sample_data at least one file holds three capital letters equal to the value of the "
                 "persist.sys.prev_salescode property in the same image's persistent_properties file. "
                 "That agreement is an observation, not a published meaning. On samsunga53_a14 the two files "
                 "differ, and one of them has a fourth character that is not a letter. On these images the files "
                 "hold only the code and no time, so a row does not say when the code was set.",
        "paths": (
            "*/efs/mps_code.dat",
            "*/efs/imei/mps_code.dat",
            "*/sec_efs/imei/mps_code.dat",
        ),
        "output_types": ["html", "tsv", "lava"],
        "artifact_icon": "info-circle",
        "sample_data": {
            "adams_ss135dl_a13": "Android 13 | 2 rows",
            "anne_a15": "Android 15 | 2 rows",
            "cookbook_a11": "Android 11 | 2 rows",
            "falken_a326u_a13": "Android 13 | 2 rows",
            "galaxys10_a10": "Android 10 | 1 row",
            "pixel3_a12": "Android 12 | 0 rows (not a Samsung phone, no mps_code.dat)",
            "s20fe_a13": "Android 13 | 2 rows",
            "samsung_a166u_a16_known_20261117": "Android 16 | 2 rows",
            "samsunga53_a14": "Android 14 | 2 rows (the two files differ)",
            "samsungs20_a13": "Android 13 | 2 rows",
            "sharon_a13": "Android 13 | 2 rows",
            "sharon_a14": "Android 14 | 2 rows",
        },
    },
}

from scripts.ilapfuncs import artifact_processor, logfunc


# The files on the tested images hold 3 or 4 bytes.
MAX_MPS_FILE_BYTES = 32


@artifact_processor
def get_samsung_mps_code(context):
    headers = ("MPS Code", "Source Path")
    rows = []
    sources = []

    for source in sorted({str(path) for path in context.get_files_found()}):
        relative_path = context.get_relative_path(source)
        sources.append(source)
        try:
            with open(source, "rb") as evidence:
                raw_code = evidence.read(MAX_MPS_FILE_BYTES + 1)
        except OSError as error:
            logfunc(f"Could not read Samsung MPS code at {relative_path}: {error.strerror}")
            continue

        code = raw_code.strip(b"\x00 \t\r\n")
        if not code or len(raw_code) > MAX_MPS_FILE_BYTES or not all(32 <= byte < 127 for byte in code):
            logfunc(f"Samsung MPS Code: {relative_path} is empty, over {MAX_MPS_FILE_BYTES} bytes or not "
                    "printable ASCII, so it gives no row")
            continue

        rows.append((code.decode("ascii"), relative_path))

    return headers, rows, "\n".join(sources)
