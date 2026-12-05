# Android backup input

For maintainers. ALEAPP only.

`-t ab` takes a backup file as `adb backup` writes it (by convention `backup.ab`), encrypted
with a backup password or not, and reads the files it holds as if they were on the device:
each file is searched under the path its app's folder has on a device, with the `root/`
prefix the folder, zip, tar and raw seekers give, so an artifact's existing `paths` find it
with no change. Nothing is mounted and nothing is installed.

## What the file holds

The format is AOSP's, read from `platform_frameworks_base` at commit
`1cdfff555f4a21f71ccc978290e2e212e2f8b168`:

- A text header (`services/backup/java/com/android/server/backup/restore/PerformAdbRestoreTask.java`):
  `ANDROID BACKUP`, the format version, `1` or `0` for compressed or not, and the
  encryption, `none` or `AES-256`. An encrypted backup adds five lines: the salt of the
  user key, the salt of the checksum, the PBKDF2 rounds, the IV of the user key and the
  master key blob, all in hex.
- The payload: AES-256-CBC with the master key when encrypted, deflated (zlib) when
  compressed, and a tar inside.
- The tar members are named `apps/<package>/<token>/<path>` for an app's files and
  `shared/<user>/<path>` for shared storage, the tokens being those of
  `core/java/android/app/backup/FullBackup.java`. `apps/<package>/_manifest` holds the
  app's metadata (version code, signatures) and `apps/<package>/k/` its key/value data.

## How it reads

`scripts/android_backup.py` holds all of it. `FileSeekerAndroidBackup` is the tar seeker
(`FileSeekerTar`) reading the backup's tar:

1. The payload is decrypted and inflated once, front to back, into `_android_backup.tar` in
   the report folder, the way a compressed tar is decompressed once
   (`_decompressed_input.tar`). `cleanup()` deletes it, and so does the exit handler if a run
   never reaches `cleanup()`. During the run that copy holds the backup's files in clear, as
   the data folder holds the files staged from it.
2. Each member is renamed to the path its token stands for:

   | In the backup | Searched as |
   |---|---|
   | `apps/<p>/r/...` | `data/data/<p>/...` |
   | `apps/<p>/f/...`, `db/`, `sp/`, `c/`, `nb/` | `data/data/<p>/files/...`, `databases/`, `shared_prefs/`, `cache/`, `no_backup/` |
   | `apps/<p>/d_r/...`, `d_f/`, `d_db/`, `d_sp/`, `d_c/`, `d_nb/` | `data/user_de/0/<p>/...` and the same folders |
   | `apps/<p>/ef/...` | `storage/emulated/0/Android/data/<p>/files/...` |
   | `apps/<p>/obb/...` | `storage/emulated/0/Android/obb/<p>/...` |
   | `apps/<p>/a/...` | `data/app/<p>/...` |
   | `shared/<n>/...` (or `shared/...`) | `storage/emulated/<n>/...` (or `storage/emulated/0/...`) |
   | anything else (`_manifest`, `k/...`) | its name in the backup |

3. The tar seeker then searches, stages and records each member as it does for a `-t tar`
   input: the same `fnmatch` rules, the same handling of a name stored twice, the same
   `FileInfo`.

The renaming is on record: `_HTML/_Script_Logs/Android backup members.tsv` lists every
member, its name in the backup and the path it is searched under, and the run log points to
it. A staged file's source path in the report is the device path; the file gives back the
name the backup stores.

The run log also says the backup's format version, whether it is compressed and its
encryption, and how many members of how many packages it holds.

## Encryption

An encrypted backup opens with the backup password set on the device when the backup was
made. The master key is unwrapped with PBKDF2-HMAC-SHA1 of the password
(`services/backup/java/com/android/server/backup/BackupPasswordManager.java`,
`services/backup/java/com/android/server/backup/utils/PasswordUtils.java`), and the password
is accepted only when the checksum of the master key the header stores matches, so a wrong
password is refused rather than read as garbage. A version 1 backup is tried with the 8-bit
key derivation (`PBKDF2WithHmacSHA1And8bit`) as well, as `PerformAdbRestoreTask` does.

The command line takes the password with the existing image options, `--image_password_file`
(the file's first line) or `--image_password_env` (an environment variable), and at a
terminal asks for it. It is checked before the run (`cli_backup_password`); a backup it does
not open stops the run with a message and no output folder. The GUI asks for it when the
backup is picked (`leapp_functions/app/unlock.py`), until one opens it. Either way it is
handed to the seeker, which does not keep it, and nothing writes it to the report, the log,
a profile or the history.

## Times

A staged file gets the times its tar header records, read as for any tar member
(`tar_member_times`): the header's modification time, and a PAX time where the header has
one. The backup header records no time.

## What it does not do

- It does not know which Android user was backed up: the header does not record it. The
  device paths are written for user 0 (`data/data/...`, `data/user_de/0/...`,
  `storage/emulated/0/...`), so an artifact that reports the Android user from the path
  reports user 0 for every file.
- It reads what the backup holds, which is not everything on the device: an app that does
  not allow backup, and files an app's backup rules leave out, are not in it. A package
  missing from the backup is not evidence that the app was not installed.
- It reads an interrupted backup up to where it stops. The run log says the payload ends
  early, and a file whose data the backup does not hold to its end is named and not staged,
  so a cut database is not read as a smaller one.
- A member named with an absolute path or with `..` is not read: it would be written
  outside the data folder. The run log counts them and the members file lists them with no
  device path.
- It does not parse `apps/<package>/_manifest`; an artifact for it is a separate change.
  Key/value data (`k/`) is kept under its backup name, which no artifact reads today.

## How it was validated

`admin/test/scripts/test_android_backup_input.py` builds backups to the AOSP format with
invented content: plain, deflated, encrypted (with a wrong password refused before the run,
and a version 1 backup), cut in the middle of a file, and holding unsafe member names. It
checks that the patterns of `googleKeepNotes`, `chrome`, `AIChatbotNovaSharedPrefs`, `dmss`
and `youCamPerfect`, read from their modules, find the renamed files with their contents and
mtimes. `admin/test/scripts/test_input_type_android_backup.py` checks how the window names
an `.ab`. Validating on a real device backup needs an adb backup that is not available at the
moment.
