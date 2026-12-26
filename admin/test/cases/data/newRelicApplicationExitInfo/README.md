# New Relic Application Exit Info fixture

`casesanitized_android14` contains seven sanitized records derived from
app-written New Relic cache files in an Android 14 filesystem extraction.
These are real-format samples with replaced values, rather than an invented
serialization. Only the seven relevant text files are included.

Before creating the fixture, the following values were replaced:

- Package names in paths and records: `com.example.newrelicdemo`.
- PIDs and corresponding filenames: `1001` through `1007`.
- Real, package, and defining UIDs: `10123`.
- Timestamps: January 1 through 7, 2024 at 1:00 PM, retaining the original
  U+202F narrow no-break space before `PM`.
- ZIP member timestamps: January 1, 2024 at midnight.

The original field order, user 0, reason/subreason codes and labels, status,
importance, memory values, generic system descriptions, state, null trace,
and omitted outer closing parenthesis are preserved. The source extraction
is not included. The replacement dates and identifiers carry no evidentiary
meaning.

The sanitized files were placed in `newrelic-sanitized.zip` under
`data/data/com.example.newrelicdemo/cache/newrelic/applicationExitInfo/`
and cut with the repository helper:

```sh
python admin/test/scripts/make_test_data.py newRelicApplicationExitInfo --case sanitized_android14 --input newrelic-sanitized.zip
```

The committed ZIP is under 10 KB. The case JSON describes its provenance and
the committed snapshot records seven rows with 19 columns. Snapshot paths
use forward slashes for compatibility with Linux and Windows comparison.

Run the regression and storage-view checks from the repository root:

```sh
python admin/test/scripts/run_test_cases.py --module newRelicApplicationExitInfo --strict
python admin/test/scripts/run_test_cases.py --module newRelicApplicationExitInfo --storage-views --strict
```

Expected results: seven rows match the snapshot; adding the user-0 storage
alias keeps seven rows; adding a second Android user produces fourteen rows.
These checks cover alias deduplication and retention of separate users in
addition to the observed text format.
