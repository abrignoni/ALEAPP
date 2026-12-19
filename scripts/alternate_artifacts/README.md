# Alternate artifacts

Artifacts in this folder are **not** part of a normal ALEAPP run. They are
developer/tooling oriented modules, loaded only when the CLI is given this
folder explicitly (option ported from iLEAPP in PR #939):

```
python3 aleapp.py -t zip -i <extraction.zip> -o <output> \
    --custom_artifacts_path scripts/alternate_artifacts
```

Add `--custom_artifacts_recursive` to load the modules of every folder under the
custom artifacts folder as well (`__pycache__` and hidden folders are skipped).
Two files defining the same artifact key are refused rather than one silently
replacing the other. The window offers both in Settings, under Custom artifacts.

Custom modules cannot reuse a built-in module filename, artifact key or display
name. Linked roots are rejected; linked files and subfolders are skipped. A folder
that cannot be read, a failed import or an invalid artifact declaration stops the
load and reports the source of the problem. Settings keeps the previously applied
artifacts if a load fails, and processing cannot start while artifacts are loading.

Each load imports from one validated snapshot of the module file list. Files added
while loading are considered on the next Apply. Run-log source labels are quoted
and control characters are escaped, keeping filenames and artifact keys distinct
from selection-status annotations.

On checkouts that predate `--custom_artifacts_path`, developer tooling
(batch-leapp) falls back to staging the module into `scripts/artifacts/` for
the duration of a coverage run and removing it afterwards.

## Modules

- **appInventory.py** — writes three tables into the LAVA SQLite output
  (`_lava_artifacts.db`) for parsing-coverage analysis (used by batch-leapp to
  determine which installed apps are not parsed by the tooling):
  - `extractioninfo`: extraction/device/run identifiers (build.prop values,
    LEAPP version, input path)
  - `installedappinventory`: one row per package from packages.xml (plain or
    Android Binary XML)
  - `appfileinventory`: every file in the extraction mapped to its owning app
    package via /data/data, /data/user[_de], Android/{data,media,obb} and
    /data/app locations (lava_only; can be hundreds of thousands of rows)
